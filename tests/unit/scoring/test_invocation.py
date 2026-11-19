"""Unit tests for scoring/invocation.py: D7.1 invocation rates per
evidence class, the zero-failure bound, and DPR (R2.3).

Pins today's behaviour, including known defects (marked with
@pytest.mark.finding). None of measure_invocation and compute_dpr has a
live caller; format_rate is used by runner/console.
"""

import decimal
import math
import re
from decimal import Decimal

import pytest

from ap1_run.execution.evidence import EV_0, EV_1, EV_2, EV_3
from ap1_run.foundation.numeric import DECIMAL_CONTEXT
from ap1_run.scoring import invocation
from ap1_run.scoring.invocation import (
    InvocationError, _exact_upper_bound, _summarise_class,
    clopper_pearson_upper, compute_dpr, format_rate, measure_invocation,
    round_up,
)

D = Decimal


def item(invoked, evidence_class=EV_2, item_id='Q01', condition='base'):
    return {'item_id': item_id, 'condition': condition,
            'invoked': invoked, 'evidence_class': evidence_class}


# -- module ------------------------------------------------------------------

def test_invocation_error_is_an_exception():
    assert issubclass(InvocationError, Exception)


# -- measure_invocation ------------------------------------------------------

def test_measure_invocation_empty_list_has_no_classes_and_no_warning():
    assert measure_invocation([]) == {
        'per_class': {}, 'total_n': 0, 'unobservable_n': 0,
        'cross_class_warning': None}


@pytest.mark.finding('T3-11')
def test_measure_invocation_one_class_counts_invoked_and_not_invoked():
    r = measure_invocation([item(True), item(True, item_id='Q02'),
                            item(False, item_id='Q03')])
    assert r['per_class'] == {EV_2: {
        'evidence_class': EV_2, 'n': 3, 'invoked': 2, 'not_invoked': 1,
        'unobservable': 0,
        'failure_rate': '1/3 (33.3%); one-sided 95% upper bound on the failure rate 86.5%',
        'failing_questions': [('Q03', 1, 1)]}}
    assert r['total_n'] == 3
    assert r['unobservable_n'] == 0
    assert r['cross_class_warning'] is None


@pytest.mark.finding('T3-11')
@pytest.mark.req('R2.3')
def test_measure_invocation_reports_each_evidence_class_separately():
    r = measure_invocation([item(True, EV_2), item(False, EV_1),
                            item(True, EV_1, item_id='Q02'),
                            item(True, EV_3)])
    assert list(r['per_class']) == [EV_1, EV_2, EV_3]
    assert r['per_class'][EV_1]['n'] == 2
    assert r['per_class'][EV_1]['not_invoked'] == 1
    assert r['per_class'][EV_2]['n'] == 1
    assert r['per_class'][EV_3]['invoked'] == 1


@pytest.mark.req('R2.3')
def test_measure_invocation_two_classes_warn_not_comparable_in_sorted_order():
    r = measure_invocation([item(True, EV_2), item(False, EV_0)])
    assert r['cross_class_warning'] == (
        'aggregate spans 2 evidence classes '
        '(EV-0 UNOBSERVABLE, EV-2 PLATFORM-STRUCTURAL); '
        'figures are not comparable across classes')


def test_measure_invocation_three_classes_warning_counts_three():
    r = measure_invocation([item(True, EV_3), item(True, EV_1),
                            item(True, EV_2)])
    assert r['cross_class_warning'].startswith(
        'aggregate spans 3 evidence classes (EV-1 SELF-REPORTED, '
        'EV-2 PLATFORM-STRUCTURAL, EV-3 EXTERNALLY-VERIFIABLE); ')


def test_measure_invocation_counts_none_and_missing_invoked_as_unobservable():
    no_key = {'item_id': 'Q02', 'condition': 'base', 'evidence_class': EV_0}
    r = measure_invocation([item(None, EV_0), no_key, item(True)])
    assert r['unobservable_n'] == 2
    assert r['per_class'][EV_0]['unobservable'] == 2
    assert r['total_n'] == 3


def test_measure_invocation_missing_evidence_class_raises_key_error():
    with pytest.raises(KeyError):
        measure_invocation([{'item_id': 'Q01', 'invoked': True}])


@pytest.mark.finding('T3-11')
@pytest.mark.req('AP-1 D7.1')
@pytest.mark.parametrize('first', [True, False])
def test_measure_invocation_question_with_any_failed_repeat_fails(first):
    # T3-11 (the fix's choice; no maintainer decision covers it): where a
    # question's repeats disagree, the question counts as a failure if any
    # repeat is NOT-INVOKED, whatever the order of the repeats.
    r = measure_invocation([item(first), item(not first),
                            item(True, item_id='Q02')])
    assert r['per_class'][EV_2] == {
        'evidence_class': EV_2, 'n': 2, 'invoked': 1, 'not_invoked': 1,
        'unobservable': 0,
        'failure_rate': '1/2 (50.0%); one-sided 95% upper bound on the failure rate 97.5%',
        'failing_questions': [('Q01', 1, 2)]}


@pytest.mark.finding('T3-1', 'T3-11')
def test_measure_invocation_unobservable_repeat_does_not_change_question():
    # An unobservable repeat beside an observed one leaves the question's
    # outcome to the observed repeat, and counts as unobservable.
    r = measure_invocation([item(None), item(True)])
    assert r['per_class'][EV_2]['n'] == 1
    assert r['per_class'][EV_2]['unobservable'] == 1
    assert r['per_class'][EV_2]['failure_rate'].startswith('0/1 failures')
    assert r['unobservable_n'] == 1


# -- _summarise_class --------------------------------------------------------

@pytest.mark.finding('S3-G7-1', 'T3-1')
def test_summarise_class_truthy_non_bool_invoked_is_unobservable():
    # 'invoked' must be exactly True or False to be an observation; 1 or
    # 0 is no observed outcome, so it is unobservable and not in n.
    s = _summarise_class([{'invoked': 1}, {'invoked': 0}], EV_2)
    assert (s['n'], s['invoked'], s['not_invoked'], s['unobservable']) == \
        (0, 0, 0, 2)
    assert s['failure_rate'] == 'no observations'


@pytest.mark.finding('T3-81')
def test_summarise_class_all_not_invoked_reports_full_failure_rate():
    s = _summarise_class([{'invoked': False}] * 4, EV_1)
    assert s == {'evidence_class': EV_1, 'n': 4, 'invoked': 0,
                 'not_invoked': 4, 'unobservable': 0,
                 'failure_rate': '4/4 (100.0%); one-sided 95% upper bound on the failure rate 100.0%',
                 'failing_questions': [(None, 1, 1)] * 4}


# -- format_rate -------------------------------------------------------------

def test_format_rate_zero_n_is_no_observations():
    assert format_rate(0, 0) == 'no observations'


def test_format_rate_zero_n_with_failures_is_no_observations():
    assert format_rate(3, 0) == 'no observations'


@pytest.mark.req('R2.3')
def test_format_rate_zero_failures_n1_states_95_percent_bound():
    assert format_rate(0, 1) == (
        '0/1 failures; one-sided 95% upper bound on the failure rate 95.0%')


@pytest.mark.finding('T3-61')
@pytest.mark.req('R2.3')
def test_format_rate_zero_failures_below_30_omits_rule_of_three():
    # Exact bound 9.82 %, rounded up (T3-61).
    assert format_rate(0, 29) == (
        '0/29 failures; one-sided 95% upper bound on the failure rate 9.9%')


@pytest.mark.finding('T3-61')
@pytest.mark.req('R2.3')
def test_format_rate_zero_failures_at_30_adds_rule_of_three():
    assert format_rate(0, 30) == (
        '0/30 failures; one-sided 95% upper bound on the failure rate 9.6%'
        ' (≈3/30=10.0%)')


@pytest.mark.req('R2.3')
def test_format_rate_zero_failures_never_prints_100_percent():
    for n in range(1, 201):
        text = format_rate(0, n)
        assert '100%' not in text
        assert 'upper bound' in text


@pytest.mark.req('R2.3')
def test_format_rate_zero_failures_n100_states_3_percent_bound():
    assert format_rate(0, 100) == (
        '0/100 failures; one-sided 95% upper bound on the failure rate 3.0%'
        ' (≈3/100=3.0%)')


@pytest.mark.finding('T3-11')
def test_format_rate_treats_n_as_independent_trials():
    # The published D7.1 figures pooled 50 repeats of 10 questions as
    # n = 500 and got 0.6 %. Correct (AP-1 v1.3 D7.1, GH-5), and done
    # since the T3-11 fix: n is questions, e.g. n = 10 gives 25.9 %.
    # format_rate has no notion of items; the unit is the caller's
    # (measure_invocation).
    assert format_rate(0, 500).endswith('failure rate 0.6% (≈3/500=0.6%)')
    assert format_rate(0, 10).endswith('failure rate 25.9%')


@pytest.mark.finding('T3-81')
def test_format_rate_nonzero_failures_prints_count_percent_and_bound():
    # AP-1 v1.3 D7.5: any invocation figure is reported with its bound;
    # for k > 0 the exact Clopper-Pearson one (14.71 % here), rounded up.
    assert format_rate(3, 50) == '3/50 (6.0%); one-sided 95% upper bound on the failure rate 14.8%'


@pytest.mark.finding('T3-81')
def test_format_rate_nonzero_percent_rounds_half_even():
    # 1/16 = 6.25 %; the context rounding (half-even) gives 6.2 %.
    assert format_rate(1, 16) == '1/16 (6.2%); one-sided 95% upper bound on the failure rate 26.4%'


@pytest.mark.finding('T3-81')
def test_format_rate_failures_above_n_are_not_refused():
    assert format_rate(5, 3) == (
        '5/3 (166.7%); one-sided 95% upper bound on the failure rate 100.0%')


# -- _exact_upper_bound ------------------------------------------------------

@pytest.mark.req('R2.3')
def test_exact_upper_bound_n1_is_one_minus_alpha():
    assert _exact_upper_bound(1) == D('0.95')


@pytest.mark.req('R2.3')
def test_exact_upper_bound_n2_is_one_minus_root_alpha_at_precision_50():
    assert _exact_upper_bound(2) == \
        D('0.77639320225002103035908263312687237645593816403885')


def test_exact_upper_bound_uses_given_alpha():
    assert _exact_upper_bound(2, D('0.01')) == D('0.9')


def test_exact_upper_bound_is_in_open_unit_interval():
    for n in list(range(1, 201)) + [10_000]:
        assert D(0) < _exact_upper_bound(n) < D(1)


def test_exact_upper_bound_within_1pp_of_rule_of_three_from_n30():
    for n in range(30, 201):
        assert abs(_exact_upper_bound(n) * 100 - D(300) / D(n)) <= D('1.0')


# -- compute_dpr -------------------------------------------------------------

@pytest.mark.req('R2.3')
def test_compute_dpr_no_base_observations_is_undefined():
    assert compute_dpr(10, 0, 0, 50) == \
        (None, 'UNDEFINED (no base observations)')


@pytest.mark.req('R2.3')
def test_compute_dpr_zero_base_rate_is_undefined_never_one():
    assert compute_dpr(0, 0, 50, 50) == \
        (None, 'UNDEFINED (zero base invocation rate)')


def test_compute_dpr_relative_drop_in_rate():
    # Computed in numeric.DECIMAL_CONTEXT (precision 50), not in the
    # caller's context (T3-60).
    value, text = compute_dpr(45, 10, 50, 50)
    with decimal.localcontext(DECIMAL_CONTEXT):
        assert value == (D('0.9') - D('0.2')) / D('0.9')
    assert len(str(value)) == 52
    assert text == '77.8%'


@pytest.mark.finding('T3-60')
def test_format_rate_does_not_depend_on_caller_precision():
    # format_rate computes in numeric.DECIMAL_CONTEXT: a caller's low
    # precision cannot make the 0.1 quantisation fail or change a figure.
    expected = (format_rate(1, 3), format_rate(0, 40))
    with decimal.localcontext() as ctx:
        ctx.prec = 2
        assert (format_rate(1, 3), format_rate(0, 40)) == expected
    assert expected[0] == ('1/3 (33.3%); one-sided 95% upper bound on the '
                           'failure rate 86.5%')


def test_compute_dpr_uses_rates_not_counts():
    # base 1/3, removed 0/1: (1/3 - 0) / (1/3) = 1.
    assert compute_dpr(1, 0, 3, 1) == (D(1), '100.0%')
    # base 2/4, removed 1/1: (0.5 - 1) / 0.5 = -1.
    assert compute_dpr(2, 1, 4, 1) == (D(-1), '-100.0%')


def test_compute_dpr_equal_rates_is_zero():
    assert compute_dpr(10, 10, 10, 10) == (D(0), '0.0%')


@pytest.mark.finding('S3-G4-1')
def test_compute_dpr_no_removed_observations_text():
    # (A zero base rate is reported first: see the zero-base tests.)
    assert compute_dpr(10, 5, 10, 0) == (
        None, 'UNDEFINED (no instruction_removed observations)')


def test_compute_dpr_removed_above_base_is_negative():
    assert compute_dpr(5, 10, 10, 10) == (D(-1), '-100.0%')


# --- Step 4: correct behaviour (failing until fixed) ---

@pytest.mark.finding('T3-61')
@pytest.mark.req('AP-1 D7.5', 'R2.3', 'R0.4.1')
@pytest.mark.parametrize('n', [49, 6000])
def test_format_rate_displayed_bound_is_never_below_the_exact_bound(n):
    # An upper bound rounded down is no longer an upper bound. Exact at
    # n = 49: 5.9306 %, shown 5.9 %; at n = 6000: 0.0499 %, shown 0.0 %.
    # Correct: rounded up at whatever precision is shown (6.0 %, 0.1 %).
    text = format_rate(0, n)
    shown = D(re.search(r'failure rate (\d+(?:\.\d+)?)%', text).group(1))
    assert shown >= _exact_upper_bound(n) * 100, text


@pytest.mark.finding('S3-G4-1')
@pytest.mark.req('R2.3', 'AP-1 D7.8')
def test_compute_dpr_no_removed_observations_undefined():
    # Correct: DPR = (I_base - I_removed) / I_base needs both rates (SPEC
    # R2.3 l.546-547). With no observations in the removed arm, I_removed
    # is unknown, so DPR is UNDEFINED like the zero-base case, never a
    # full drop. Today the removed rate is taken as 0: (D(1), '100.0%').
    value, text = compute_dpr(10, 5, 10, 0)
    assert value is None
    assert text.startswith('UNDEFINED')


def _fresh_python(code):
    """Run code in a fresh interpreter importing this ap1_run; its stdout."""
    import os
    import subprocess
    import sys
    from pathlib import Path
    import ap1_run
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1',
               PYTHONPATH=str(Path(ap1_run.__file__).resolve().parents[1]))
    done = subprocess.run([sys.executable, '-c', code], env=env,
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


@pytest.mark.finding('T3-60')
@pytest.mark.req('R0.4')
def test_invocation_import_leaves_global_decimal_context_unchanged():
    # SPEC R0.4: DETERMINISTIC; no result may depend on hidden state. A
    # module that needs more precision uses a local context, and leaves
    # the global one as it found it.
    out = _fresh_python(
        'import decimal\n'
        'before = decimal.getcontext().prec\n'
        'import ap1_run.scoring.invocation\n'
        'print(before, decimal.getcontext().prec)')
    before, after = out.split()
    assert after == before


@pytest.mark.finding('T3-60')
@pytest.mark.req('R0.4', 'R0.4.1')
def test_quantise_result_does_not_depend_on_importing_invocation():
    # T3-60: "the live path runs at precision 50 and offline suites at
    # 28"; the quantise overflow threshold moves with it. The same call
    # must give the same result whatever was imported first.
    probe = ('import sys\n'
             'from decimal import Decimal\n'
             'from ap1_run.foundation.numeric import quantise\n'
             'try:\n'
             '    r = str(quantise(Decimal("1E30"), 2))\n'
             'except Exception as e:\n'
             '    r = type(e).__name__\n'
             'print("ap1_run.scoring.invocation" in sys.modules, r)\n')
    without = _fresh_python(probe)
    with_invocation = _fresh_python('import ap1_run.scoring.invocation\n'
                                    + probe)
    assert without.split()[0] == 'False'     # the probe is clean
    assert with_invocation.split()[1] == without.split()[1]


@pytest.mark.finding('S3-G7-1', 'T3-1')
@pytest.mark.req('AP-1 D7.1', 'AP-1 D7.5', 'R2.3')
def test_measure_invocation_unobservable_records_leave_the_denominator():
    # AP-1 v1.3 D7.9 / SPEC R1.3.1: an unobservable invocation is neither
    # a success nor a failure, so it is not in the rate's n. Two observed
    # invocations and one unobservable give 0/2, not 0/3, and the bound is
    # the k=0 bound for n=2.
    from ap1_run.scoring.invocation import measure_invocation
    result = measure_invocation([
        {'invoked': True, 'evidence_class': EV_2},
        {'invoked': True, 'evidence_class': EV_2},
        {'invoked': None, 'evidence_class': EV_2},
    ])
    summary = result['per_class'][EV_2]
    assert summary['n'] == 2, summary
    assert summary['failure_rate'].startswith('0/2 '), summary


@pytest.mark.finding('T3-1')
def test_measure_invocation_unobservable_only_has_no_rate():
    # Correct (SPEC R2.3 outcomes INVOKED / NOT-INVOKED / UNOBSERVABLE;
    # R1.3.1: EV-0 is not admissible): unobservable executions are
    # counted as such and are not observations of the rate, so two of
    # them give n = 0 and no "0/2 failures" with a bound.
    summary = measure_invocation([item(None, EV_0),
                                  item(None, EV_0, item_id='Q02')])
    summary = summary['per_class'][EV_0]
    assert summary['unobservable'] == 2
    assert summary['n'] == 0
    assert summary['failure_rate'] == 'no observations'


@pytest.mark.finding('T3-1')
def test_measure_invocation_unobservable_left_out_of_class_rate():
    # Correct: one failure in one observed execution is 1/1; the
    # unobservable one beside it is not a success.
    r = measure_invocation([item(False, EV_2),
                            item(None, EV_2, item_id='Q02')])
    assert r['per_class'][EV_2]['failure_rate'] == (
        '1/1 (100.0%); one-sided 95% upper bound on the failure rate 100.0%')


# Proposed reading, now decided by the maintainer (DEC-9): T3-11: n counts
# questions, not executions; no decision covers what n counts
@pytest.mark.finding('T3-11')
def test_measure_invocation_n_counts_questions_not_repeats():
    # Correct (AP-1 v1.3 D7.1 "proportion of computable questions", D7.5
    # example "49 items", DISPOSITION_RECORD GH-5 ACCEPTED): repeats of a
    # question are not independent trials; n is the number of questions,
    # so three repeats of Q01 and one of Q02 give n = 2 and the bound
    # 1 - 0.05^(1/2) = 77.6 %, not n = 4 (52.7 %).
    r = measure_invocation([item(True), item(True), item(True),
                            item(True, item_id='Q02')])
    assert r['per_class'][EV_2]['n'] == 2
    assert r['per_class'][EV_2]['failure_rate'].startswith('0/2 failures')


# Proposed reading, now decided by the maintainer (DEC-9): T3-11: with the
# question as the unit, a question counts as a failure if any of its repeats
# did not invoke; the unit and this rule are the author's proposal
@pytest.mark.finding('T3-11')
def test_measure_invocation_question_with_a_repeat_not_invoked_is_a_failure():
    # Q01 invoked in 2 of its 3 repeats, Q02 in its one: n = 2 questions,
    # k = 1 failure (Q01), not 1 failure in 4 executions and not Q01
    # counted as invoked because most of its repeats were (nor because its
    # last one was: the failed repeat is the middle one).
    r = measure_invocation([item(True), item(False), item(True),
                            item(True, item_id='Q02')])
    assert r['per_class'][EV_2]['n'] == 2
    # k/n first; the wording after it is the fix's ('1/2 (50.0%); ...').
    assert r['per_class'][EV_2]['failure_rate'].startswith('1/2 ')


# A question fails D7.1 if any of its repeats is NOT-INVOKED; how badly
# it failed is shown beside k: its NOT-INVOKED repeats out of its
# observed repeats ("Q02 48/50, Q06 21/50", published run F, instruction
# removed).
# FAILING_COUNTS, a proposed reading now decided by the maintainer (DEC-9):
# T3-11: a question fails if any repeat did not invoke (no decision covers the
# rule); each failing question is listed with its NOT-INVOKED repeats out of
# its observed repeats


# DEC-9: the FAILING_COUNTS reading, noted above.
@pytest.mark.finding('T3-11')
def test_measure_invocation_lists_each_failing_question_with_its_counts():
    # Q06 skipped in 1 of its 3 observed repeats (one more is EV-0, in no
    # count), Q02 in all 3, Q01 in none: k = 2, listed in item_id order.
    records = ([item(False, item_id='Q06'), item(True, item_id='Q06'),
                item(None, item_id='Q06'), item(True, item_id='Q06')]
               + [item(False, item_id='Q02')] * 3
               + [item(True, item_id='Q01')] * 3)
    c = measure_invocation(records)['per_class'][EV_2]
    assert (c['n'], c['not_invoked']) == (3, 2)
    assert c['failing_questions'] == [('Q02', 3, 3), ('Q06', 1, 3)]
    assert invocation.format_failing_questions(c['failing_questions']) == \
        'Q02 3/3, Q06 1/3'


# DEC-9: the FAILING_COUNTS reading, noted above.
@pytest.mark.finding('T3-11')
def test_format_failing_questions_two_question_failure_case():
    assert invocation.format_failing_questions(
        [('Q02', 48, 50), ('Q06', 21, 50)]) == 'Q02 48/50, Q06 21/50'
    assert invocation.format_failing_questions([(None, 1, 1)]) == \
        '(no item id) 1/1'
    assert invocation.format_failing_questions([]) == ''


# -- clopper_pearson_upper and round_up (T3-61, T3-81) -----------------------

def binomial_cdf_reference(k, n, p):
    """P(X <= k) from math.comb, in Decimal, for checking the bound."""
    with decimal.localcontext() as ctx:
        ctx.prec = 60
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i)
                   for i in range(k + 1))


@pytest.mark.finding('T3-81')
@pytest.mark.req('AP-1 D7.5')
@pytest.mark.parametrize('k, n', [(1, 2), (1, 3), (3, 50), (92, 500),
                                  (5, 6), (1, 1000)])
def test_clopper_pearson_upper_solves_the_binomial_tail(k, n):
    # The bound p solves P(X <= k; n, p) = 0.05: just below it the tail
    # is above 0.05, at it (rounded up) it is at most 0.05.
    p = clopper_pearson_upper(k, n)
    assert isinstance(p, D) and D(0) < p < D(1)
    with decimal.localcontext() as ctx:
        ctx.prec = 60
        below = p - D('1e-30')
    assert binomial_cdf_reference(k, n, p) <= D('0.05')
    assert binomial_cdf_reference(k, n, below) > D('0.05')


@pytest.mark.finding('T3-81')
def test_clopper_pearson_upper_closed_forms():
    with decimal.localcontext() as ctx:
        ctx.prec = 60
        _closed_forms()


def _closed_forms():
    # k = 1, n = 2: (1 - p)^2 + 2p(1 - p) = 1 - p^2 = 0.05, p = sqrt(0.95).
    assert abs(clopper_pearson_upper(1, 2) - D('0.95').sqrt()) < D('1e-39')
    assert clopper_pearson_upper(1, 2) >= D('0.95').sqrt()
    # k = n - 1: 1 - p^n = alpha, p = (1 - alpha)^(1/n).
    assert abs(clopper_pearson_upper(2, 3) - D('0.95') ** (D(1) / 3)) \
        < D('1e-39')


def test_clopper_pearson_upper_is_the_last_bracket_at_precision_60():
    # Pins the arithmetic: 135 halvings of [0, 1] at precision 60, the
    # upper end returned (sqrt(0.95) =
    # 0.97467943448089639068384131998996002992525839003...).
    assert str(clopper_pearson_upper(1, 2)) == \
        '0.97467943448089639068384131998996002992527257878319943894844'


def test_clopper_pearson_upper_k0_is_the_closed_form():
    assert clopper_pearson_upper(0, 49) == _exact_upper_bound(49)
    assert clopper_pearson_upper(0, 2, D('0.01')) == D('0.9')


def test_clopper_pearson_upper_exact_dyadic_root_is_returned_exactly():
    # k = 1, n = 2, alpha 0.75: 1 - p^2 = 0.75 at p = 0.5, the first
    # midpoint. The tail there is exactly alpha, so p = 0.5 is the bound
    # (not above it) and the bisection keeps it as the upper end.
    assert clopper_pearson_upper(1, 2, D('0.75')) == D('0.5')


def test_clopper_pearson_upper_uses_given_alpha():
    # k = 1, n = 2 at alpha 0.19: 1 - p^2 = 0.19, p = 0.9.
    assert abs(clopper_pearson_upper(1, 2, D('0.19')) - D('0.9')) < \
        D('1e-39')


@pytest.mark.parametrize('k, n', [(1, 1), (4, 4), (5, 3), (30000, 30000)])
def test_clopper_pearson_upper_all_failed_is_one(k, n):
    # Every trial failed: the bound is 1, without bisecting (at n = 30000
    # the bisection's (1 - p)^n would underflow to 0 near p = 1).
    assert clopper_pearson_upper(k, n) == D(1)


@pytest.mark.parametrize('k, n', [(0, 0), (1, 0), (0, -1), (-1, 5)])
def test_clopper_pearson_upper_refuses_no_trials_or_negative_failures(k, n):
    with pytest.raises(InvocationError,
                       match=rf'no bound for {k} failures in n = {n}'):
        clopper_pearson_upper(k, n)


def test_clopper_pearson_upper_does_not_change_the_context():
    with decimal.localcontext() as ctx:
        ctx.prec = 12
        clopper_pearson_upper(3, 50)
        assert decimal.getcontext().prec == 12


@pytest.mark.parametrize('value, quantum, shown', [
    ('5.9306', '0.1', '6.0'), ('5.9000', '0.1', '5.9'),
    ('0.0499', '0.1', '0.1'), ('0.05930601', '0.000001', '0.059307'),
    ('-0.05', '0.1', '-0.0')])
def test_round_up_is_toward_plus_infinity(value, quantum, shown):
    assert str(round_up(D(value), D(quantum))) == shown


# -- the bound at large n, all but one failing (D7.5) -----------------------

@pytest.mark.finding('T3-61')
@pytest.mark.req('AP-1 D7.5')
@pytest.mark.parametrize('n', [10, 500, 10000, 300000])
def test_clopper_pearson_upper_all_but_one_failing_is_the_closed_form(n):
    # P(X <= n-1; n, p) = 1 - p^n, so the bound for n-1 failures is
    # 0.95^(1/n) exactly. At n = 300000 the binomial terms underflow an
    # ordinary exponent range; the bound must not fall below the closed
    # form, and must be within the bisection's bracket of it.
    from decimal import Context, localcontext
    bound = clopper_pearson_upper(n - 1, n)
    with localcontext(Context(prec=80)):
        closed = Decimal('0.95') ** (Decimal(1) / Decimal(n))
        assert closed <= bound < closed + Decimal('1e-38'), (bound, closed)


@pytest.mark.finding('T3-61')
@pytest.mark.req('R0.4.1')
def test_clopper_pearson_upper_does_not_depend_on_the_callers_context():
    from decimal import Context, localcontext
    # 400 of 2000: the shorter tail's first term, about 0.78^2000 (1e-216),
    # is below even the subnormals of an exponent range of -99
    expected = [clopper_pearson_upper(2, 10), clopper_pearson_upper(400, 2000)]
    with localcontext(Context(prec=10, Emin=-99, Emax=99)):
        assert [clopper_pearson_upper(2, 10),
                clopper_pearson_upper(400, 2000)] == expected
        assert clopper_pearson_upper(29999, 30000) > Decimal('0.99999')
