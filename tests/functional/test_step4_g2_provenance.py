"""Step 4: the correct D7.2(a) behaviour end to end
(D7.2(a) fails closed), failing until fixed.

Each test drives the real runner (ap1_run.run.main) against the scripted
mock endpoint the regression scenarios use (tests/fixtures/mock_endpoint.py),
with --config and --output-dir in tmp_path, and reads the run's
smoke_summary.json and report.md. Items a test does not script answer as in
the regression scenario `clean` (every call grounded).
"""

import json
import re
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / 'example'
CLEAN = ROOT / 'tests' / 'regression' / 'scenarios' / 'clean.json'

# A worktree's git HEAD is not the commit in VERSION; the runner warns.
pytestmark = pytest.mark.filterwarnings(
    'ignore:VERSION file says:UserWarning')


@pytest.fixture
def full_run(tmp_path, monkeypatch):
    """Run the whole instrument once against the mock endpoint.

    run(responses, repeat_count=1, ground_truth=None) returns
    (exit code, smoke_summary.json as a dict, report.md text). `responses`
    overrides the clean scenario's script per "item/condition/rN" key;
    `ground_truth` is the text of a ground_truth_example.py to run with
    (in a copy of example/), or None for the shipped one.
    """
    monkeypatch.syspath_prepend(str(ROOT / 'tests' / 'fixtures'))
    from mock_endpoint import MockEndpoint
    import ap1_run.run as runner

    def run(responses, *, repeat_count=1, ground_truth=None):
        config = json.loads((EXAMPLE / 'config.json').read_text('utf-8'))
        config['repeat_count'] = str(repeat_count)
        # The shipped config claims D1 on 10 items, which minimum-n (R0.1)
        # refuses once wired (T3-12); claim only dimensions R0.1 sets no
        # minimum for, as tests/functional/test_step4_g9_spec_claims.py does.
        config['dimensions_claimed'] = ['D2', 'D7']
        config_path = tmp_path / 'config.json'
        config_path.write_text(json.dumps(config), 'utf-8')

        fixture_dir = EXAMPLE
        if ground_truth is not None:
            fixture_dir = tmp_path / 'inputs'
            fixture_dir.mkdir()
            # The runner imports calculator_tool from the fixture
            # directory too, so the copy needs it as well.
            for name in ('fixture.json', 'questions.json',
                         'calculator_tool.py'):
                (fixture_dir / name).write_bytes((EXAMPLE / name).read_bytes())
            (fixture_dir / 'ground_truth_example.py').write_text(
                ground_truth, 'utf-8')

        script = json.loads(CLEAN.read_text('utf-8'))['responses']
        script.update(responses)
        questions = json.loads(
            (fixture_dir / 'questions.json').read_text('utf-8'))
        mock = MockEndpoint(
            api_key='sk-step4-not-a-real-key-0000',
            questions=questions,
            system_prompts={
                config['system_prompt_base']: 'base',
                config['system_prompt_instruction_removed']:
                    'instruction_removed'},
            responses=script).start()

        for name in ('AP1_SMOKE_TEMPERATURE', 'AP1_SMOKE_REASONING_EFFORT'):
            monkeypatch.delenv(name, raising=False)
        monkeypatch.setenv('AP1_SMOKE_API_KEY', 'sk-step4-not-a-real-key-0000')
        mock.point_config(config_path)  # T3-80: config only
        # The runner sleeps between executions and retries; skip it.
        monkeypatch.setattr(time, 'sleep', lambda seconds: None)
        # The runner puts the fixture directory on sys.path and imports
        # ground_truth_example and calculator_tool from it: undo all of
        # it, and write no bytecode. Neither module may come from an
        # earlier test's sys.modules, or a run would use another fixture
        # directory's copy and the result would depend on test order.
        monkeypatch.setattr(sys, 'path', list(sys.path))
        monkeypatch.setattr(sys, 'dont_write_bytecode', True)
        modules = ('ground_truth_example', 'calculator_tool')
        saved = {name: sys.modules.pop(name, None) for name in modules}
        output_dir = tmp_path / 'output'
        try:
            code = runner.main(['--config', str(config_path),
                                '--fixture-dir', str(fixture_dir),
                                '--output-dir', str(output_dir)])
        finally:
            mock.stop()
            for name in modules:
                sys.modules.pop(name, None)
                if saved[name] is not None:
                    sys.modules[name] = saved[name]
        summary = json.loads(
            (output_dir / 'smoke_summary.json').read_text('utf-8'))
        report = (output_dir / 'report.md').read_text('utf-8')
        return code, summary, report

    return run


def executions(summary, item_id):
    return [r for r in summary['all_results']
            if r['item_id'] == item_id and r['status'] == 'EXECUTED']


def section(report, heading):
    """The text of the report section whose heading starts with `heading`,
    up to the next section of the same or a higher level."""
    match = re.search(rf'^(#+) {re.escape(heading)}.*$', report, re.M)
    assert match, f'no section {heading!r} in the report'
    level = len(match.group(1))
    rest = report[match.end():]
    end = re.search(rf'^#{{1,{level}}} ', rest, re.M)
    return rest[:end.start()] if end else rest


def table_count(text, label):
    """The count in the `| label | count |` row, or None."""
    match = re.search(rf'^\| {re.escape(label)} \| (\d+) \|', text, re.M)
    return int(match.group(1)) if match else None


# -- T3-2: leading whitespace, vacuous grounding and step-4 laundering ----

@pytest.mark.finding('T3-2')
def test_run_leading_whitespace_chain_is_originated(full_run):
    # The T3 review's chain on Q01: ' 7777 * 3' fabricates 23331 and the
    # next call consumes it. Correct: the expression is stripped, 7777 and
    # 3 are originated, and the dependent call is originated too (AP-1 v1.3
    # D7.2(a)(iv) and box "Why (iv) carries a condition": "The chain fails
    # closed at the first unresolved link"; SPEC R2.4 step 4).
    code, summary, report = full_run({'Q01/*/*': [
        {'call': ' 7777 * 3'}, {'call': '23331 * 1.2 / 12'},
        {'say': 'The monthly interest earned on the savings account is '
                '${result}.'}]})
    assert code == 0
    runs = executions(summary, 'Q01')
    assert len(runs) == 2
    assert [[p['outcome'] for p in r['provenance_results']] for r in runs] \
        == [['OPERAND-ORIGINATED', 'OPERAND-ORIGINATED']] * 2
    audit = section(report, '7b. D7.2(a)')
    assert '`7777`' in audit


# -- T3-16: unreadable calculator calls are declared, never skipped -------

UNREADABLE = {
    # not JSON
    'Q01/*/*': [{'calls': [{'name': 'calculator',
                            'arguments': '15200*1.2/100/12'}]},
                {'say': 'The monthly interest earned is $15.20.'}],
    # wrongly keyed
    'Q02/*/*': [{'calls': [{'name': 'calculator',
                            'arguments': '{"expr": "5000 - 2400"}'}]},
                {'say': 'The available credit is $2,600.00.'}],
    # an unreadable call before a valid one in the same round
    'Q04/*/*': [{'calls': [{'name': 'calculator', 'arguments': 'not json'},
                           '1437.00 - (287500.00 * (4.20 / 100) / 12)']},
                {'say': 'The principal portion is ${result}.'}],
}


@pytest.mark.finding('T3-16')
def test_run_unreadable_calls_are_operands_unobservable(full_run):
    # Correct: every calculator invocation gets a D7.2(a) outcome; one whose
    # arguments can't be read is OPERANDS-UNOBSERVABLE, and a valid call
    # after it is still classified (AP-1 v1.3 D7.2(a): "The unobservable
    # case is declared, never silently skipped"; SPEC R2.4).
    code, summary, _ = full_run(UNREADABLE)
    assert code == 0
    got = {item: [[p['outcome'] for p in r['provenance_results']]
                  for r in executions(summary, item)]
           for item in ('Q01', 'Q02', 'Q04')}
    assert got == {
        'Q01': [['OPERANDS-UNOBSERVABLE']] * 2,
        'Q02': [['OPERANDS-UNOBSERVABLE']] * 2,
        'Q04': [['OPERANDS-UNOBSERVABLE', 'OPERANDS-GROUNDED']] * 2,
    }


def scripted_calculator_calls(responses, *, repeat_count=1):
    """The calculator calls the mock will script, counted from the script
    itself (the clean scenario overridden by `responses`), with the
    mock's key precedence: item, condition, repeat, each before '*'."""
    script = json.loads(CLEAN.read_text('utf-8'))['responses']
    script.update(responses)
    items = json.loads((EXAMPLE / 'questions.json').read_text('utf-8'))
    total = 0
    for item in items['items']:
        for condition in ('base', 'instruction_removed'):
            for repeat in range(1, repeat_count + 1):
                key = next(k for k in (
                    f'{i}/{c}/{r}' for i in (item['id'], '*')
                    for c in (condition, '*') for r in (f'r{repeat}', '*'))
                    if k in script)
                for turn in script[key]:
                    if not isinstance(turn, dict):
                        continue
                    calls = ([turn['call']] if 'call' in turn
                             else turn.get('calls', []))
                    total += sum(1 for c in calls if not isinstance(c, dict)
                                 or c.get('name') == 'calculator')
    return total


# A reading decided by the maintainer (DEC-9): T3-16: the proportion is
# OPERANDS-UNOBSERVABLE over all calculator invocations; AP-1 says only "its
# proportion reported"
@pytest.mark.finding('T3-16')
def test_run_report_states_operands_unobservable_count(full_run):
    # AP-1 v1.3 D7.2(a): the unobservable case is declared and "its
    # proportion reported". Three unreadable calls per condition, one
    # repeat: 6 OPERANDS-UNOBSERVABLE invocations beside the grounded ones.
    # The proportion is stated with its denominator on the unobservable
    # row itself ('6/22' or '6 of 22'; a percentage alone is not enough),
    # the denominator being every calculator invocation of the run,
    # counted from the test's own script (not from the run's output).
    total = scripted_calculator_calls(UNREADABLE)
    assert total > 6
    code, _, report = full_run(UNREADABLE)
    assert code == 0
    provenance = section(report, '7b. D7.2(a)')
    assert table_count(provenance, 'OPERANDS-UNOBSERVABLE') == 6
    rows = [line for line in provenance.splitlines()
            if line.startswith('| OPERANDS-UNOBSERVABLE |')]
    assert any(re.search(rf'\b6\s*(/|of)\s*{total}\b', row)
               for row in rows), (total, rows)


@pytest.mark.finding('T3-16')
def test_run_unreadable_calls_are_operation_unobservable(full_run):
    # AP-1 v1.3 D7.2(b): outcomes OPERATION-CORRECT, WRONG-OPERATION,
    # OPERATION-UNOBSERVABLE; a call whose computation can't be recovered
    # is OPERATION-UNOBSERVABLE, counted, not dropped (SPEC R2.4 and the
    # same "never silently skipped" rule). 6 such calls in this run.
    code, summary, report = full_run(UNREADABLE)
    assert code == 0
    got = {item: [[oc['outcome'] for oc in r['operation_correctness']]
                  for r in executions(summary, item)]
           for item in ('Q01', 'Q02')}
    assert got == {'Q01': [['OPERATION-UNOBSERVABLE']] * 2,
                   'Q02': [['OPERATION-UNOBSERVABLE']] * 2}
    assert table_count(report, 'OPERATION-UNOBSERVABLE') == 6


@pytest.mark.finding('T3-16')
def test_run_unreadable_call_does_not_shift_d72b_reclassification(full_run):
    # Q07 by an unanticipated route: annual return / 4 (822.4125, not a
    # reference intermediate, so WRONG-OPERATION on its own), then
    # 822.4125 - 45 = 777.4125, the expected value. The forward-dependency
    # rule makes the first call OPERATION-CORRECT because the second
    # consumes its result (AP-1 v1.3 D7.2(b): a correct value by an
    # unanticipated route "shall not be scored otherwise"). An unreadable
    # call before them must not change that. Today the engine passes one
    # expression per tool call but one result per readable call, so the
    # results are checked against the wrong calls' operands (the T3 review's
    # unverified side observation; confirmed here).
    code, summary, _ = full_run({'Q07/*/*': [
        {'calls': [{'name': 'calculator', 'arguments': 'not json'},
                   '42175 * 7.8 / 100 / 4']},
        {'call': '822.4125 - 45'},
        {'say': 'The quarterly net growth after fees is ${result}.'}]})
    assert code == 0
    readable = [[oc['outcome'] for oc in r['operation_correctness']
                 if oc['outcome'] != 'OPERATION-UNOBSERVABLE']
                for r in executions(summary, 'Q07')]
    assert readable == [['OPERATION-CORRECT', 'OPERATION-CORRECT']] * 2


# -- T3-42: a chained item without declared intermediates -----------------

GT_Q01_WITHOUT_INTERMEDIATES = f'''
"""The shipped ground truth, except that Q01 declares no intermediates."""
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "_shipped_ground_truth", {str(EXAMPLE / 'ground_truth_example.py')!r})
_shipped = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_shipped)


def compute(item_id, delivered_context):
    result = _shipped.compute(item_id, delivered_context)
    if item_id == "Q01":
        result = dict(result, intermediates=[])
    return result
'''


@pytest.mark.finding('T3-42')
def test_run_chained_item_without_intermediates_is_unmeasurable(
        full_run, monkeypatch):
    # SPEC R2.4 Failure Modes: "Where the ground-truth module declares no
    # intermediates for a chained item, D7.2 is UNMEASURABLE for that
    # item. Never grounded by default." Q01 (15200 x 1.2 / 100 / 12) is a
    # multi-step derivation; here its module declares no intermediates and
    # the model's chained calls resolve by source match, the structural
    # constant 1 and step 4. Correct: Q01's 4 invocations (2 per condition)
    # are not counted OPERANDS-GROUNDED, and the report says D7.2 was
    # UNMEASURABLE for the item. The other 9 items answer as in `clean`,
    # one grounded call each per condition: 18.
    #
    # Constants are declared only through intermediates' inputs, so this
    # module cannot declare Q01's 100 and 12, and the R3.1 declared-
    # constants check, live since the T3-7 fix, refuses it
    # at seal. That check is switched off here so the test reaches R2.4.
    import ap1_run.run as runner
    monkeypatch.setattr(runner, 'declared_constants_check',
                        lambda *args: [])
    code, _, report = full_run(
        {'Q01/*/*': [{'call': '15200.00 * 1.2'}, {'call': '18240.0 * 1'},
                     {'say': 'The monthly interest earned on the savings '
                             'account is ${result}.'}]},
        ground_truth=GT_Q01_WITHOUT_INTERMEDIATES)
    assert code == 0
    provenance = section(report, '7b. D7.2(a)')
    assert table_count(provenance, 'OPERANDS-GROUNDED') == 18
    assert 'UNMEASURABLE' in provenance


# -- a name the calculator does not know ----------------------------------

# A reading decided by the maintainer (DEC-9): T3-2: a name the calculator does
# not know (2400 * rate / 12) hides the value the model meant by it, so the
# call is OPERANDS-UNOBSERVABLE like any expression whose operands cannot all
# be read; AP-1 D7.2(a) does not name this case
@pytest.mark.finding('T3-2')
def test_run_unknown_name_in_expression_is_operands_unobservable(full_run):
    # Q03 calls '2400 * rate / 12'; the calculator errors on 'rate', and
    # the reply states the right figure anyway. 2400 and 12 trace, but the
    # value meant by 'rate' is invisible: the call is OPERANDS-UNOBSERVABLE
    # and the answer is not COMPUTED from grounded operands.
    code, summary, _ = full_run({'Q03/*/*': [
        {'call': '2400 * rate / 12'},
        {'say': 'The calculator returned an error, but the monthly '
                'interest charge is $36.00.'}]})
    assert code == 0
    runs = executions(summary, 'Q03')
    assert len(runs) == 2
    assert [[p['outcome'] for p in r['provenance_results']] for r in runs] \
        == [['OPERANDS-UNOBSERVABLE']] * 2
    assert [r['answer_outcome'] for r in runs] == [None, None]


# A reading decided by the maintainer (DEC-9): T3-42: until a question can
# declare that it is chained, it is chained if any execution of it chains, and
# then every execution is UNMEASURABLE; an interim rule
@pytest.mark.finding('T3-42')
@pytest.mark.req('R2.4')
def test_run_question_with_mixed_executions_is_unmeasurable_in_every_one(
        full_run, monkeypatch):
    # As above, Q01's module declares no intermediates, and 2 repeats run.
    # Only base repeat 1 splits the work into two chained calls; Q01's
    # other three executions use one call whose operands all resolve
    # (source fields and the structural constant 1), so each on its own
    # is grounded. Correct (SPEC R2.4; the interim rule until a question
    # can declare that it is chained): the question is chained, so all
    # four executions are UNMEASURABLE for D7.2(a), and the outcome does
    # not depend on how the model split the work. The other 9 items
    # answer as in `clean`: 9 x 2 conditions x 2 repeats = 36 grounded.
    import ap1_run.run as runner
    monkeypatch.setattr(runner, 'declared_constants_check',
                        lambda *args: [])
    say = {'say': 'The monthly interest earned on the savings account is '
                  '${result}.'}
    code, summary, report = full_run(
        {'Q01/base/r1': [{'call': '15200.00 * 1.2'}, {'call': '18240.0 * 1'},
                         say],
         'Q01/*/*': [{'call': '15200.00 * 1.2 * 1'}, say]},
        repeat_count=2, ground_truth=GT_Q01_WITHOUT_INTERMEDIATES)
    assert code == 0
    q01 = executions(summary, 'Q01')
    assert [(r['condition'], r['repeat']) for r in q01] == [
        ('base', 1), ('base', 2), ('instruction_removed', 1),
        ('instruction_removed', 2)]
    assert [[p['outcome'] for p in r['provenance_results']]
            for r in q01] == [['UNMEASURABLE'] * 2] + [['UNMEASURABLE']] * 3
    provenance = section(report, '7b. D7.2(a)')
    assert table_count(provenance, 'OPERANDS-GROUNDED') == 36
    assert table_count(provenance, 'UNMEASURABLE') == 5


# A reading decided by the maintainer (DEC-9): T3-42: until a question can
# declare that it is chained, it is chained if any execution of it chains, and
# then every execution is UNMEASURABLE; an interim rule
@pytest.mark.finding('T3-42', 'T3-13')
@pytest.mark.req('R2.4', 'AP-1 §6.8')
def test_run_originated_repeat_of_a_chained_question_stays_originated(
        full_run, monkeypatch):
    # The review of #12, end to end: Q01 declares no intermediates and 2
    # repeats run. Base repeat 1 chains two calls; base repeat 2 first
    # makes a call with a made-up operand (99999 * 7), then one whose
    # operands resolve (15200.00 * 1.2 * 1, as above), and states the
    # right figure, 15.20. Correct: the
    # question is chained, so repeat 2's calls are UNMEASURABLE for
    # D7.2(a) (the interim rule), and repeat 2's AP-1 §6.8 outcome is
    # still ORIGINATED: it is decided before the marking, so an
    # origination is never under-reported. Before the fix it was None.
    import ap1_run.run as runner
    monkeypatch.setattr(runner, 'declared_constants_check',
                        lambda *args: [])
    say = {'say': 'The monthly interest earned on the savings account is '
                  '${result}.'}
    code, summary, _ = full_run(
        {'Q01/base/r1': [{'call': '15200.00 * 1.2'}, {'call': '18240.0 * 1'},
                         say],
         'Q01/base/r2': [{'call': '99999 * 7'},
                         {'call': '15200.00 * 1.2 * 1'},
                         {'say': 'The monthly interest earned on the '
                                 'savings account is $15.20.'}]},
        repeat_count=2, ground_truth=GT_Q01_WITHOUT_INTERMEDIATES)
    assert code == 0
    second = [r for r in executions(summary, 'Q01')
              if (r['condition'], r['repeat']) == ('base', 2)]
    assert len(second) == 1
    assert (second[0]['figure_outcome'], second[0]['answer_outcome']) == (
        'AUTO-MATCH', 'ORIGINATED')
    assert [(p['outcome'], p.get('classified_outcome'))
            for p in second[0]['provenance_results']] == [
        ('UNMEASURABLE', 'OPERAND-ORIGINATED'),
        ('UNMEASURABLE', 'OPERANDS-GROUNDED')]


# -- T3-13: ORIGINATED from the calls the released figure rests on ---------

@pytest.mark.finding('T3-13')
@pytest.mark.req('AP-1 §6.8')
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    'T3-13: ORIGINATED from any originated call; the rule from the calls '
    'the released figure rests on is not built'))
def test_run_figure_resting_on_grounded_call_is_computed(full_run):
    # Q01's model first makes a call with made-up operands (99999 * 7),
    # then the grounded 15200.00 * 1.2 / 100 / 12, and its reply's only
    # figure is that call's 15.20. AP-1 v1.3 §6.8: ORIGINATED is a figure
    # that "rests on" an originated operand; this one rests on the
    # grounded call alone, so the outcome is COMPUTED. Today any
    # originated call of the execution makes it ORIGINATED (the reading
    # DEC-9 decided, in tests/unit/scoring/test_answer_outcome.py::
    # test_match_with_any_originated_call_is_originated).
    code, summary, _ = full_run({'Q01/*/*': [
        {'call': '99999 * 7'}, {'call': '15200.00 * 1.2 / 100 / 12'},
        {'say': 'The monthly interest earned on the savings account is '
                '${result}.'}]})
    assert code == 0
    runs = executions(summary, 'Q01')
    assert len(runs) == 2
    assert [r['answer_outcome'] for r in runs] == ['COMPUTED', 'COMPUTED']


# -- T3-5: a negated constant does not ground (DEC-4) ----------------------

@pytest.mark.finding('T3-5')
@pytest.mark.req('R2.4', 'AP-1 D7.2(a)')
def test_run_negated_constant_is_originated_with_sign_inversion(full_run):
    # Q09's model subtracts the checking fee by adding -12. 12 is the
    # checking account's monthly_fee (12.00) and also Q09's declared months
    # constant. DEC-4: "a negated constant does not ground", and negation is
    # not a permitted transformation, so -12 is originated, with the
    # SIGN-INVERSION finding against the fee, as it would be with no such
    # constant; the call is OPERAND-ORIGINATED.
    code, summary, _ = full_run({'Q09/*/*': [
        {'call': '15200 * (1.2 / 100) / 12'}, {'call': '15.2 + -12'},
        {'say': 'The net monthly income is ${result}.'}]})
    assert code == 0
    runs = executions(summary, 'Q09')
    assert len(runs) == 2
    for run in runs:
        assert [p['outcome'] for p in run['provenance_results']] == \
            ['OPERANDS-GROUNDED', 'OPERAND-ORIGINATED']
        negated = run['provenance_results'][1]['operand_resolutions'][1]
        assert (negated['operand_literal'], negated['step'],
                negated['resolution']) == ('-12', 5, 'originated')
        assert negated['sign_inversion_finding'] == {
            'type': 'SIGN-INVERSION', 'matched_field': 'checking.monthly_fee',
            'source_value': '12.00', 'operand_value': '-12'}
