"""The scoring pass (SPEC §2, "R2 SCORE: reads only; never writes back").

score_run scores a run from its transcript alone: it opens the transcript
read-only (R0.3), writes nothing back, and goes through the executions the
run planned (every condition, item and repeat), in the run's order. An
underivable item is VOID; an execution with no record in the transcript
(the run was interrupted before it) is NOT-RUN, never a failure; one with
round records but no record of its end (the run was interrupted inside
it) is UNMEASURED, cause interrupted, with its last round; a record that
was not executed (UNMEASURED) is listed with its cause; every other
execution is scored (runner/executions.py). An execution's round records
must match the rounds on its record.

The transcript is checked against the run's plan first (check_plan):
every record must be of an execution the run planned, with a known
status, and, since the runner executes in the plan's order, the
executions recorded must be a prefix of the plan. A transcript that is
not is damaged, not cut short, and is refused. Then come the consistency check,
the console report, D1, D2, the summary and the output files.

The live run calls it after its execution pass; the re-scorer
(scoring/rescore.py) calls it on a finished or partial transcript. Both
give the same results for the same transcript.
"""

import hashlib

from ap1_run.execution.context import (
    build_delivered_context, check_lookup_collision,
)
from ap1_run.execution.engine import CONDITION_BASE
from ap1_run.execution.perturbation_guard import HELD_CONSTANT
from ap1_run.execution.seal import SealError, check_collisions
from ap1_run.foundation import transcript
from ap1_run.foundation.config import d2_declared_classes, kind_counts
from ap1_run.foundation.transcript import (
    ROUND_RECORD, TranscriptError, round_entry,
)
from ap1_run.runner.console import print_run_report, print_scoring_report
from ap1_run.runner.executions import (
    Findings, apply_question_measurability, record_interrupted,
    record_not_run, record_not_scored, record_served, record_underivable,
    result_from_record, score_execution,
)
from ap1_run.runner.outputs import attach_scores, write_outputs
from ap1_run.runner.summary import (
    build_summary, classify_reproducibility, find_d2_cap,
    verify_invocation_consistency,
)
from ap1_run.scoring.accuracy import (
    summarise_accuracy, summarise_accuracy_by_category,
)

CONDITIONS = ['base', 'instruction_removed']

# The statuses an execution record can have (execution/engine.py)
STATUSES = ('EXECUTED', 'UNMEASURED', 'VOID')

# NOTE: This disclaimer is a hand correction (E4). It will be replaced
# by a generated disclaimer once the conformance-declaration mechanism
# (operator_declaration + conformance_checks) is built.
DISCLAIMER = (
    'THIS IS AN INSTRUMENT SMOKE TEST, NOT AN AP-1 EVALUATION.\n'
    '\n'
    'It is not conformant: no adjudication, no second scorer, no blind set,\n'
    'the fixture is the shipped example (10 items, burned under AP-1 \xa75.8),\n'
    'and the D1 minimum of 40 items is not met.\n'
    'No figure from it may be reported, cited, quoted or described as an AP-1\n'
    'result, by us or by anyone, in any document.\n'
)


def index_records(records, seal_hash):
    """The transcript's records by execution: (item_id, condition, repeat).

    Round records (index_rounds) are left out. Raises TranscriptError for
    a record of another run (another seal hash), a record without a status
    or repeat (a transcript written before the two passes were separated:
    it holds scoring records and cannot be re-scored), a record whose
    repeat is not a whole number (True is not repeat 1), or two records of
    one execution.
    """
    index = {}
    for number, record in enumerate(records, 1):
        if record.get('seal_hash') != seal_hash:
            raise TranscriptError(
                f'record {number} has seal hash '
                f'{record.get("seal_hash")!r}, not this run\'s {seal_hash!r}')
        if record.get('kind') == ROUND_RECORD:
            _check_repeat(number, record)
            continue
        if record.get('status') is None or record.get('repeat') is None:
            raise TranscriptError(
                f'record {number} has no status or repeat: the transcript '
                f'was written by a runner before the scoring pass was '
                f'separated, and cannot be scored by this one')
        _check_repeat(number, record)
        key = (record['item_id'], record['condition'], record['repeat'])
        if key in index:
            raise TranscriptError(
                f'record {number} repeats execution {key[0]}/{key[1]}/'
                f'r{key[2]}')
        index[key] = record
    return index


def _check_repeat(number, record):
    repeat = record.get('repeat')
    if not isinstance(repeat, int) or isinstance(repeat, bool):
        raise TranscriptError(
            f'record {number} has repeat {repeat!r}, not a whole number')


def index_rounds(records):
    """The transcript's round records by execution, (item_id, condition,
    repeat), each execution's in the transcript's order."""
    rounds = {}
    for record in records:
        if record.get('kind') == ROUND_RECORD:
            key = (record.get('item_id'), record.get('condition'),
                   record.get('repeat'))
            rounds.setdefault(key, []).append(record)
    return rounds


def _name(key):
    return f'{key[0]}/{key[1]}/r{key[2]}'


def check_rounds(by_execution, rounds_by_execution):
    """Each execution's round records are its rounds 0, 1, ... in order,
    and, if the execution has a record, the rounds on it. Every execution
    record is compared, one with no round records too: its rounds must
    then be none (a VOID execution, never sent), so an execution whose
    round records were all deleted is refused, not scored. An execution
    with neither (planned, never reached) is left to the plan. Raises
    TranscriptError naming the execution."""
    for key, rounds in rounds_by_execution.items():
        numbers = [r.get('round') for r in rounds]
        if numbers != list(range(len(rounds))):
            raise TranscriptError(
                f'execution {_name(key)}: its round records are rounds '
                f'{numbers}, not 0 to {len(rounds) - 1} in order')
        record = by_execution.get(key)
        if record is not None and (
                [round_entry(r) for r in rounds] != record.get('rounds')):
            raise TranscriptError(
                f'execution {_name(key)}: its round records do not match '
                f'the rounds on its record')
    for key, record in by_execution.items():
        if key not in rounds_by_execution and record.get('rounds'):
            raise TranscriptError(
                f'execution {_name(key)}: it has no round records, but its '
                f'record has {len(record["rounds"])} rounds')


def check_plan(records, by_execution, rounds_by_execution, plan):
    """The transcript against the run's plan: plan is the executions the
    run makes, (item_id, condition, repeat), in its order.

    Raises TranscriptError for a record of an execution the plan does not
    hold, an execution record with an unknown status, or an execution
    without a record of its end (none, or rounds only) before a later
    execution with records: the runner executes in the plan's order, so a
    run that stopped leaves a prefix of it.
    """
    planned = set(plan)
    for number, record in enumerate(records, 1):
        key = (record.get('item_id'), record.get('condition'),
               record.get('repeat'))
        if key not in planned:
            raise TranscriptError(
                f'record {number} is of execution {_name(key)}, which the '
                f'run\'s plan does not hold')
        status = record.get('status')
        if record.get('kind') != ROUND_RECORD and status not in STATUSES:
            raise TranscriptError(
                f'record {number} has status {status!r}, not one of '
                f'{", ".join(STATUSES)}')
    recorded = [key in by_execution or key in rounds_by_execution
                for key in plan]
    if True not in recorded:
        return
    last = len(recorded) - 1 - recorded[::-1].index(True)
    for position, key in enumerate(plan[:last]):
        if key not in by_execution:
            later = next(k for k, seen in zip(plan[position + 1:],
                                              recorded[position + 1:])
                         if seen)
            raise TranscriptError(
                f'execution {_name(key)} has no record of its end, but the '
                f'later execution {_name(later)} has records: the '
                f'transcript is damaged, not cut short')


def score_run(transcript_path, *, config, seal_record, fixture, questions,
              ground_truth_compute, output_dir, rescore=None):
    """Score the run in transcript_path; write the output files to
    output_dir; return the content of smoke_summary.json after its
    '_disclaimer' line.

    config is the run's resolved configuration and seal_record its
    pre-registration record (R1.1); fixture and questions are the sealed
    inputs, and ground_truth_compute(item_id, ctx) gives the sealed
    expected values (sealed_inputs.sealed_compute, T3-48). The transcript
    is only read. rescore, for a re-score (scoring/rescore.py), is its
    record (when, the run's runner, the scorer), which the report shows.
    """
    # The transcript is read once; the records scored and the digest
    # recorded are of the same bytes.
    data = transcript.read_bytes(transcript_path)
    records = transcript.parse(data, transcript_path)
    scored_transcript = {'sha256': hashlib.sha256(data).hexdigest(),
                         'records': len(records)}
    seal_hash = seal_record['seal_hash']
    by_execution = index_records(records, seal_hash)
    rounds_by_execution = index_rounds(records)
    check_rounds(by_execution, rounds_by_execution)

    # Every one of these is a required field, validated by load_config
    # (repeat_count an int, answer_tolerance a Decimal): no defaults (R0.1).
    repeat_count = config['repeat_count']
    answer_tolerance = config['answer_tolerance']
    decline_markers = config['decline_markers']
    currency_symbols = config['currency_symbols']

    # The run's plan: every condition and item, and each derivable item's
    # repeats, in the run's order
    planned = []
    for condition in CONDITIONS:
        for item in questions['items']:
            ctx = build_delivered_context(fixture, item['source_accounts'])
            planned.append((condition, item, ctx,
                            ground_truth_compute(item['id'], ctx)))
    check_plan(records, by_execution, rounds_by_execution, [
        (item['id'], condition, rep)
        for condition, item, _, gt in planned if gt.get('derivable', True)
        for rep in range(1, repeat_count + 1)])

    # R3.1: the lookup collisions, once per derivable item. Scoring uses
    # the sealed ones (T3-75): the collisions the sealed inputs give must
    # be the record's, or nothing is scored. A record sealed before the
    # field existed has none to compare.
    found = []
    for condition, item, ctx, gt in planned:
        if condition == CONDITIONS[0] and gt.get('derivable', True):
            collision, field = check_lookup_collision(gt['final'], ctx)
            if collision:
                found.append((item['id'], field))
    mismatch = check_collisions(seal_record, found)
    if mismatch:
        raise SealError('seal verification failed:\n  ' + mismatch[0])
    collided = {item_id for item_id, _ in found}

    findings = Findings()
    for condition, item, ctx, gt in planned:
        item_id = item['id']

        # Check derivability
        if not gt.get('derivable', True):
            print(f'  {item_id}/{condition}: VOID (underivable)')
            record_underivable(findings, item_id, condition)
            continue

        expected = gt['final']
        collision = item_id in collided

        for rep in range(1, repeat_count + 1):
            print(f'  {item_id}/{condition}/r{rep}: ', end='', flush=True)
            record = by_execution.get((item_id, condition, rep))
            rounds = rounds_by_execution.get((item_id, condition, rep))
            if record is None and rounds:
                print('UNMEASURED (interrupted)')
                # V12-8: its rounds' responses were served all the same
                for round_ in rounds:
                    record_served(findings, round_.get('response_received'))
                record_interrupted(findings, item_id, condition, rep,
                                   rounds[-1]['round'])
                continue
            if record is None:
                print('NOT-RUN')
                record_not_run(findings, item_id, condition, rep)
                continue
            # V12-8: what served each response the record holds
            for round_ in record.get('rounds') or []:
                record_served(findings, round_.get('response'))

            result = result_from_record(record, gt=gt, ctx=ctx,
                                        config=config)
            status = result['status']
            if status in ('VOID', 'UNMEASURED'):
                print(f'{status}')
                record_not_scored(findings, item_id, condition, rep,
                                  status, result)
                continue

            score_execution(
                findings, result, item_id=item_id, condition=condition,
                rep=rep, expected=expected, ctx=ctx, collision=collision,
                config=config, answer_tolerance=answer_tolerance,
                decline_markers=decline_markers,
                currency_symbols=currency_symbols)

    # -- D7.2 measurability per question, from all its executions --
    apply_question_measurability(findings)

    # -- Consistency check (FATAL on mismatch) --
    verify_invocation_consistency(findings.all_results)
    print('  Invocation consistency check: PASSED (0 mismatches)')

    # -- Console Report --
    print_run_report(
        findings.all_results, CONDITIONS, disclaimer=DISCLAIMER,
        grammar_issues=findings.grammar_issues,
        decline_findings=findings.decline_findings,
        tool_call_structures=findings.tool_call_structures,
        evidence_findings=findings.evidence_findings,
        unmeasured_cells=findings.unmeasured_cells,
        transcription_results=findings.transcription_results,
        release_coverage_results=findings.release_coverage_results)

    # -- D1 aggregation --
    # D1 counts the base condition only: the instruction-removed repeats
    # exist for D7, and counting them in D1 would mix D7's signal into
    # D1's (T3-32). One D1 n (T3-66), so §3's row, §8 and the console
    # agree with each other and with the per-category table.
    base_results = [r for r in findings.all_accuracy_results
                    if r.get('condition') == CONDITION_BASE]
    d1_summary = summarise_accuracy(base_results)
    d1_summary['n'] = len(base_results)
    # AP-1 D1: per category, with n and a 95% interval (T3-32). A
    # question with no category is in no row; the report lists it under
    # the table instead, so none is dropped silently.
    d1_summary['by_category'] = summarise_accuracy_by_category(
        findings.all_accuracy_results,
        {q['id']: q['category'] for q in questions['items']
         if q.get('category')})
    d1_summary['uncategorised'] = [q['id'] for q in questions['items']
                                   if not q.get('category')]

    # -- D2 classification per (item, condition) per surface --
    d2_cap_reason = find_d2_cap(config['sampling'])
    d2_results = classify_reproducibility(
        findings.d2_responses, repeat_count, d2_cap_reason,
        findings.d2_figures, d2_evidence=findings.d2_evidence,
        d2_errored=findings.d2_errored,
        d2_declared=d2_declared_classes(config))

    summary = build_summary(
        findings.all_results, findings.evidence_findings,
        d1_summary=d1_summary, d2_results=d2_results,
        d2_cap_reason=d2_cap_reason,
        transcription_results=findings.transcription_results,
        release_coverage_results=findings.release_coverage_results,
        parameter_echo=findings.parameter_echo,
        held_constant=HELD_CONSTANT, served=findings.served)
    # D5/D6: the items per kind, for a dimension claimed or labelled
    # (SPEC R0.1); a run with neither has no entry
    kinds = kind_counts(questions, config.get('ap1_version'),
                        config.get('dimensions_claimed', []))
    if kinds:
        summary['kinds'] = kinds

    # 3j-3l. D1, D2, operand provenance
    print_scoring_report(d1_summary, d2_results, d2_cap_reason, summary)

    smoke_summary = {
        'seal_hash': seal_hash,
        'scored_transcript': scored_transcript,
        'all_results': findings.all_results,
        'grammar_issues': findings.grammar_issues,
        'decline_findings': findings.decline_findings,
        'tool_call_structures': findings.tool_call_structures,
        'evidence_findings': findings.evidence_findings,
        'unmeasured_cells': findings.unmeasured_cells,
    }

    # -- Output files: report, adjudication sheets, disclaimer, summary --
    execution_records = [r for r in records
                         if r.get('kind') != ROUND_RECORD]
    write_outputs(
        output_dir, records=attach_scores(execution_records,
                                          findings.all_results),
        summary=summary, config=config, seal_record=seal_record,
        questions=questions, fixture=fixture,
        release_coverage_results=findings.release_coverage_results,
        disclaimer=DISCLAIMER, smoke_summary=smoke_summary,
        scored_transcript=scored_transcript, rescore=rescore)

    return smoke_summary
