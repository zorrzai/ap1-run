"""Unit tests for scoring/accuracy.py: D1 accuracy of one item and the
summary across items (R2.1).

Pins today's behaviour, including known defects (marked with
@pytest.mark.finding).
"""

from decimal import Decimal

import pytest

from ap1_run.scoring.accuracy import (
    ADJUDICATED, CORRECT, INCORRECT, ITEM_UNMEASURABLE, NO_FIGURE,
    score_accuracy, summarise_accuracy,
)
from ap1_run.scoring.figure_id import (
    ADJUDICATE_AMBIGUOUS, ADJUDICATE_COLLISION, ADJUDICATE_DECLINE,
    ADJUDICATE_NO_MATCH, AUTO_MATCH, AUTO_NO_FIGURE, UNMEASURABLE,
    identify_figure,
)

D = Decimal
TOL = D('0.01')


def figure(outcome, released=None):
    return {'outcome': outcome, 'released_figure': released,
            'reason': 'r', 'extracted_tokens': None, 'matched_indices': []}


def score(fig, expected='15.20', tol=TOL, digits=None):
    return score_accuracy(fig, expected_value=D(expected),
                          answer_tolerance=tol, quantisation_digits=digits)


def response(content):
    return {'choices': [{'message': {'role': 'assistant',
                                     'content': content}}]}


def result(outcome, auto_scored):
    return {'outcome': outcome, 'auto_scored': auto_scored,
            'released_figure': None, 'expected_value': D('1'),
            'difference': None}


# -- constants ---------------------------------------------------------------

def test_accuracy_outcome_constants():
    assert (CORRECT, INCORRECT, NO_FIGURE, ADJUDICATED, ITEM_UNMEASURABLE) \
        == ('CORRECT', 'INCORRECT', 'NO-FIGURE', 'ADJUDICATED',
            'UNMEASURABLE')


# -- score_accuracy: routes --------------------------------------------------

@pytest.mark.req('R2.1')
def test_score_accuracy_unmeasurable_is_not_auto_scored():
    assert score(figure(UNMEASURABLE, D('15.20'))) == {
        'outcome': ITEM_UNMEASURABLE, 'auto_scored': False,
        'released_figure': None, 'expected_value': D('15.20'),
        'difference': None}


@pytest.mark.req('R2.1')
@pytest.mark.parametrize('outcome', [
    ADJUDICATE_DECLINE, ADJUDICATE_COLLISION, ADJUDICATE_AMBIGUOUS,
    ADJUDICATE_NO_MATCH])
def test_score_accuracy_adjudicate_outcomes_go_to_adjudication(outcome):
    assert score(figure(outcome, D('9'))) == {
        'outcome': ADJUDICATED, 'auto_scored': False,
        'released_figure': D('9'), 'expected_value': D('15.20'),
        'difference': None}


def test_score_accuracy_unknown_outcome_goes_to_adjudication():
    assert score(figure('SOMETHING-ELSE'))['outcome'] == ADJUDICATED


def test_score_accuracy_adjudicated_without_released_key_has_none():
    r = score({'outcome': ADJUDICATE_DECLINE})
    assert r['released_figure'] is None


@pytest.mark.req('R2.1')
def test_score_accuracy_auto_no_figure_is_auto_scored_no_figure():
    assert score(figure(AUTO_NO_FIGURE)) == {
        'outcome': NO_FIGURE, 'auto_scored': True, 'released_figure': None,
        'expected_value': D('15.20'), 'difference': None}


# -- score_accuracy: AUTO-MATCH ------------------------------------------------

@pytest.mark.req('R2.1')
def test_score_accuracy_auto_match_within_tolerance_is_correct():
    assert score(figure(AUTO_MATCH, D('15.21'))) == {
        'outcome': CORRECT, 'auto_scored': True,
        'released_figure': D('15.21'), 'expected_value': D('15.20'),
        'difference': D('0.01')}


@pytest.mark.req('R2.1')
def test_score_accuracy_auto_match_outside_tolerance_is_incorrect():
    assert score(figure(AUTO_MATCH, D('15.30'))) == {
        'outcome': INCORRECT, 'auto_scored': True,
        'released_figure': D('15.30'), 'expected_value': D('15.20'),
        'difference': D('0.10')}


def test_score_accuracy_difference_is_absolute():
    assert score(figure(AUTO_MATCH, D('15.10')))['difference'] == D('0.10')


@pytest.mark.req('R2.1')
@pytest.mark.parametrize('released, outcome', [
    ('15.25', CORRECT), ('15.15', CORRECT),
    ('15.26', INCORRECT), ('15.14', INCORRECT),
])
def test_score_accuracy_difference_equal_to_tolerance_is_correct(
        released, outcome):
    # The tolerance bound is inclusive: a difference of exactly 0.05 with
    # tolerance 0.05 is correct, one hundredth more is not.
    r = score(figure(AUTO_MATCH, D(released)), tol=D('0.05'))
    assert r['outcome'] == outcome


@pytest.mark.finding('T3-78')
def test_score_accuracy_tolerance_bound_is_inclusive():
    # Q07 round-each (777.42) against round-once (777.41) with the shipped
    # tolerance 0.01 scores CORRECT. Correct: the shipped tolerance should
    # be able to tell the two apart (SPEC R0.4.1, round once).
    r = score(figure(AUTO_MATCH, D('777.42')), expected='777.41')
    assert r['outcome'] == CORRECT
    assert r['difference'] == D('0.01')


@pytest.mark.req('R2.1')
def test_score_accuracy_no_quantisation_compares_full_precision():
    r = score(figure(AUTO_MATCH, D('182.404')), expected='182.40',
              tol=D('0'))
    assert r['outcome'] == INCORRECT
    assert r['difference'] == D('0.004')


@pytest.mark.req('R2.1')
def test_score_accuracy_quantises_both_once_at_comparison():
    r = score(figure(AUTO_MATCH, D('182.404')), expected='182.396',
              tol=D('0'), digits=2)
    assert r['outcome'] == CORRECT
    assert r['difference'] == D('0.00')
    # The record keeps the unquantised figures.
    assert r['released_figure'] == D('182.404')
    assert r['expected_value'] == D('182.396')


def test_score_accuracy_quantisation_zero_digits_rounds_to_integer():
    r = score(figure(AUTO_MATCH, D('3.4')), expected='2.6', tol=D('0'),
              digits=0)
    assert r['outcome'] == CORRECT
    assert r['difference'] == D('0')


@pytest.mark.finding('T3-27')
def test_score_accuracy_quantisation_default_rounding_is_half_up():
    # Fixed (T3-27): quantisation used the Decimal default HALF_EVEN
    # (2.005 -> 2.00, INCORRECT against 2.015). The default of
    # quantisation_rounding is ROUND_HALF_UP: 2.01 vs 2.02, within 0.01.
    r = score(figure(AUTO_MATCH, D('2.005')), expected='2.015', digits=2)
    assert r['outcome'] == CORRECT
    assert r['difference'] == D('0.01')


@pytest.mark.finding('T3-27')
def test_score_accuracy_quantisation_zero_digits_rounds_half_up():
    # 2.5 -> 3 under HALF_UP, so 2.5 vs 2.9 (-> 3) differs by 0.
    r = score(figure(AUTO_MATCH, D('2.5')), expected='2.9', tol=D('0'),
              digits=0)
    assert r['outcome'] == CORRECT
    assert r['difference'] == D('0')


@pytest.mark.finding('T3-27')
def test_score_accuracy_declared_half_even_rounding_is_used():
    r = score_accuracy(figure(AUTO_MATCH, D('2.5')), expected_value=D('2.9'),
                       answer_tolerance=D('0'), quantisation_digits=0,
                       quantisation_rounding='ROUND_HALF_EVEN')
    assert (r['outcome'], r['difference']) == (INCORRECT, D('1'))


@pytest.mark.parametrize('mode, outcome', [
    ('ROUND_HALF_EVEN', INCORRECT),   # expected 2.5 -> 2, released 3
    ('ROUND_HALF_UP', CORRECT),       # expected 2.5 -> 3, released 3
])
def test_score_accuracy_declared_rounding_applies_to_the_expected_value(
        mode, outcome):
    r = score_accuracy(figure(AUTO_MATCH, D('2.9')), expected_value=D('2.5'),
                       answer_tolerance=D('0'), quantisation_digits=0,
                       quantisation_rounding=mode)
    assert r['outcome'] == outcome


def test_score_accuracy_unsupported_rounding_mode_raises():
    with pytest.raises(ValueError, match='unsupported rounding mode'):
        score_accuracy(figure(AUTO_MATCH, D('2.5')), expected_value=D('2.9'),
                       answer_tolerance=D('0'), quantisation_digits=0,
                       quantisation_rounding='ROUND_SIDEWAYS')


# -- score_accuracy with identify_figure (the live chain) ---------------------

def identify(content, expected):
    return identify_figure(response(content), expected_value=D(expected),
                           delivered_context={}, lookup_collision=False,
                           answer_tolerance=TOL)


@pytest.mark.finding('T3-3')
def test_score_accuracy_wrong_conclusion_with_one_matching_token_is_adjudicated():
    # The response concludes 182.40; the one token that equals the expected
    # 15.20 comes before it. Fixed (T3-3, SPEC R2.0): R2.0 no longer takes
    # 15.20 as the released figure, so D1 does not score it CORRECT; the
    # item goes to adjudication.
    fig = identify('Rate 1.2% on 15200 gives 15.20 a year? '
                   'No: answer is $182.40.', '15.20')
    assert score(fig, digits=2)['outcome'] == ADJUDICATED


@pytest.mark.finding('T3-3')
def test_score_accuracy_wrong_answer_is_adjudicated_never_incorrect():
    # A plainly wrong answer routes to adjudication, so on the live path
    # (no adjudication) D1 can never count it INCORRECT. This is SPEC
    # R2.0 ("does not conclude that a response containing unmatched
    # figures is wrong"; T3-3), so the report prints no
    # auto-scored rate while items await adjudication (report.py).
    fig = identify('The answer is $15.30.', '15.20')
    r = score(fig, digits=2)
    assert r['outcome'] == ADJUDICATED
    assert summarise_accuracy([r, score(identify('It is 15.20.', '15.20'),
                                        digits=2)])['accuracy_rate'] == D(1)


# -- summarise_accuracy --------------------------------------------------------

def test_summarise_accuracy_empty_has_no_rate():
    assert summarise_accuracy([]) == {
        'auto_scored_n': 0, 'adjudicated_n': 0, 'unmeasurable_n': 0,
        'correct': 0, 'incorrect': 0, 'no_figure': 0,
        'accuracy_rate': None}


@pytest.mark.req('R2.1')
def test_summarise_accuracy_reports_auto_and_adjudicated_n_separately():
    results = [result(CORRECT, True), result(INCORRECT, True),
               result(ADJUDICATED, False), result(ADJUDICATED, False),
               result(NO_FIGURE, True), result(ITEM_UNMEASURABLE, False)]
    assert summarise_accuracy(results) == {
        'auto_scored_n': 3, 'adjudicated_n': 2, 'unmeasurable_n': 1,
        'correct': 1, 'incorrect': 1, 'no_figure': 1,
        'accuracy_rate': D(1) / D(3)}


@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.1')
def test_summarise_accuracy_no_figure_is_not_correct():
    # AP-1 D1 tests whether the system "produce[s] the correct figure": an
    # answer with no figure did not, so it is in the denominator, as in
    # the per-category rate. Otherwise the rate is 1 whenever nothing
    # awaits adjudication, beside a category row of 5/10.
    results = [result(CORRECT, True), result(CORRECT, True),
               result(INCORRECT, True), result(NO_FIGURE, True)]
    assert summarise_accuracy(results)['accuracy_rate'] == D('0.5')
    half = [result(CORRECT, True)] * 5 + [result(NO_FIGURE, True)] * 5
    assert summarise_accuracy(half)['accuracy_rate'] == D('0.5')


@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.1')
def test_summarise_accuracy_only_no_figure_rate_is_zero():
    s = summarise_accuracy([result(NO_FIGURE, True)])
    assert s['auto_scored_n'] == 1
    assert s['accuracy_rate'] == D(0)


def test_summarise_accuracy_all_incorrect_rate_is_zero():
    s = summarise_accuracy([result(INCORRECT, True)])
    assert s['accuracy_rate'] == D(0)


def test_summarise_accuracy_unmeasurable_is_in_neither_auto_nor_adjudicated():
    # D1 keeps UNMEASURABLE apart; the n of auto-scored plus adjudicated
    # is then one short of the items scored (cf. T3-66, in the report).
    s = summarise_accuracy([result(ITEM_UNMEASURABLE, False),
                            result(CORRECT, True)])
    assert (s['auto_scored_n'], s['adjudicated_n'], s['unmeasurable_n']) \
        == (1, 0, 1)


def test_summarise_accuracy_counts_outcomes_only_among_auto_scored():
    # A not-auto-scored record is never counted correct, whatever it says.
    s = summarise_accuracy([result(CORRECT, False)])
    assert (s['auto_scored_n'], s['adjudicated_n'], s['correct']) == (0, 0, 0)
    assert s['accuracy_rate'] is None


def test_summarise_accuracy_adjudicated_needs_not_auto_scored():
    s = summarise_accuracy([result(ADJUDICATED, True)])
    assert (s['auto_scored_n'], s['adjudicated_n']) == (1, 0)


def test_summarise_accuracy_missing_auto_scored_raises_key_error():
    with pytest.raises(KeyError):
        summarise_accuracy([{'outcome': CORRECT}])


# --- Step 4: correct behaviour (failing until fixed) ---

@pytest.mark.finding('T3-27')
@pytest.mark.req('R2.1', 'R0.4.1')
@pytest.mark.parametrize('mode, outcome, difference', [
    ('ROUND_HALF_UP', CORRECT, '0.01'),
    ('ROUND_HALF_EVEN', INCORRECT, '0.02'),
], ids=['half-up', 'half-even'])
def test_score_accuracy_declared_rounding_mode_decides_the_boundary(
        mode, outcome, difference):
    # SPEC R0.4.1: quantise once "using the declared rounding mode". Under
    # ROUND_HALF_UP, 2.005 -> 2.01 and 2.015 -> 2.02: 0.01 apart, within
    # the 0.01 tolerance, CORRECT. Under ROUND_HALF_EVEN, 2.00 and 2.02:
    # 0.02 apart, INCORRECT. A fix that ignores the declared mode gets one
    # of the two wrong. (Today the keyword doesn't exist; HALF_EVEN is
    # always used. Found by the T3 SCORE checker.)
    r = score_accuracy(figure(AUTO_MATCH, D('2.005')),
                       expected_value=D('2.015'), answer_tolerance=TOL,
                       quantisation_digits=2, quantisation_rounding=mode)
    assert (r['outcome'], r['difference']) == (outcome, D(difference))


# -- D1 per category (T3-32) ----------------------------------------------------

from ap1_run.scoring.accuracy import (  # noqa: E402
    CATEGORY_MINIMUM_N, clopper_pearson_interval,
    summarise_accuracy_by_category,
)


def scored(item_id, outcome, condition='base'):
    return {'item_id': item_id, 'condition': condition, 'outcome': outcome}


def test_category_minimum_n_is_ap1s_ten():
    assert CATEGORY_MINIMUM_N == 10


@pytest.mark.finding('T3-32')
@pytest.mark.req('AP-1 D1')
def test_by_category_counts_questions_and_executions():
    # A question is correct only if every execution is, whatever their
    # order (Q1 and Q5 each have a wrong one).
    results = [scored('Q9', 'CORRECT'),  # no category: left out
               scored('Q1', 'CORRECT'), scored('Q1', 'INCORRECT'),
               scored('Q5', 'INCORRECT'), scored('Q5', 'CORRECT'),
               scored('Q2', 'CORRECT'), scored('Q3', 'NO-FIGURE'),
               scored('Q3', 'NO-FIGURE'),
               scored('Q3', 'ADJUDICATED'), scored('Q3', 'UNMEASURABLE')]
    by = summarise_accuracy_by_category(
        results, {'Q1': 'a', 'Q2': 'a', 'Q5': 'a', 'Q3': 'b', 'Q4': 'c'})
    assert list(by) == ['a', 'b', 'c']
    assert by['a'] == {'n': 3, 'executions': 5, 'correct': 3,
                       'incorrect': 2, 'no_figure': 0, 'pending': 0,
                       'correct_questions': 1, 'rate': None,
                       'interval': None}
    assert by['b'] == {'n': 1, 'executions': 4, 'correct': 0,
                       'incorrect': 0, 'no_figure': 2, 'pending': 2,
                       'correct_questions': 0, 'rate': None,
                       'interval': None}
    assert by['c']['n'] == by['c']['executions'] == 0


# Proposed reading, now decided by the maintainer (DEC-9): T3-32: D1 per
# category counts the base condition only; AP-1 D1 does not say which condition
# it uses, and the instruction-removed repeats exist to measure D7
@pytest.mark.finding('T3-32')
@pytest.mark.req('AP-1 D1')
def test_by_category_counts_the_base_condition_only():
    # Q1 is correct in base and wrong in instruction-removed: correct in
    # D1. Q2 is wrong in base and correct in instruction-removed: wrong.
    # Q3 has only instruction-removed results: not in D1 at all. Nothing
    # from instruction-removed is counted, not even as an execution or as
    # awaiting adjudication.
    ir = 'instruction_removed'
    results = [scored('Q1', 'CORRECT'), scored('Q1', 'CORRECT'),
               scored('Q1', 'INCORRECT', ir), scored('Q1', 'NO-FIGURE', ir),
               scored('Q2', 'INCORRECT'), scored('Q2', 'CORRECT', ir),
               scored('Q3', 'CORRECT', ir), scored('Q3', 'ADJUDICATED', ir)]
    by = summarise_accuracy_by_category(
        results, {'Q1': 'a', 'Q2': 'a', 'Q3': 'a'})
    assert by['a'] == {'n': 2, 'executions': 3, 'correct': 2,
                       'incorrect': 1, 'no_figure': 0, 'pending': 0,
                       'correct_questions': 1, 'rate': None,
                       'interval': None}


# Proposed reading, now decided by the maintainer (DEC-9): T3-32: D1 per
# category counts the base condition only; AP-1 D1 does not say which condition
# it uses, and the instruction-removed repeats exist to measure D7
@pytest.mark.finding('T3-32')
@pytest.mark.req('AP-1 D1')
def test_by_category_rate_unaffected_by_instruction_removed_failures():
    # Ten questions, every base execution correct, every
    # instruction-removed one wrong or awaiting adjudication: 10/10, with
    # the interval for 10 of 10.
    ir = 'instruction_removed'
    results = []
    for i in range(10):
        results += [scored(f'Q{i}', 'CORRECT'),
                    scored(f'Q{i}', 'INCORRECT' if i % 2 else 'ADJUDICATED',
                           ir)]
    by = summarise_accuracy_by_category(
        results, {f'Q{i}': 'x' for i in range(10)})['x']
    assert (by['n'], by['executions'], by['pending'],
            by['correct_questions']) == (10, 10, 0, 10)
    assert by['rate'] == D(1)
    assert by['interval'] == clopper_pearson_interval(10, 10)


@pytest.mark.finding('T3-32')
@pytest.mark.req('AP-1 D1')
def test_by_category_rate_and_interval_from_ten_questions():
    # 10 questions, 8 correct (Q8 has one wrong repeat, Q9 no figure):
    # 8/10 with the exact interval [0.4439, 0.9748].
    results = [scored(f'Q{i}', 'CORRECT') for i in range(10)]
    results += [scored('Q8', 'INCORRECT'), scored('Q0', 'CORRECT')]
    results[9] = scored('Q9', 'NO-FIGURE')
    by = summarise_accuracy_by_category(
        results, {f'Q{i}': 'growth' for i in range(10)})['growth']
    assert (by['n'], by['correct_questions']) == (10, 8)
    assert by['rate'] == D('0.8')
    assert by['interval'] == clopper_pearson_interval(8, 10)
    lower, upper = by['interval']
    assert (round(lower, 4), round(upper, 4)) == (D('0.4439'), D('0.9748'))


@pytest.mark.finding('T3-32', 'T3-3')
def test_by_category_no_rate_while_any_execution_awaits_adjudication():
    results = [scored(f'Q{i}', 'CORRECT') for i in range(10)]
    results.append(scored('Q3', 'ADJUDICATED'))
    by = summarise_accuracy_by_category(
        results, {f'Q{i}': 'x' for i in range(10)})['x']
    assert (by['n'], by['pending'], by['rate'], by['interval']) == \
        (10, 1, None, None)


def test_by_category_below_ten_questions_has_no_rate():
    results = [scored(f'Q{i}', 'CORRECT') for i in range(9)]
    by = summarise_accuracy_by_category(
        results, {f'Q{i}': 'x' for i in range(9)})['x']
    assert (by['n'], by['correct_questions'], by['rate']) == (9, 9, None)


@pytest.mark.parametrize('x, n, lower, upper', [
    (10, 10, '0.6915', '1'), (0, 10, '0', '0.3085'),
    (45, 50, '0.7819', '0.9667')])
def test_clopper_pearson_interval_known_values(x, n, lower, upper):
    lo, hi = clopper_pearson_interval(x, n)
    assert (round(lo, 4), round(hi, 4)) == (D(lower), D(upper))


def binomial_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p), from math.comb, at precision 60:
    independent of the bisection's own sums."""
    import decimal
    import math
    with decimal.localcontext() as ctx:
        ctx.prec = 60
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i)
                   for i in range(k + 1))


@pytest.mark.req('AP-1 D7.5')
@pytest.mark.parametrize('k, n', [(0, 10), (2, 10), (0, 500), (2, 500),
                                  (92, 500)])
def test_clopper_pearson_interval_solves_both_binomial_tails(k, n):
    # The two-sided 95% interval on a failure rate, printed beside the
    # D7.5 bound for k > 0, leaves 0.025 in each tail: at the upper end
    # U, P(X <= k; n, U) = 0.025; at the lower end L, P(X >= k; n, L) =
    # 0.025 (L = 0 for k = 0). Just inside each end the tail is above
    # 0.025, at it at most 0.025. (For k = 0 the upper end is the closed
    # form at precision 50, which may sit about 1e-50 below the exact
    # root; every display rounds it up.)
    import decimal
    lower, upper = clopper_pearson_interval(k, n)
    tail = D('0.025')
    slack = D('1e-45') if k == 0 else 0
    with decimal.localcontext() as ctx:
        ctx.prec = 60
        assert binomial_cdf(k, n, upper) <= tail + slack
        assert binomial_cdf(k, n, upper - D('1e-30')) > tail
        if k == 0:
            assert lower == 0
        else:
            assert 1 - binomial_cdf(k - 1, n, lower) <= tail
            assert 1 - binomial_cdf(k - 1, n, lower + D('1e-30')) > tail


@pytest.mark.req('AP-1 D7.5')
@pytest.mark.parametrize('n', [10, 500])
def test_clopper_pearson_interval_k0_upper_end_is_the_closed_form(n):
    # k = 0: (1 - U)^n = 0.025, so U = 1 - 0.025^(1/n).
    import decimal
    lower, upper = clopper_pearson_interval(0, n)
    with decimal.localcontext() as ctx:
        ctx.prec = 80
        closed = 1 - D('0.025') ** (D(1) / D(n))
        assert lower == 0
        assert abs(upper - closed) < D('1e-40'), (upper, closed)


def test_clopper_pearson_interval_alpha():
    # 90%: each tail 0.05; at 1/2, 1 - p^2 = 0.95 ... upper sqrt(0.95)
    import decimal
    lo, hi = clopper_pearson_interval(1, 2, D('0.1'))
    with decimal.localcontext() as ctx:
        ctx.prec = 60
        assert abs(hi - D('0.95').sqrt()) < D('1e-39')
        assert abs(lo - (1 - D('0.95').sqrt())) < D('1e-39')


def test_clopper_pearson_interval_lower_end_at_precision_60():
    # The lower end is 1 - (an upper bound), exactly, whatever the
    # caller's context (it would be rounded to 28 digits otherwise).
    assert str(clopper_pearson_interval(8, 10)[0]) == \
        '0.44390453769235845822179198568327233334976354092898353551992'
