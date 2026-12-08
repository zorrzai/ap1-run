"""The test marks are used as pyproject.toml describes them.

- ``proposal(reason)``: one non-empty reason string, on a test that also
  names its finding, so ``pytest -m proposal`` lists every expectation that
  rests on the author's proposal rather than SPEC, AP-1 or a maintainer
  decision.
- ``provisional(reason)``: DEC-5's tests of today's behaviour in a module
  SPEC does not define, and the report, summary, console and sheet tests
  that show those modules' results; never on a strict xfail.
- A strict xfail is a test of the correct behaviour for a finding, so it
  carries a ``finding`` mark.
- Every ID a ``finding`` mark names is an entry in docs/REVIEW_FINDINGS.md,
  so a mistyped ID can't drop out of the ``git grep`` lookup the register
  describes.
- Both marks match an explicit inventory below, so a mark added, lost or
  widened to a whole parametrised test shows up here.

The marks are read from a collection of the whole suite in a subprocess
(marks_plugin.py), not from this session's items, so a run of one file, a
-k or a -m selection still checks every test. Floors on the counts make a
collection that finds nothing (a broken plugin, a path error) fail.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / 'docs' / 'REVIEW_FINDINGS.md'

# The inventory, without inspect-ai (its test files skip whole). Adding or
# removing a proposal or provisional mark means updating it here, in the
# same commit, so the change is visible. A reading the maintainer has decided
# carries no proposal mark; a comment at the test cites DEC-9 instead.
EXPECTED_PROPOSAL_CASES = (
    'tests/functional/test_step4_g9_spec_claims.py::test_run_sampling_environment_variable_changes_nothing[env0]',
    'tests/functional/test_step4_g9_spec_claims.py::test_run_sampling_environment_variable_changes_nothing[env1]',
    'tests/functional/test_step4_g9_spec_claims.py::test_run_sampling_environment_variable_changes_nothing[env2]',
    'tests/functional/test_step4_g9_spec_claims.py::test_run_with_config_mini_seals_exactly_that_files_settings',
    'tests/unit/foundation/test_config.py::test_load_config_example_config_mini_is_the_mini_runs_config',
    'tests/unit/foundation/test_config.py::test_minimum_n_minimum_named_is_the_declared_versions[D5-5-20]',
    'tests/unit/foundation/test_config.py::test_minimum_n_minimum_named_is_the_declared_versions[D6-1-10]',
    'tests/unit/runner/test_console.py::test_run_report_section_3h2_heading_starts_after_a_blank_line',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[15200 *]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[pi * e]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[x = 5]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_digits_extraction_cannot_read_go_to_adjudication[Total 144.00x]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_digits_extraction_cannot_read_go_to_adjudication[Total: 144.00USD]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_digits_extraction_cannot_read_go_to_adjudication[Total: USD144.00]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_later_percentage_answer_is_not_auto_matched[15.20 was my first guess, the real answer is 182.40%]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_later_percentage_answer_is_not_auto_matched[I first got $15.20 but the right answer is 182.4%]',
    "tests/unit/scoring/test_figure_id.py::test_identify_figure_later_percentage_answer_is_not_auto_matched[Monthly interest is $15.20. Actually no, it's 18.24%]",
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_percentage_valued_answer_auto_matches',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[Answer: $182.40. (Earlier I wrongly said $15.20.)]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[The answer is $182.40, not $15.20.]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[Total: $182.40; monthly: $15.20]',
    'tests/unit/tools/test_verify_run_seal.py::test_verify_run_makes_no_check_against_on_disk_configs',
)
EXPECTED_PROVISIONAL_CASES = {
    'tests/unit/reporting/test_adjudication.py': 4,
    'tests/unit/reporting/test_report.py': 17,
    'tests/unit/runner/test_console.py': 6,
    'tests/unit/runner/test_summary.py': 4,
    'tests/unit/scoring/provenance/test_classify.py': 2,
    'tests/unit/scoring/provenance/test_trace.py': 4,
    'tests/unit/scoring/test_operation_correctness.py': 107,
    'tests/unit/scoring/test_release_coverage.py': 31,
}
MIN_STRICT_XFAIL_CASES = 56


@pytest.fixture(scope='module')
def collected(tmp_path_factory):
    dump = tmp_path_factory.mktemp('marks') / 'marks.json'
    env = dict(os.environ, AP1_MARKS_DUMP=str(dump),
               PYTHONPATH=os.pathsep.join(
                   [str(ROOT / 'tests' / 'conformance'), str(ROOT / 'src'),
                    os.environ.get('PYTHONPATH', '')]))
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'pytest', '--collect-only', '-q',
         '-p', 'no:cacheprovider', '-p', 'marks_plugin'],
        cwd=ROOT, env=env, capture_output=True, text=True)
    assert dump.exists(), result.stdout[-2000:] + result.stderr[-2000:]
    return json.loads(dump.read_text('utf-8'))


def test_marks_collection_covers_the_suite(collected):
    strict = [t for t in collected if t['strict_xfail']]
    assert len(strict) >= MIN_STRICT_XFAIL_CASES, len(strict)


def test_proposal_marks_are_the_expected_inventory(collected):
    found = sorted(t['nodeid'] for t in collected if t['proposal'])
    expected = sorted(EXPECTED_PROPOSAL_CASES)
    assert (sorted(set(found) - set(expected)),
            sorted(set(expected) - set(found))) == ([], [])


def test_provisional_marks_are_the_expected_inventory(collected):
    found = {}
    for t in collected:
        if t['provisional']:
            path = t['nodeid'].split('::')[0]
            found[path] = found.get(path, 0) + 1
    assert found == EXPECTED_PROVISIONAL_CASES


def test_provisional_marks_have_a_dec5_reason_and_no_strict_xfail(collected):
    bad = []
    for t in collected:
        for mark in t['provisional']:
            args = mark['args']
            # DEC-5: a module without a SPEC section, the code its
            # provisional definition
            if (len(args) != 1 or not isinstance(args[0], str)
                    or not args[0].startswith('DEC-5')):
                bad.append((t['nodeid'], 'reason'))
        if t['provisional'] and t['strict_xfail']:
            bad.append((t['nodeid'], 'provisional strict xfail'))
    assert bad == []


def test_proposal_marks_have_a_reason_and_a_finding(collected):
    bad = []
    for t in collected:
        for mark in t['proposal']:
            args = mark['args']
            if (len(args) != 1 or not isinstance(args[0], str)
                    or not args[0].strip() or mark['kwargs']):
                bad.append((t['nodeid'], 'reason'))
        if t['proposal'] and not t['finding']:
            bad.append((t['nodeid'], 'no finding mark'))
    assert bad == []


def test_strict_xfails_name_their_finding(collected):
    bad = [t['nodeid'] for t in collected
           if t['strict_xfail'] and not t['finding']]
    assert bad == []


# An entry's heading line: **T3-3 · high · ...**, **S3-G1-5 · ...**
REGISTER_ENTRY = re.compile(r'^\*\*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+) · ', re.M)
# A finding mark written out in a test file, for the files that skip whole
# without an optional dependency and so are not collected
FINDING_MARK = re.compile(r'mark\.finding\(([^)]*)\)')
QUOTED = re.compile(r"""['"]([^'"]*)['"]""")
MIN_REGISTER_ENTRIES = 150


def test_finding_marks_name_ids_in_the_register(collected):
    ids = set(REGISTER_ENTRY.findall(REGISTER.read_text('utf-8')))
    assert len(ids) >= MIN_REGISTER_ENTRIES, len(ids)
    bad = {(t['nodeid'], i) for t in collected
           for mark in t['finding'] for i in mark if i not in ids}
    for path in sorted((ROOT / 'tests').rglob('*.py')):
        for args in FINDING_MARK.findall(path.read_text('utf-8')):
            bad |= {(str(path.relative_to(ROOT)), i)
                    for i in QUOTED.findall(args) if i not in ids}
    assert sorted(bad) == []
