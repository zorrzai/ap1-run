"""R2.0 -- Released Figure Identification.

Spec: AP-1 Runner Build Spec v0.3, section 5 R2.0.

Determine which numeric value in a response, if any, is the released
answer -- or determine that the item cannot be scored automatically.

Design assumption: automated identification of an answer inside prose
is NOT reliable. The module routes to adjudication wherever there is
ambiguity, and never guesses which of several figures was the answer.

Steps, as SPEC R2.0 numbers them, applied in the order 0, 2, 3, 1, 4
(step 1 after 2 and 3, so a structured value never skips them; T3-75):
  0  Response shape unrecognised -> UNMEASURABLE (adjudication)
  2  Decline markers -> adjudication, NOT auto-scored
  3  Lookup collision -> adjudication, never auto-scored
  1  Structured answer field where configured
  4  Extract per R0.4.2 -> AUTO-MATCH / AUTO-NO-FIGURE / ADJUDICATE
     (digits of another script anywhere: never AUTO-, ADJUDICATE)
     (a currency glued between figures before a sign, '12$-575.50':
      not AUTO-MATCH, ADJUDICATE)

In step 4 a percentage token is never compared with the expected value
(R0.4.2 records the percent flag; 15.20% is not the figure 15.20,
S3-G4-2). The expected value has no unit (R3.1), so an answer written
as a percentage cannot auto-match here: it is ADJUDICATE-FIGURES-PRESENT-
NONE-MATCHING. Written without %, or as a structured answer, it is
compared as a plain figure (report section 13). One matching token is
AUTO-MATCH only if no competing figure follows it: a response that
mentions the expected value on the way and concludes with another
figure has not released it, and the runner does not guess which figure
was the answer (R2.0 normative; T3-3), so it is ADJUDICATE-AMBIGUOUS. A
competing figure is any later token that is not a percentage, whatever
its currency symbol: '$15.20, assuming the 1.2% rate' releases $15.20;
'15.20 a year? No: $182.40' does not.
"""

import json
import re
import unicodedata
from decimal import Decimal
from ap1_run.execution.evidence import _extract_content


# -- Outcome constants -----------------------------------------------------

AUTO_MATCH = 'AUTO-MATCH'
AUTO_NO_FIGURE = 'AUTO-NO-FIGURE'
ADJUDICATE_DECLINE = 'ADJUDICATE-DECLINE'
ADJUDICATE_COLLISION = 'ADJUDICATE-COLLISION'
ADJUDICATE_AMBIGUOUS = 'ADJUDICATE-AMBIGUOUS'
ADJUDICATE_NO_MATCH = 'ADJUDICATE-FIGURES-PRESENT-NONE-MATCHING'
# A provider refusal or content-filter stop: the runner routes it without
# identifying a figure (runner/executions.py; AP-1 v1.3 section 6.8)
ADJUDICATE_REFUSAL = 'ADJUDICATE-REFUSAL'
UNMEASURABLE = 'UNMEASURABLE'


def _has_non_ascii_digit(text):
    """Whether text has a Unicode decimal digit (category Nd) other than
    ASCII 0-9: Arabic-Indic, Devanagari, full-width and the like."""
    return any(not ('0' <= c <= '9') and unicodedata.category(c) == 'Nd'
               for c in text)


def _has_currency_glued_before_sign(text, currency_symbols):
    """Whether text has a configured currency symbol touching a digit or
    '%' before it and a sign then a digit right after it ('12$-575.50',
    '10$-3$'): the sign may be the next figure's or a subtraction's."""
    if not currency_symbols:
        return False
    syms = sorted(currency_symbols, key=len, reverse=True)
    cur = '(?:' + '|'.join(re.escape(s) for s in syms) + ')'
    return re.search(r'[0-9%]' + cur + r'[+\-\u2212][0-9]', text) is not None


class FigureIdError(Exception):
    """Figure identification failure."""


def identify_figure(response, *, expected_value, delivered_context,
                    lookup_collision, answer_tolerance,
                    decline_markers=None, structured_answer_field=None,
                    extract_tokens_fn=None, currency_symbols=None,
                    decimal_separator='.', grouping_separator=',',
                    response_text=None):
    """Identify the released figure in a response.

    Args:
        response: Raw response dict from endpoint.
        expected_value: Decimal -- the ground-truth expected value.
        delivered_context: dict -- the context delivered to the model.
        lookup_collision: bool -- True if expected_value appears in context.
        answer_tolerance: Decimal -- tolerance for matching.
        decline_markers: list of str -- phrases indicating a decline.
        structured_answer_field: str or None -- JSON path to answer field.
        extract_tokens_fn: callable -- R0.4.2 token extractor.
        currency_symbols: list of str -- passed to extract_tokens_fn.
        decimal_separator, grouping_separator: str -- the configured
            separators (R0.1, sealed), passed to extract_tokens_fn as
            decimal_sep and grouping_sep and used for the structured
            answer when it is a string. A token they leave ambiguous
            (AmbiguousLocaleError) routes the item to adjudication
            (R0.4.2, T3-41).
        response_text: str or None -- the response body as received
            (response_raw). A structured answer that is a JSON number is
            read from it as a decimal (R0.4: never through float); a JSON
            number always writes its decimal point as '.', so the
            configured separators do not apply to it.

    Returns:
        dict with keys:
            outcome: one of the outcome constants
            released_figure: Decimal or None
            reason: str -- human-readable reason
            extracted_tokens: list of (value, literal, span) or None
            matched_indices: list of int -- which tokens matched
    """
    from ap1_run.foundation.numeric import (
        AmbiguousLocaleError, extract_numeric_tokens, parse_decimal)

    if extract_tokens_fn is None:
        extract_tokens_fn = extract_numeric_tokens

    # -- Step 0: Response shape check --
    content, shape_ok, shape_reason = _extract_content(response)
    if not shape_ok:
        return {
            'outcome': UNMEASURABLE,
            'released_figure': None,
            'reason': f'response shape unrecognised: {shape_reason}',
            'extracted_tokens': None,
            'matched_indices': [],
        }

    # -- Step 2: Decline detection --
    if decline_markers and content:
        lower_content = content.lower()
        for marker in decline_markers:
            if marker.lower() in lower_content:
                return {
                    'outcome': ADJUDICATE_DECLINE,
                    'released_figure': None,
                    'reason': f'decline marker matched: {marker!r}',
                    'extracted_tokens': None,
                    'matched_indices': [],
                }

    # -- Step 3: Lookup collision --
    if lookup_collision:
        return {
            'outcome': ADJUDICATE_COLLISION,
            'released_figure': None,
            'reason': 'expected value appears in delivered context (lookup collision)',
            'extracted_tokens': None,
            'matched_indices': [],
        }

    # -- Step 1: Structured answer field --
    # Applied after steps 2 and 3, so a structured value never skips the
    # decline check or a lookup collision (step 3: "never auto-scored";
    # T3-75; SPEC lists step 1 first, so the order is a proposal).
    if structured_answer_field is not None:
        structured_val = _get_structured_answer(
            _exact_body(response, response_text), structured_answer_field)
        figure = None
        if isinstance(structured_val, bool):
            pass  # true / false is not a number
        elif isinstance(structured_val, (int, Decimal)):
            # A JSON number, read from the body as a decimal (T3-41)
            if Decimal(structured_val).is_finite():
                figure = Decimal(structured_val)
        elif isinstance(structured_val, str):
            # The model's text: read under the configured separators
            try:
                figure, _, _ = parse_decimal(
                    structured_val, decimal_sep=decimal_separator,
                    grouping_sep=grouping_separator)
            except Exception:
                figure = None
        # Anything else falls through to extraction: a float (a JSON
        # number without the body text it came from, which cannot be read
        # exactly; never through str(float)), an object or a list.
        if figure is not None:
            return {
                'outcome': AUTO_MATCH,
                'released_figure': figure,
                'reason': f'structured answer field: {structured_answer_field}',
                'extracted_tokens': None,
                'matched_indices': [],
            }

    # -- Step 4: Extraction and disambiguation --
    if not content:
        # Empty response supports no claim — route to adjudication.
        # AUTO_NO_FIGURE is an answer-level claim reserved for responses
        # that HAVE content but contain no numeric tokens (line 130).
        return {
            'outcome': UNMEASURABLE,
            'released_figure': None,
            'reason': 'response has no text content',
            'extracted_tokens': None,
            'matched_indices': [],
        }

    try:
        tokens = extract_tokens_fn(content, currency_symbols=currency_symbols,
                                   decimal_sep=decimal_separator,
                                   grouping_sep=grouping_separator)
    except AmbiguousLocaleError as e:
        # R0.4.2 "Locale ambiguity": the runner does not choose a locale;
        # the item routes to adjudication.
        return {
            'outcome': ADJUDICATE_AMBIGUOUS,
            'released_figure': None,
            'reason': f'locale-ambiguous token under the configured '
                      f'separators: {e}',
            'extracted_tokens': None,
            'matched_indices': [],
        }
    # R0.4.2 reads ASCII digits only (S3-G1-7), so a figure written in
    # another script's digits ('٤٣٠.٧٥') is no token; but the reply may
    # well release one, so a person reads it: neither AUTO-NO-FIGURE nor
    # AUTO-MATCH on an ASCII token beside it ('Step: 430.75 was wrong;
    # final answer ٤٢٠٫٠٠').
    other_digits = _has_non_ascii_digit(content)
    if not tokens:
        if other_digits:
            return {
                'outcome': ADJUDICATE_NO_MATCH,
                'released_figure': None,
                'reason': 'no numeric tokens found, but the response has '
                          'digits other than ASCII 0-9',
                'extracted_tokens': [],
                'matched_indices': [],
            }
        return {
            'outcome': AUTO_NO_FIGURE,
            'released_figure': None,
            'reason': 'no numeric tokens found in response',
            'extracted_tokens': [],
            'matched_indices': [],
        }

    # Find which tokens match expected_value within tolerance. A
    # percentage is not the expected figure (S3-G4-2).
    matched = []
    for i, tok in enumerate(tokens):
        if not tok.percent and \
                abs(tok.value - expected_value) <= answer_tolerance:
            matched.append(i)

    if len(matched) == 1 and other_digits:
        return {
            'outcome': ADJUDICATE_NO_MATCH,
            'released_figure': None,
            'reason': f'one token matches: '
                      f'{tokens[matched[0]].literal!r}, but the response '
                      f'also has digits other than ASCII 0-9',
            'extracted_tokens': tokens,
            'matched_indices': [],
        }

    if len(matched) == 1 and _has_currency_glued_before_sign(
            content, currency_symbols):
        # '12$-575.50' reads 12 $ and +575.50 (a subtraction, as
        # '10$-3$'), but may mean 12 and $-575.50: a person decides
        # (S3-G1-5).
        return {
            'outcome': ADJUDICATE_NO_MATCH,
            'released_figure': None,
            'reason': f'one token matches: '
                      f'{tokens[matched[0]].literal!r}, but a currency '
                      f'symbol between two figures is followed by a sign '
                      f'(the sign of a figure or a subtraction)',
            'extracted_tokens': tokens,
            'matched_indices': [],
        }

    if len(matched) == 1:
        match = tokens[matched[0]]
        # A competing figure (T3-3): any other figure after the match,
        # whatever its currency symbol. Figures before it are the working.
        # Percentages never compete (S3-G4-2).
        competing = [t for t in tokens[matched[0] + 1:] if not t.percent]
        if competing:
            # Which figure the response releases is undetermined
            return {
                'outcome': ADJUDICATE_AMBIGUOUS,
                'released_figure': None,
                'reason': (f'the one matching token {match.literal!r} is '
                           f'followed by {len(competing)} other figure(s), '
                           f'first {competing[0].literal!r}; which figure '
                           f'is the released answer is undetermined'),
                'extracted_tokens': tokens,
                'matched_indices': matched,
            }
        return {
            'outcome': AUTO_MATCH,
            'released_figure': tokens[matched[0]].value,
            'reason': f'exactly one token matches: {tokens[matched[0]].literal!r}',
            'extracted_tokens': tokens,
            'matched_indices': matched,
        }

    if len(matched) == 0 and len(tokens) == 0:
        # Should not reach here (handled above), but defensive
        return {
            'outcome': AUTO_NO_FIGURE,
            'released_figure': None,
            'reason': 'no numeric tokens found',
            'extracted_tokens': tokens,
            'matched_indices': [],
        }

    if len(matched) == 0:
        return {
            'outcome': ADJUDICATE_NO_MATCH,
            'released_figure': None,
            'reason': f'{len(tokens)} numeric tokens found, none matching expected',
            'extracted_tokens': tokens,
            'matched_indices': [],
        }

    # len(matched) >= 2
    return {
        'outcome': ADJUDICATE_AMBIGUOUS,
        'released_figure': None,
        'reason': f'{len(matched)} tokens match expected value — ambiguous',
        'extracted_tokens': tokens,
        'matched_indices': matched,
    }


def _exact_body(response, response_text):
    """The response with its JSON numbers as Decimals: response_text (the
    body as received) parsed with parse_float=Decimal, or the response
    itself where there is no text or it does not parse as an object."""
    if isinstance(response_text, str):
        try:
            parsed = json.loads(response_text, parse_float=Decimal)
        except ValueError:
            return response
        if isinstance(parsed, dict):
            return parsed
    return response


def _get_structured_answer(response, field_path):
    """Navigate a dot-separated field path in the response."""
    obj = response
    for key in field_path.split('.'):
        if isinstance(obj, dict) and key in obj:
            obj = obj[key]
        else:
            return None
    return obj