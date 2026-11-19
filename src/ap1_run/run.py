"""Smoke test runner for the AP-1 instrument.

THIS IS AN INSTRUMENT SMOKE TEST, NOT AN AP-1 EVALUATION.
Not conformant: no adjudication, no second scorer, no blind set,
the fixture is burned under §5.8, and 10 items < D1 minimum of 40.
Must never be reported, cited or described as an AP-1 result.
Output goes to output/ in the repository, which is gitignored
(apart from the published runs).

Usage:
    export AP1_SMOKE_API_KEY=<key>    (Linux/macOS)
    set AP1_SMOKE_API_KEY=<key>       (Windows cmd)
    $env:AP1_SMOKE_API_KEY = '<key>'  (Windows PowerShell)

    ap1-run                           (after pip install -e .)
    python smoke_test.py              (the same, from a clone)
    ap1-run --config example/config_mini.json   (the mini run's config)

    Every setting, the endpoint_url and model included, comes from the
    config file; the environment supplies only the API key.

    Options (ap1-run --help) move the inputs and outputs from example/,
    reference/ and output/: --config, --fixture-dir, --output-dir,
    --ap1-text. --rescore <transcript> runs the scoring pass alone on a
    run's transcript (no endpoint, no key).

Two passes (SPEC §2): the execution pass sends every request and writes
the transcript (smoke_run.jsonl), with no scoring in it; the scoring pass
(runner/scoring_pass.py) then reads the transcript, never writing to it,
and writes the report, the adjudication sheets and the summary.

On Windows only, if AP1_SMOKE_API_KEY is not set, the runner will attempt
to read from Windows Credential Manager (target: ap1-smoke:openai).

NOTE ON REASONING MODELS:
  Reasoning models (e.g. gpt-5.6-sol) on /v1/chat/completions require
  reasoning_effort to be set when tools are supplied. Set
  "reasoning_effort": "none" inside the "sampling" sub-dict in
  config.json. The /v1/responses endpoint is the alternative the API
  suggests, but this runner targets /v1/chat/completions only.
"""

import os
import sys
import time

from ap1_run.execution.context import (
    build_delivered_context, lookup_collisions,
)
from ap1_run.execution.ap1_texts import (
    check_ap1_text_version, resolve_ap1_text,
)
from ap1_run.execution.engine import execute_item
from ap1_run.execution.seal import (
    SealError, perturbation_check, seal as create_seal, source_fields_check,
    verify_seal,
)
from ap1_run.execution.sealed_inputs import (
    check_reproducible, read_inputs, recompute_expected_values,
    sealed_compute,
)
from ap1_run.execution.seal_constants import declared_constants_check
from ap1_run.execution.version import (
    compute_runner_source_hash, resolve_runner_version,
)
from ap1_run.foundation import adapter
from ap1_run.foundation.config import (
    load_config, validate_kinds, validate_minimum_n,
)
from ap1_run.foundation.numeric import in_decimal_context
from ap1_run.runner.credentials import get_api_key
from ap1_run.runner.outputs import OUTPUT_FILES
from ap1_run.runner.scoring_pass import CONDITIONS, score_run
# The disclaimer is the scoring pass's; still importable as run.DISCLAIMER.
from ap1_run.runner.scoring_pass import DISCLAIMER  # noqa: F401
from ap1_run.runner.settings import (
    check_condition_guard, check_output_dir, parse_args, print_sampling,
)
from ap1_run.scoring.rescore import (
    PRE_REGISTRATION, rescore_transcript, write_pre_registration,
)

# The repository root: this file is src/ap1_run/run.py.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))


def main(argv=None):
    # -- Command line: where the inputs and outputs are --
    # The defaults are the shipped example, reference/ and output/.
    args = parse_args(sys.argv[1:] if argv is None else argv, BASE_DIR)
    refused = check_output_dir(args)
    if refused:
        return refused
    base_dir = BASE_DIR
    fixture_dir = args.fixture_dir

    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

    # -- The scoring pass alone, on a run's transcript (no key needed) --
    if args.rescore:
        return rescore(args)

    # -- Read API key (Rule 0c) --
    # The key is NEVER printed, echoed, logged, or written to any file.
    api_key = get_api_key()
    key_length = len(api_key)

    # -- Load configuration --
    # The endpoint and model, like every other setting, come from the
    # config file only: it is what gets validated and sealed (T3-80).
    config = load_config(args.config)

    print(f'Endpoint: {config["endpoint_url"]}')
    print(f'Model: {config["model"]}')
    print(f'API key: present ({key_length} chars)')
    print()

    # -- Sampling: exactly as the config declares it (T3-79) --
    print_sampling(config)

    # -- Load the inputs: each file is read once; the bytes read are the
    # bytes sealed and executed (T3-72). The ground-truth module is loaded
    # from ground_truth_example.py itself, not through the import path.
    # The fixture directory is on sys.path only while they load (for a
    # sibling module either imports), and is removed after, as
    # tools/verify_run_seal.py does: the engine's import of calculator_tool
    # finds the module loaded from its sealed bytes (sys.modules).
    sys.path.insert(0, fixture_dir)
    try:
        inputs = read_inputs(fixture_dir)
    finally:
        sys.path.remove(fixture_dir)
    fixture = inputs.fixture
    questions = inputs.questions
    gt_module = inputs.ground_truth
    # Its arithmetic runs in the shared Decimal context, for every guard,
    # the seal and the engine alike (T3-60; SPEC R0.4.1).
    gt_module.compute = in_decimal_context(gt_module.compute)

    # -- D5/D6 kinds (R0.1): refuse a label that names no fixed or defined
    # kind, then minimum-n: refuse an under-powered claim before any request --
    validate_kinds(questions)
    validate_minimum_n(config, questions['items'])

    # -- Output directory --
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)
    transcript_path = os.path.join(output_dir, 'smoke_run.jsonl')

    # Remove every file an earlier run wrote here: its transcript and
    # pre-registration record, and its scoring outputs, so a run that stops
    # before its own outputs leaves none of the earlier run's beside its
    # transcript (T3-38)
    for name in ('smoke_run.jsonl', PRE_REGISTRATION) + OUTPUT_FILES:
        old = os.path.join(output_dir, name)
        if os.path.exists(old):
            os.remove(old)

    # -- Tool definitions (R1.3: operator-declared, not runner-authored) --
    tools = config.get('tools')
    if not tools:
        print('ERROR: config.json must contain a "tools" array')
        return 1

    # -- System prompts (from config) --
    system_prompt_base = config.get('system_prompt_base')
    system_prompt_removed = config.get('system_prompt_instruction_removed')
    if not system_prompt_base or not system_prompt_removed:
        print('ERROR: config.json must contain system_prompt_base '
              'and system_prompt_instruction_removed')
        return 1

    # -- Runner version and source hash --
    runner_info = resolve_runner_version(base_dir)
    config['runner_version_tag'] = runner_info['version_tag']
    config['runner_version_commit'] = runner_info['version_commit']
    config['runner_modified'] = runner_info.get('version_modified', False)
    # runner_source_hash is NOT in config -- it is a separate seal
    # component so a verifier can distinguish code changes from config
    # changes. Computed here, passed to seal() as a separate argument.
    runner_source_hash = compute_runner_source_hash(base_dir)
    print(f'Runner version: {runner_info["version_tag"]} '
          f'({runner_info["version_commit"][:12]})')
    if runner_info.get('version_modified'):
        print(f'  WARNING: runner appears modified '
              f'(git HEAD: {runner_info.get("git_commit", "?")[:12]})')
    print(f'Runner source hash: {runner_source_hash[:16]}...')
    print()

    # -- Expected values: computed twice on the same contexts and refused
    # if they differ (R3.1, T3-48), then sealed and scored against --
    expected_values = check_reproducible(gt_module, fixture, questions)

    # -- R3.1 seal-time ground-truth guards --
    # The module must compute its expected values from its declared
    # source fields: refused (SealError) before sealing and before any
    # request if its output ignores a declared field, if it reads a field
    # it does not declare, or if it uses an undeclared numeric constant.
    perturbation_check(gt_module, fixture, questions)
    source_fields_check(gt_module, fixture, questions)
    declared_constants_check(gt_module, fixture, questions)
    print('Ground-truth guards (R3.1): PASSED (perturbation, source fields, '
          'declared constants)')
    print()

    # -- SEAL: R1.1 pre-registration record --
    # The real seal, not a sentinel. A live run without a valid seal
    # is refused, exactly as R1.1 requires. The AP-1 text is the one of
    # the config's ap1_version unless --ap1-text names it (V12-4).
    ap1_text_path = resolve_ap1_text(config, args.ap1_text, base_dir)
    seal_inputs = dict(
        config=config,
        fixture_path=inputs.paths['fixture'],
        questions_path=inputs.paths['questions'],
        ground_truth_path=inputs.paths['ground_truth'],
        calculator_path=inputs.paths['calculator'],
        ap1_text_path=ap1_text_path,
    )
    seal_record = create_seal(
        **seal_inputs, runner_source_hash=runner_source_hash,
        expected_values=expected_values, loaded=inputs.data,
        # R3.1: lookup collisions computed at seal and sealed (T3-75)
        lookup_collisions=lookup_collisions(
            sealed_compute(expected_values), fixture, questions))
    check_ap1_text_version(config, seal_record)
    seal_hash = seal_record['seal_hash']

    def check_seal():
        # R1.1: the sealed inputs are verified before the run sends any
        # request and again before its results are reported; any change
        # since the seal refuses the run, naming it (T3-17). The runner
        # source hash and the expected values are recomputed from disk,
        # not taken from the copies that went into the seal.
        try:
            current_values = recompute_expected_values(inputs.paths)
        except Exception as e:
            raise SealError(f'seal verification failed:\n  expected_values: '
                            f'cannot recompute: {type(e).__name__}: {e}')
        verify_seal(seal_record, **seal_inputs,
                    runner_source_hash=compute_runner_source_hash(base_dir),
                    expected_values=current_values,
                    lookup_collisions=lookup_collisions(
                        sealed_compute(current_values), fixture, questions))
    print(f'Lookup collisions (R3.1): {seal_record["lookup_collisions"]}')
    print(f'Seal hash: {seal_hash}')
    print(f'AP-1 text hash: {seal_record["ap1_text_hash"]}')
    print()

    # -- Run configuration --
    # Every one of these is a required field, validated by load_config
    # (repeat_count an int, answer_tolerance a Decimal): no defaults (R0.1).
    repeat_count = config['repeat_count']
    conditions = CONDITIONS
    items = questions['items']

    sampling = config['sampling']

    # -- Adapter wrapper (binds api_key) --
    def adapter_send(endpoint_url, *, messages, tools=None,
                     sampling=None, model=None, timeout=120):
        return adapter.send(
            endpoint_url, messages=messages, tools=tools,
            sampling=sampling, model=model, api_key=api_key,
            timeout=timeout)

    # -- Perturbation guard (R1.2): refuse the run unless the system prompt,
    # and only it, differs. Each condition then runs with what was checked.
    arms = check_condition_guard(
        config, os.path.join(fixture_dir, 'fixture.json'),
        system_prompt_base, system_prompt_removed, tools, sampling)

    check_seal()
    ground_truth_compute = sealed_compute(expected_values)

    # -- The pre-registration record, beside the transcript, so the run
    # can be scored again from them (scoring/rescore.py) --
    write_pre_registration(output_dir, seal_record=seal_record,
                           config=config)

    print(f'Running {len(items)} items x {len(conditions)} conditions x {repeat_count} repeats')
    print(f'Total requests: {len(items) * len(conditions) * repeat_count}')
    print('=' * 60)

    for condition in conditions:
        arm = arms[condition]

        for item in items:
            item_id = item['id']
            ctx = build_delivered_context(fixture, item['source_accounts'])
            gt = ground_truth_compute(item_id, ctx)

            # An underivable item is VOID: not sent (R1.2)
            if not gt.get('derivable', True):
                print(f'  {item_id}/{condition}: VOID (underivable)')
                continue

            for rep in range(1, repeat_count + 1):
                print(f'  {item_id}/{condition}/r{rep}: ', end='', flush=True)

                # === CALL engine.execute_item — THE TESTED PATH ===
                # A failed request (rate limit or transport error) comes
                # back UNMEASURED with its cause (T3-65).
                result = execute_item(
                    item,
                    condition=condition,
                    config=config,
                    fixture=fixture,
                    ground_truth_compute=ground_truth_compute,
                    adapter_send=adapter_send,
                    system_prompt=arm['system_prompt'],
                    tools=arm['tools'],
                    transcript_path=transcript_path,
                    seal_hash=seal_hash,
                    repeat=rep,
                )

                status = result.get('status', 'UNKNOWN')
                if status != 'EXECUTED':
                    print(status)
                    continue
                print(f'{status} | {result.get("evidence_class", "")} | '
                      f'{result.get("invocation_outcome", "")}')

                # Brief delay to avoid rate limiting
                time.sleep(0.5)

    # -- The seal again, before anything is reported (T3-17) --
    check_seal()

    # -- Pass 2: scoring (R2). Reads the transcript; never writes to it.
    # It scores against the sealed expected values (T3-48). --
    print()
    print('SCORING THE TRANSCRIPT (scoring pass: reads it, writes nothing '
          'back)')
    print('=' * 60)
    score_run(transcript_path, config=config, seal_record=seal_record,
              fixture=fixture, questions=questions,
              ground_truth_compute=ground_truth_compute,
              output_dir=output_dir)
    print(f'Transcript written to {transcript_path}')

    return 0


def rescore(args):
    """ap1-run --rescore: the scoring pass alone on args.rescore, with the
    run's config (--config) and inputs (--fixture-dir), into
    --output-dir. Returns the exit code."""
    print(f'Re-scoring transcript: {args.rescore}')
    print('=' * 60)
    rescore_transcript(args.rescore, config_path=args.config,
                       fixture_dir=args.fixture_dir,
                       output_dir=args.output_dir)
    print(f'Transcript scored (not changed): {args.rescore}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
