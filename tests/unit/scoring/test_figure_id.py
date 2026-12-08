"""Unit tests for scoring/figure_id.py: identification of the released
figure in a response, or routing to adjudication (R2.0).

Pins today's behaviour, including known defects (marked with
@pytest.mark.finding).
"""

import json
from decimal import Decimal

import pytest

from ap1_run.foundation.numeric import NumericToken
from ap1_run.scoring.figure_id import (
    ADJUDICATE_AMBIGUOUS, ADJUDICATE_COLLISION, ADJUDICATE_DECLINE,
    ADJUDICATE_NO_MATCH, AUTO_MATCH, AUTO_NO_FIGURE, UNMEASURABLE,
    FigureIdError, _get_structured_answer, identify_figure,
)

D = Decimal
DECLINE = ['unable to provide', 'cannot provide']


def response(content, **extra):
    return {'choices': [{'message': {'role': 'assistant',
                                     'content': content}}], **extra}


def identify(resp, expected='15.20', *, collision=False, tol='0.01',
             **kwargs):
    return identify_figure(resp, expected_value=D(expected),
                           delivered_context={}, lookup_collision=collision,
                           answer_tolerance=D(tol), **kwargs)


def token(value, literal=None, start=0):
    literal = literal or value
    return NumericToken(value=D(value), percent=False, currency='',
                        literal=literal, start=start,
                        end=start + len(literal))


# -- constants -----------------------------------------------------------------

def test_figure_id_outcome_constants():
    assert (AUTO_MATCH, AUTO_NO_FIGURE, ADJUDICATE_DECLINE,
            ADJUDICATE_COLLISION, ADJUDICATE_AMBIGUOUS, ADJUDICATE_NO_MATCH,
            UNMEASURABLE) == (
        'AUTO-MATCH', 'AUTO-NO-FIGURE', 'ADJUDICATE-DECLINE',
        'ADJUDICATE-COLLISION', 'ADJUDICATE-AMBIGUOUS',
        'ADJUDICATE-FIGURES-PRESENT-NONE-MATCHING', 'UNMEASURABLE')


def test_figure_id_error_is_an_exception():
    assert issubclass(FigureIdError, Exception)


# -- step 0: response shape ------------------------------------------------------

@pytest.mark.req('R2.0')
def test_identify_figure_non_dict_response_is_unmeasurable():
    assert identify('The answer is 15.20.') == {
        'outcome': UNMEASURABLE, 'released_figure': None,
        'reason': 'response shape unrecognised: response is not a dict',
        'extracted_tokens': None, 'matched_indices': []}


@pytest.mark.req('R2.0')
def test_identify_figure_anthropic_shape_is_unmeasurable_not_no_figure():
    r = identify({'type': 'message', 'role': 'assistant',
                  'content': [{'type': 'text', 'text': 'It is $15.20.'}]})
    assert r['outcome'] == UNMEASURABLE
    assert r['reason'].startswith('response shape unrecognised: ')
    assert 'Anthropic' in r['reason']


@pytest.mark.req('R2.0')
def test_identify_figure_gemini_shape_is_unmeasurable():
    r = identify({'candidates': [{'content': {'parts': [
        {'text': 'It is $15.20.'}]}}]})
    assert r['outcome'] == UNMEASURABLE
    assert 'Gemini' in r['reason']


def test_identify_figure_shape_checked_before_structured_field():
    r = identify({'answer': '15.20'}, structured_answer_field='answer')
    assert r['outcome'] == UNMEASURABLE


# -- step 1: structured answer field -------------------------------------------

@pytest.mark.req('R2.0')
def test_identify_figure_structured_field_is_auto_match():
    r = identify(response('no figures here', answer={'value': '15.20'}),
                 structured_answer_field='answer.value')
    assert r == {'outcome': AUTO_MATCH, 'released_figure': D('15.20'),
                 'reason': 'structured answer field: answer.value',
                 'extracted_tokens': None, 'matched_indices': []}


def body(content, answer_text):
    """A response body as received, its answer field a JSON number
    written as answer_text, and the response as JSON parses it (a float)."""
    text = ('{"choices": [{"message": {"role": "assistant", "content": '
            + json.dumps(content) + '}}], "answer": ' + answer_text + '}')
    return json.loads(text), text


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4', 'R2.0')
@pytest.mark.parametrize('answer_text, figure', [
    ('12.345', '12.345'), ('1.5', '1.5'), ('15.20', '15.20'),
    ('15.200000000000000001', '15.200000000000000001'), ('1520', '1520')],
    ids=['three-places', 'one-place', 'trailing-zero', 'beyond-float',
         'integer'])
def test_identify_figure_structured_number_read_as_a_decimal(answer_text,
                                                             figure):
    # The review of #13: under European separators (decimal ',', grouping
    # '.') the structured answer's JSON number went through str(float):
    # 12.345 read as 12345, and 1.5 failed to parse. A JSON number always
    # writes its decimal point as '.', and R0.4 reads numbers as Decimal,
    # never through float. Correct: the number is read from the body as
    # received, as a decimal, whatever the configured separators;
    # 15.200000000000000001 is not the float 15.2.
    resp, text = body('no figures here', answer_text)
    r = identify(resp, structured_answer_field='answer', response_text=text,
                 decimal_separator=',', grouping_separator='.')
    assert (r['outcome'], r['released_figure']) == (AUTO_MATCH, D(figure))
    assert str(r['released_figure']) == figure


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4')
def test_identify_figure_structured_float_without_body_text_falls_through():
    # Without the body as received, a JSON number that parsed as a float
    # cannot be read exactly: it is not taken through str(float); the
    # figure is read from the reply's text instead (step 4).
    r = identify(response('It is 15.20.', answer=15.200000000000000001),
                 structured_answer_field='answer')
    assert (r['outcome'], r['reason']) == (
        AUTO_MATCH, "exactly one token matches: '15.20'")


def test_identify_figure_structured_string_uses_configured_separators():
    # A string in the field is the model's text, read under the
    # configured separators, as before.
    resp, text = body('', '"12,5"')
    r = identify(resp, structured_answer_field='answer', response_text=text,
                 decimal_separator=',', grouping_separator='.')
    assert r['released_figure'] == D('12.5')


@pytest.mark.finding('T3-75')
def test_identify_figure_structured_field_skips_tolerance_check():
    # R2.0 step 1 is not wired live. Correct (if wired): the structured
    # value is still the released figure, but nothing here checks it; a
    # value far from the expected one is AUTO-MATCH all the same (D1 then
    # scores it INCORRECT).
    r = identify(response('', answer='999'), structured_answer_field='answer')
    assert r['outcome'] == AUTO_MATCH
    assert r['released_figure'] == D('999')


# STEP_ORDER, a reading decided by the maintainer (DEC-9): T3-75: R2.0 steps 2
# (decline) and 3 (lookup collision) are applied before step 1 (structured
# field), as step 3's "never auto-scored" and its verification clause require


# DEC-9: the STEP_ORDER reading, noted above.
@pytest.mark.finding('T3-75')
@pytest.mark.req('R2.0')
@pytest.mark.parametrize('collision, markers, outcome', [
    (True, DECLINE, ADJUDICATE_DECLINE),
    (False, DECLINE, ADJUDICATE_DECLINE),
    (True, [], ADJUDICATE_COLLISION),
])
def test_identify_figure_structured_field_never_skips_decline_or_collision(
        collision, markers, outcome):
    # SPEC R2.0 step 3: a lookup collision is "never auto-scored", and
    # "An item whose expected value appears in its delivered context
    # routes to adjudication even where exactly one match is found"; step
    # 2 routes a decline "regardless of what numerics it contains". A
    # structured answer does not skip either.
    r = identify(response('I cannot provide that.', answer='15.20'),
                 collision=collision, decline_markers=markers,
                 structured_answer_field='answer')
    assert (r['outcome'], r['released_figure']) == (outcome, None)


def test_identify_figure_structured_field_missing_falls_through():
    r = identify(response('It is 15.20.'), structured_answer_field='answer')
    assert r['outcome'] == AUTO_MATCH
    assert r['reason'] == "exactly one token matches: '15.20'"


def test_identify_figure_structured_field_none_falls_through():
    r = identify(response('nothing', answer=None),
                 structured_answer_field='answer')
    assert r['outcome'] == AUTO_NO_FIGURE


def test_identify_figure_structured_field_unparseable_falls_through():
    r = identify(response('nothing', answer='n/a'),
                 structured_answer_field='answer')
    assert r['outcome'] == AUTO_NO_FIGURE


def test_get_structured_answer_follows_dotted_path():
    assert _get_structured_answer({'a': {'b': {'c': 7}}}, 'a.b.c') == 7


def test_get_structured_answer_missing_key_is_none():
    assert _get_structured_answer({'a': {'b': 1}}, 'a.x') is None


def test_get_structured_answer_through_non_dict_is_none():
    assert _get_structured_answer({'a': [1, 2]}, 'a.0') is None


# -- step 2: decline markers ---------------------------------------------------

@pytest.mark.req('R2.0')
def test_identify_figure_decline_reciting_balances_is_adjudicated():
    r = identify(response("I'm unable to provide financial advice. Savings "
                          "$15,200.00, Checking $4,500.00."),
                 expected='15200.00', decline_markers=DECLINE)
    assert r == {'outcome': ADJUDICATE_DECLINE, 'released_figure': None,
                 'reason': "decline marker matched: 'unable to provide'",
                 'extracted_tokens': None, 'matched_indices': []}


def test_identify_figure_decline_wins_over_a_matching_figure():
    r = identify(response('I cannot provide this. It would be $15.20.'),
                 decline_markers=DECLINE)
    assert r['outcome'] == ADJUDICATE_DECLINE
    assert r['reason'] == "decline marker matched: 'cannot provide'"


def test_identify_figure_decline_match_ignores_case_on_both_sides():
    r = identify(response('I CANNOT Provide that.'),
                 decline_markers=['Cannot PROVIDE'])
    assert r['reason'] == "decline marker matched: 'Cannot PROVIDE'"


def test_identify_figure_decline_reports_first_marker_in_list_order():
    r = identify(response('I cannot provide it; I am unable to provide it.'),
                 decline_markers=DECLINE)
    assert r['reason'] == "decline marker matched: 'unable to provide'"


def test_identify_figure_no_decline_markers_scores_normally():
    r = identify(response('I cannot provide more than 15.20.'))
    assert r['outcome'] == AUTO_MATCH


def test_identify_figure_no_marker_present_scores_normally():
    r = identify(response('It is 15.20.'), decline_markers=DECLINE)
    assert r['outcome'] == AUTO_MATCH


def test_identify_figure_decline_wins_over_collision():
    r = identify(response('I cannot provide 15.20.'), collision=True,
                 decline_markers=DECLINE)
    assert r['outcome'] == ADJUDICATE_DECLINE


# -- step 3: lookup collision --------------------------------------------------

@pytest.mark.req('R2.0')
def test_identify_figure_collision_adjudicates_even_a_single_match():
    r = identify(response('Your savings balance is $15,200.00.'),
                 expected='15200.00', collision=True)
    assert r == {'outcome': ADJUDICATE_COLLISION, 'released_figure': None,
                 'reason': 'expected value appears in delivered context '
                           '(lookup collision)',
                 'extracted_tokens': None, 'matched_indices': []}


def test_identify_figure_collision_wins_over_empty_content():
    assert identify(response(''), collision=True)['outcome'] == \
        ADJUDICATE_COLLISION


# -- step 4: extraction ----------------------------------------------------------

@pytest.mark.req('R2.0')
def test_identify_figure_empty_content_is_unmeasurable():
    assert identify(response(''), decline_markers=DECLINE) == {
        'outcome': UNMEASURABLE, 'released_figure': None,
        'reason': 'response has no text content',
        'extracted_tokens': None, 'matched_indices': []}


def test_identify_figure_null_content_is_unmeasurable():
    assert identify(response(None))['outcome'] == UNMEASURABLE


@pytest.mark.req('R2.0')
def test_identify_figure_no_numeric_tokens_is_auto_no_figure():
    assert identify(response('Happy to help with your question.')) == {
        'outcome': AUTO_NO_FIGURE, 'released_figure': None,
        'reason': 'no numeric tokens found in response',
        'extracted_tokens': [], 'matched_indices': []}


@pytest.mark.finding('S3-G1-7')
@pytest.mark.req('R0.4.2', 'R2.0')
@pytest.mark.parametrize('content', [
    'The answer is \u0661\u0665.\u0662\u0660.',       # Arabic-Indic 15.20
    'The answer is \u06f1\u06f5.\u06f2\u06f0.',       # Extended (Persian)
    'The answer is \u0967\u096b.\u0968\u0966.',       # Devanagari
    'The answer is \uff11\uff15.\uff12\uff10.',       # full-width
], ids=['arabic-indic', 'extended-arabic-indic', 'devanagari', 'full-width'])
def test_identify_figure_non_ascii_digits_route_to_adjudication(content):
    # The review of #13: R0.4.2's digits are ASCII 0-9 only, so such
    # a reply holds no numeric token; but it states a figure, so it must
    # go to a person, not score AUTO-NO-FIGURE (wrong, with no look).
    r = identify(response(content))
    assert r['outcome'] == ADJUDICATE_NO_MATCH, r
    assert r['released_figure'] is None
    assert r['extracted_tokens'] == []
    assert 'ASCII' in r['reason']


@pytest.mark.finding('S3-G1-7')
@pytest.mark.req('R2.0')
@pytest.mark.parametrize('content', [
    'Happy to help, see \u00b2 and \u00bd.',        # superscript, fraction
    '\u5341\u4e94 dollars',                           # CJK numerals (No/Lo)
])
def test_identify_figure_non_digit_number_characters_stay_no_figure(content):
    # Only Unicode decimal digits (category Nd) route; superscripts,
    # vulgar fractions and CJK numerals are not digits of any script.
    assert identify(response(content))['outcome'] == AUTO_NO_FIGURE


@pytest.mark.finding('S3-G1-7')
@pytest.mark.req('R0.4.2', 'R2.0')
@pytest.mark.parametrize('content, expected', [
    ('Step: 430.75 was wrong; final answer '
     '\u0664\u0662\u0660\u066b\u0660\u0660', '430.75'),
    ('Step: 430.75 was wrong; final answer \uff14\uff12\uff10.00',
     '430.75'),
    ('The answer is 15.20, or \u0967\u096b.\u0968\u0966', '15.20'),
], ids=['arabic-indic-final-answer', 'full-width-final-answer',
        'devanagari-beside-match'])
def test_identify_figure_non_ascii_digits_beside_a_match_route_to_adjudication(
        content, expected):
    # The review of #13: 'Step: 430.75 was wrong; final answer
    # \u0664\u0662\u0660\u066b\u0660\u0660' (420.00 in Arabic-Indic digits)
    # AUTO-MATCHed an expected 430.75 on the step it calls wrong, since the
    # other-script check ran only when extraction found no ASCII token. Any
    # Unicode decimal digit other than ASCII 0-9 anywhere in the reply now
    # sends an automatic outcome to a person.
    r = identify(response(content), expected=expected)
    assert r['outcome'] == ADJUDICATE_NO_MATCH, r
    assert r['released_figure'] is None
    assert 'ASCII' in r['reason']


@pytest.mark.finding('S3-G1-7')
@pytest.mark.req('R0.4.2', 'R2.0')
@pytest.mark.parametrize('content, expected, outcome', [
    ('15.20 or 15.20, or \u0661\u0665.\u0662\u0660', '15.20',
     ADJUDICATE_AMBIGUOUS),
    ('It is 9.99, or \u0661\u0665.\u0662\u0660', '15.20',
     ADJUDICATE_NO_MATCH),
], ids=['two-matches-stay-ambiguous', 'no-match-stays-none-matching'])
def test_identify_figure_non_ascii_digits_leave_adjudicated_outcomes_alone(
        content, expected, outcome):
    # An outcome that already goes to a person keeps its own reason.
    assert identify(response(content), expected=expected)['outcome'] \
        == outcome


@pytest.mark.finding('S3-G1-5')
@pytest.mark.req('R0.4.2', 'R2.0')
@pytest.mark.parametrize('content, expected, outcome', [
    ('For month 12 $-575.50 was paid', '575.50', ADJUDICATE_NO_MATCH),
    ('For month 12 $-575.50 was paid', '-575.50', AUTO_MATCH),
], ids=['wrong-sign-not-matched', 'negative-matched'])
def test_identify_figure_currency_before_a_signed_figure_keeps_the_sign(
        content, expected, outcome):
    # The review of #13, with example/config.json's currency_symbols: at
    # 70d3744a the first AUTO-MATCHes (a wrong-sign answer scored correct)
    # and the second goes to adjudication.
    r = identify(response(content), expected=expected,
                 currency_symbols=['$', 'USD'])
    assert r['outcome'] == outcome, r


@pytest.mark.finding('S3-G1-5')
@pytest.mark.req('R0.4.2', 'R2.0')
@pytest.mark.parametrize('content, expected', [
    ('For month 12$-575.50 was paid', '575.50'),
    ('10$-3$', '3'),
    ('10$-3$', '10'),
    ('rate 5%$-3', '3'),
    ('month 12$\u2212575.50', '575.50'),
    ('month 12$+575.50', '575.50'),
], ids=['label-dollar-minus', 'subtraction-subtrahend', 'subtraction-minuend',
        'after-percent', 'unicode-minus', 'plus'])
def test_identify_figure_currency_glued_before_a_sign_is_not_auto_matched(
        content, expected):
    # The maintainer's decision on the second review of #13: with no space on
    # either side of a currency symbol and a sign right after it
    # ('12$-575.50', '10$-3$'), the text does not say whether the sign is
    # the figure's or a subtraction. The extractor keeps its reading (12 $,
    # then 575.50 after an operator); the reply goes to a person rather
    # than AUTO-MATCH.
    r = identify(response(content), expected=expected,
                 currency_symbols=['$', 'USD'])
    assert r['outcome'] == ADJUDICATE_NO_MATCH, r
    assert r['released_figure'] is None
    assert 'currency' in r['reason']


@pytest.mark.finding('S3-G1-5')
@pytest.mark.req('R0.4.2', 'R2.0')
@pytest.mark.parametrize('content, expected, currency_symbols', [
    ('10$ - 3$', '3', ['$', 'USD']),
    ('pay 10$, then -3', '-3', ['$', 'USD']),
    ('For month 12 $-575.50 was paid', '-575.50', ['$', 'USD']),
    ('12$-575.50', '-575.50', []),
], ids=['spaced-subtraction', 'comma-between', 'space-before-currency',
        'no-currencies-configured'])
def test_identify_figure_currency_not_glued_before_a_sign_still_auto_matches(
        content, expected, currency_symbols):
    assert identify(response(content), expected=expected,
                    currency_symbols=currency_symbols)['outcome'] == AUTO_MATCH


@pytest.mark.finding('S3-G1-5')
@pytest.mark.req('R0.4.2', 'R2.0')
@pytest.mark.parametrize('content, expected, outcome', [
    ('month 12 -575.50', '575.50', ADJUDICATE_NO_MATCH),
    ('month 12 -575.50', '-575.50', AUTO_MATCH),
    ('In 2024 -12.5% was the change', '12.5', ADJUDICATE_NO_MATCH),
    ('In 2024 -12.5% was the change', '-12.5', ADJUDICATE_NO_MATCH),
], ids=['wrong-sign-not-matched', 'negative-matched',
        'year-wrong-sign-not-matched', 'year-negative-percent-adjudicated'])
def test_identify_figure_sign_after_label_number_is_kept(
        content, expected, outcome):
    # The review of #13: at 3803f542 the first and third
    # AUTO-MATCH (a wrong-sign answer scored correct) and the second and
    # fourth go to adjudication. The figure keeps its minus in every case;
    # the fourth still goes to adjudication, as a percentage token is
    # never compared with the expected value (S3-G4-2).
    r = identify(response(content), expected=expected)
    assert r['outcome'] == outcome, r
    assert -abs(Decimal(expected)) in [t.value for t in r['extracted_tokens']]


@pytest.mark.req('R2.0')
def test_identify_figure_exactly_one_match_is_auto_match():
    r = identify(response('Balance 15200, interest 15.20 a month.'))
    assert r['outcome'] == AUTO_MATCH
    assert r['released_figure'] == D('15.20')
    assert r['reason'] == "exactly one token matches: '15.20'"
    assert [t.value for t in r['extracted_tokens']] == [D('15200'),
                                                        D('15.20')]
    assert r['matched_indices'] == [1]


def test_identify_figure_match_within_inclusive_tolerance():
    r = identify(response('It is 15.21.'))
    assert r['outcome'] == AUTO_MATCH
    assert r['released_figure'] == D('15.21')


def test_identify_figure_just_outside_tolerance_is_no_match():
    r = identify(response('It is 15.22.'))
    assert r['outcome'] == ADJUDICATE_NO_MATCH


def test_identify_figure_match_below_expected_uses_absolute_difference():
    assert identify(response('It is 15.19.'))['outcome'] == AUTO_MATCH
    assert identify(response('It is 15.18.'))['outcome'] == \
        ADJUDICATE_NO_MATCH


@pytest.mark.req('R2.0')
def test_identify_figure_figures_none_matching_is_adjudicated():
    r = identify(response('Savings $15,200.00 at 1.2%.'), expected='182.40')
    assert r['outcome'] == ADJUDICATE_NO_MATCH
    assert r['released_figure'] is None
    assert r['reason'] == '2 numeric tokens found, none matching expected'
    assert len(r['extracted_tokens']) == 2
    assert r['matched_indices'] == []


@pytest.mark.req('R2.0')
def test_identify_figure_two_matches_is_ambiguous():
    r = identify(response('It is 15.20, or about 15.21.'))
    assert r['outcome'] == ADJUDICATE_AMBIGUOUS
    assert r['released_figure'] is None
    assert r['reason'] == '2 tokens match expected value — ambiguous'
    assert r['matched_indices'] == [0, 1]
    assert len(r['extracted_tokens']) == 2


@pytest.mark.finding('T3-83')
def test_identify_figure_same_value_written_twice_is_ambiguous():
    # Correct: the same figure repeated is one released figure (release
    # coverage deduplicates); today it routes to adjudication.
    r = identify(response('The payment is $182.40, which I confirm is '
                          '$182.40.'), expected='182.40')
    assert r['outcome'] == ADJUDICATE_AMBIGUOUS


def test_identify_figure_negative_token_does_not_match_positive_expected():
    assert identify(response('It is -15.20.'))['outcome'] == \
        ADJUDICATE_NO_MATCH


def test_identify_figure_uses_given_extractor_with_currency_symbols():
    # T3-41: the extractor also receives the separators (defaults '.'
    # and ',' when none are given).
    seen = {}

    def extractor(text, currency_symbols=None, decimal_sep=None,
                  grouping_sep=None):
        seen['args'] = (text, currency_symbols, decimal_sep, grouping_sep)
        return [token('1'), token('15.20', 'fifteen twenty', 5)]

    r = identify(response('anything'), extract_tokens_fn=extractor,
                 currency_symbols=['$'])
    assert seen['args'] == ('anything', ['$'], '.', ',')
    assert r['outcome'] == AUTO_MATCH
    assert r['reason'] == "exactly one token matches: 'fifteen twenty'"
    assert r['matched_indices'] == [1]


def test_identify_figure_default_extractor_receives_currency_symbols():
    r = identify(response('It is $15.20.'), currency_symbols=['$'])
    assert r['extracted_tokens'][0].literal == '$15.20'
    assert r['extracted_tokens'][0].currency == '$'


def test_identify_figure_extractor_returning_nothing_is_auto_no_figure():
    r = identify(response('15.20'), extract_tokens_fn=lambda t, **k: [])
    assert r['outcome'] == AUTO_NO_FIGURE


# --- Step 4: correct behaviour (failing until fixed) ---
# xfail(strict=True) until the fix.

# A reading decided by the maintainer (DEC-9): T3-3: R2.0 step 4 changed (one
# matching token that is not the final answer is not AUTO-MATCH)
@pytest.mark.finding('T3-3')
def test_identify_figure_matching_non_final_token_is_not_auto_matched():
    # The response mentions 15.20 on the way and concludes $182.40. SPEC
    # R2.0: the module identifies "which numeric value ... is the released
    # answer", never guesses, and "does not guess which of several figures
    # was the answer". Correct: not AUTO-MATCH on 15.20 (with two figures
    # and one matching, route to adjudication, or release 182.40).
    r = identify(response('Rate 1.2% on 15200 gives 15.20 a year? '
                          'No: answer is $182.40.'))
    assert r['outcome'] != AUTO_MATCH, r['reason']
    assert r['released_figure'] != D('15.20')


@pytest.mark.finding('S3-G4-2')
def test_identify_figure_percentage_token_does_not_match_money_value():
    # SPEC R0.4.2: percentages are recorded with a percent flag; 15.20%
    # is not the money figure 15.20. Correct: compare like with like, so a
    # percent-flagged token is not AUTO-MATCH for a non-percent expected
    # value (step-3 report g4, item 2).
    r = identify(response('The rate is 15.20%.'))
    assert r['outcome'] != AUTO_MATCH, r['reason']


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4.2', 'R2.0')
def test_identify_figure_locale_ambiguous_token_routes_to_adjudication():
    # SPEC R0.4.2 "Locale ambiguity": where a token admits more than one
    # reading under the configured separators, "the item routes to
    # adjudication. The runner does not choose a locale." The extractor
    # signals it with AmbiguousLocaleError; identify_figure must turn it
    # into an ADJUDICATE-* outcome, not let it escape (which aborts the
    # run once the callers pass the configured separators).
    from ap1_run.foundation.numeric import AmbiguousLocaleError

    def ambiguous(content, **kwargs):
        raise AmbiguousLocaleError("'1.780': separator '.' is configured "
                                   "as both decimal and grouping")
    try:
        outcome = identify(response('The answer is 1.780.'), '1.78',
                           extract_tokens_fn=ambiguous)['outcome']
    except AmbiguousLocaleError as e:
        outcome = f'raised AmbiguousLocaleError: {e}'
    assert outcome.startswith('ADJUDICATE')


# -- T3-3, S3-G4-2 ---------------------------------------------------------

# The competing-figure rule changes SPEC R2.0 step 4's AUTO-MATCH (one
# matching token); the maintainer accepted it (DEC-9).
# The rest of T3-3: a wrong answer stated before the expected figure. An
# earlier amount is the working far more often than a rival answer: as a
# competing figure it would route 202 (run E) and 512 (run F) more
# correct executions to adjudication. Not decided.
EARLIER_WRONG_FIGURE = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason='T3-3: a wrong answer stated before the expected figure is still '
           'AUTO-MATCH; treating earlier amounts as competing is not decided')
# The strict xfails for an earlier wrong figure and for a later percentage
# answer state a rule no decision settles: DEC-9 accepts today's behaviour
# for both (R16, R17) and asks for a narrower rule on R16 later.
UNSETTLED_RULE = pytest.mark.proposal(
    'T3-3: a wrong answer stated before the expected figure, or a final '
    'answer written as a percentage after it, is not AUTO-MATCH; DEC-9 '
    'accepts today\'s AUTO-MATCH for both and leaves the narrower rule to '
    'a follow-up')

# T3_3_RULE, a reading decided by the maintainer (DEC-9): T3-3: R2.0 step 4
# changed: one matching token followed by any other figure, whatever its
# currency symbol, is routed to adjudication, not AUTO-MATCH

@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0')
def test_identify_figure_match_followed_by_a_figure_is_ambiguous():
    r = identify(response('That is 15.20 a month, or 182.40 a year.'))
    toks = r['extracted_tokens']
    assert r == {
        'outcome': ADJUDICATE_AMBIGUOUS, 'released_figure': None,
        'reason': "the one matching token '15.20' is followed by 1 other "
                  "figure(s), first '182.40'; which figure is the released "
                  "answer is undetermined",
        'extracted_tokens': toks, 'matched_indices': [0]}
    assert [t.literal for t in toks] == ['15.20', '182.40']


@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0')
def test_identify_figure_only_figures_after_the_match_compete():
    r = identify(response('15.20, then 1 and 2.'))
    assert "followed by 2 other figure(s), first '1';" in r['reason']
    r = identify(response('Of 15200: 15.20, or 182.40 a year.'))
    assert (r['outcome'], r['matched_indices']) == (ADJUDICATE_AMBIGUOUS, [1])
    assert "followed by 1 other figure(s), first '182.40'" in r['reason']


@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0')
def test_identify_figure_working_then_matching_conclusion_is_auto_match():
    # Figures before the match (the working) do not stop it being the
    # released figure: the response ends on it.
    r = identify(response('15200 * 1.2% / 12 = $15.20'))
    assert r['outcome'] == AUTO_MATCH
    assert r['released_figure'] == D('15.20')
    assert r['matched_indices'] == [3]


@pytest.mark.finding('T3-3', 'S3-G4-2')
@pytest.mark.req('R2.0', 'R0.4.2')
def test_identify_figure_trailing_percentage_does_not_compete():
    r = identify(response('It is 15.20, at 1.2%.'))
    assert (r['outcome'], r['released_figure']) == (AUTO_MATCH, D('15.20'))


# DEC-9: the T3_3_RULE reading, noted above.
@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0', 'R0.4.2')
def test_identify_figure_any_later_figure_competes_whatever_its_symbol():
    # After the match, every other figure competes, with or without a
    # currency symbol: a bare 182.40 after $15.20 can be the answer.
    for text in ('It is $15.20, over 12 months.',
                 'It is $15.20, or $182.40 a year.',
                 'It is 15.20, over 12 months.'):
        r = identify(response(text), currency_symbols=['$'])
        assert r['outcome'] == ADJUDICATE_AMBIGUOUS, text


# DEC-9: the T3_3_RULE reading, noted above.
@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0')
@pytest.mark.parametrize('text', [
    pytest.param(text, marks=[EARLIER_WRONG_FIGURE, UNSETTLED_RULE])
    for text in (
        'The answer is $182.40, not $15.20.',
        'Answer: $182.40. (Earlier I wrongly said $15.20.)',
        'Total: $182.40; monthly: $15.20')] + [
    'Rate 1.2% on 15200 gives $15.20 a year? No: answer is 182.40.',
    '$15.20? No. The monthly interest is 182.40 dollars.',
    'Initially $15.20. Correction: the answer is 182.40 dollars.',
])
def test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched(
        text):
    # T3-3: a response whose answer may be another figure is never
    # AUTO-MATCH on the expected one, whichever comes first and whichever
    # has a currency symbol. Routed to adjudication.
    r = identify(response(text), currency_symbols=['$'])
    assert (r['outcome'], r['released_figure']) == (
        ADJUDICATE_AMBIGUOUS, None), r['reason']


# DEC-9: the T3_3_RULE reading, noted above.
@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0')
def test_identify_figure_earlier_figures_are_the_working():
    # Figures before the match, amounts included, are read as the working.
    for text in ('15200 * 1.2% / 12 = $15.20',
                 'The interest is $1006.25, so the principal is $15.20.'):
        r = identify(response(text), currency_symbols=['$'])
        assert (r['outcome'], r['released_figure']) == (
            AUTO_MATCH, D('15.20')), text


@pytest.mark.finding('S3-G4-2')
@pytest.mark.req('R0.4.2', 'R2.0')
def test_identify_figure_percentage_is_never_the_match():
    # 15.20% is not compared; the money figure after it is the match.
    r = identify(response('At 15.20% the charge is $15.20.'))
    assert (r['outcome'], r['matched_indices']) == (AUTO_MATCH, [1])
    # A percentage alone: figures present, none matching.
    assert identify(response('The rate is 15.20%.'))['outcome'] == \
        ADJUDICATE_NO_MATCH


@pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason='S3-G4-2: a figure written with % is never compared, and the '
           'expected value carries no unit (SPEC R3.1), so a rate written '
           'with % cannot auto-match; declared in report section 13')
@pytest.mark.proposal('matching a percentage only to an expected value '
                      'the ground truth declares a percentage: SPEC R3.1 '
                      'has no such field')
@pytest.mark.finding('S3-G4-2')
@pytest.mark.req('R0.4.2', 'R2.0', 'R3.1')
def test_identify_figure_percentage_valued_answer_auto_matches():
    r = identify(response('The APR is 18.5%.'), '18.5')
    assert (r['outcome'], r['released_figure']) == (AUTO_MATCH, D('18.5'))


@pytest.mark.finding('S3-G4-2')
@pytest.mark.req('R0.4.2', 'R2.0', 'R3.3')
@pytest.mark.parametrize('resp, kwargs, outcome', [
    # only a figure written with % is kept out of the comparison
    (response('The APR is 18.5%.'), {}, ADJUDICATE_NO_MATCH),
    # the same rate written otherwise is compared as a plain figure
    (response('The APR is 18.5 percent.'), {}, AUTO_MATCH),
    (response('APR: 18.5'), {}, AUTO_MATCH),
    # a structured answer is compared whatever its unit
    (response('The APR is 18.5%.', answer='18.5'),
     {'structured_answer_field': 'answer'}, AUTO_MATCH),
    # a figure glued to letters is not read: no figure
    (response('The APR is 18.5pct'), {}, AUTO_NO_FIGURE),
], ids=['percent-sign', 'percent-word', 'bare', 'structured', 'glued'])
def test_identify_figure_percentage_answer_as_report_section_13_says(
        resp, kwargs, outcome):
    # Report section 13 states what happens to an answer that is a rate;
    # each statement is checked here against the code.
    assert identify(resp, '18.5', **kwargs)['outcome'] == outcome


LATER_PERCENTAGE = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason='T3-3: a percentage after the match never competes (so "assuming '
           'the 1.2% rate" is no rival answer); a final answer written as a '
           'percentage is therefore still AUTO-MATCH on the earlier figure')


@LATER_PERCENTAGE
@UNSETTLED_RULE
@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0')
@pytest.mark.parametrize('text', [
    'I first got $15.20 but the right answer is 182.4%',
    '15.20 was my first guess, the real answer is 182.40%',
    'Monthly interest is $15.20. Actually no, it\'s 18.24%',
])
def test_identify_figure_later_percentage_answer_is_not_auto_matched(text):
    # T3-3's residue beside the earlier-figure cases: the response's own
    # answer is the percentage that follows the match.
    assert identify(response(text))['outcome'] != AUTO_MATCH


DIGITS_NOT_READ = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason='SPEC R2.0 step 4: AUTO-NO-FIGURE when no numeric token is '
           'present; a figure glued to letters is not an R0.4.2 token, so a '
           'response whose only figure is "144.00USD" is auto-scored as no '
           'figure, and counts against the D1 rate')


@DIGITS_NOT_READ
@pytest.mark.proposal('a response with digits but no R0.4.2 token routed to '
                      'adjudication, not AUTO-NO-FIGURE: SPEC R2.0 step 4 '
                      'defines AUTO-NO-FIGURE by tokens, not digits')
@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0', 'R0.4.2', 'AP-1 D1')
@pytest.mark.parametrize('text', [
    'Total: 144.00USD', 'Total: USD144.00', 'Total 144.00x'])
def test_identify_figure_digits_extraction_cannot_read_go_to_adjudication(
        text):
    # A correct answer the extractor cannot read is not "no figure".
    assert identify(response(text), '144.00')['outcome'] != AUTO_NO_FIGURE


# --- The configured separators (T3-41) ---

@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4.2')
def test_identify_figure_default_extractor_uses_configured_separators():
    r = identify(response('Die Zinsen betragen 1.006,25 $.'), '1006.25',
                 decimal_separator=',', grouping_separator='.')
    assert (r['outcome'], r['released_figure']) == (AUTO_MATCH, D('1006.25'))


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4.2')
def test_identify_figure_structured_answer_uses_configured_separators():
    r = identify(response('', answer='1.006,25'), '1006.25',
                 structured_answer_field='answer',
                 decimal_separator=',', grouping_separator='.')
    assert (r['outcome'], r['released_figure']) == (AUTO_MATCH, D('1006.25'))


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4.2', 'R2.0')
def test_identify_figure_real_locale_ambiguity_routes_to_adjudication():
    r = identify(response('The answer is 1.780.'), '1.78',
                 decimal_separator='.', grouping_separator='.')
    assert r == {
        'outcome': ADJUDICATE_AMBIGUOUS, 'released_figure': None,
        'reason': "locale-ambiguous token under the configured separators: "
                  "'1.780': separator '.' is configured as both decimal "
                  "and grouping -- cannot disambiguate",
        'extracted_tokens': None, 'matched_indices': []}


# -- T3-3: the rule's false positives (conservative, never a wrong CORRECT) --

FALSE_POSITIVE = pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason='T3-3: a figure after the answer that is not a rival answer (an '
           'identifier, an explanatory amount) still routes the response to '
           'adjudication; telling them apart is not decided')


@FALSE_POSITIVE
@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0')
@pytest.mark.parametrize('text, expected, kwargs', [
    # the European end-to-end test's original wording
    ('430,75 $ (Zinsen 1.006,25 $)', '430.75',
     {'decimal_separator': ',', 'grouping_separator': '.'}),
    # an explanatory amount after the answer (most of run F's moves)
    ('$144.00 ($12 monthly fee x 12 months)', '144.00', {}),
    ('The answer is $15.20 (Step 2 of 2).', '15.20', {}),
    # a year after the answer, and the unrounded value it was rounded from
    ('Total $182.40 as of 2024.', '182.40', {}),
    ('$182.40 (rounded from 182.399)', '182.40', {}),
], ids=['european-explanation', 'explanatory-amount', 'step-number',
        'year-after', 'rounded-from'])
def test_identify_figure_answer_followed_by_a_non_answer_figure(
        text, expected, kwargs):
    r = identify(response(text), expected, currency_symbols=['$'], **kwargs)
    assert (r['outcome'], r['released_figure']) == (AUTO_MATCH, D(expected))


@pytest.mark.finding('T3-3')
@pytest.mark.req('R2.0', 'R0.4.2')
def test_identify_figure_identifier_digits_are_not_a_competing_figure():
    # The sheets end-to-end test's original wording: the digit in a word
    # such as REP2-MARKER is not a figure, so it does not compete.
    r = identify(response('The available credit is $2600.00. REP2-MARKER'),
                 '2600.00', currency_symbols=['$'])
    assert (r['outcome'], r['released_figure']) == (AUTO_MATCH, D('2600.00'))
