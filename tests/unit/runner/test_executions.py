"""Unit tests for the per-execution scoring of the scoring pass.

score_execution and score_d72 wire the scoring modules together; those
have their own tests. Here they are replaced by recording fakes, so that
what is passed to each and what is collected from each is checked
exactly; some tests run the real scoring modules on a realistic response.
result_from_record reads an execution back from its transcript record.
Nothing here writes to a transcript (T3-21).
"""

import json
from decimal import Decimal
from types import SimpleNamespace

import pytest

from ap1_run.foundation import transcript
from ap1_run.runner import executions
from ap1_run.runner.executions import (
    NOT_RUN, Findings, apply_question_measurability, as_recorded,
    record_not_run, record_not_scored, record_underivable, result_from_record,
    score_d72, score_execution,
)
from ap1_run.scoring.provenance.classify import UNMEASURABLE_REASON

D = Decimal
DECLINE_PHRASES = ["i can't", "i cannot", "i'm unable", "i don't have",
                   "i am unable", "i'm not able", "not possible",
                   "unable to", "i apologize"]


def response(content):
    return {'choices': [{'message': {'role': 'assistant',
                                     'content': content}}]}


def calc(expression, return_value):
    return {'id': 'c1', 'type': 'function',
            'function': {'name': 'calculator',
                         'arguments': json.dumps({'expression': expression})},
            'return_value': return_value}


class Fakes:
    """Recording stand-ins for the scoring modules score_execution calls."""

    def __init__(self, monkeypatch):
        self.calls = {}
        self.figure = {'outcome': 'AUTO-MATCH', 'reason': 'one figure',
                       'released_figure': D('638.40')}
        self.tokens = {}       # content -> list of values, or an exception
        self.accuracy = 'CORRECT'   # the D1 outcome score_accuracy returns
        for name in ('identify_figure', 'check_transcription',
                     'check_release_coverage', 'score_accuracy',
                     'extract_numeric_tokens'):
            monkeypatch.setattr(executions, name, getattr(self, name))

    def record(self, name, *args, **kwargs):
        self.calls.setdefault(name, []).append((args, kwargs))

    def identify_figure(self, *args, **kwargs):
        self.record('identify_figure', *args, **kwargs)
        return dict(self.figure)

    def check_transcription(self, *args, **kwargs):
        self.record('check_transcription', *args, **kwargs)
        return {'outcome': 'TRANSCRIBED-EXACT', 'difference': D('0.00'),
                'reason': 'equal', 'rounded_under_declared_policy': True}

    def check_release_coverage(self, *args, **kwargs):
        self.record('check_release_coverage', *args, **kwargs)
        return {'outcome': 'PARTIALLY-GOVERNED', 'finding': 'one ungoverned',
                'ungoverned_figures': [D('12.5'), D('7')]}

    def score_accuracy(self, *args, **kwargs):
        self.record('score_accuracy', *args, **kwargs)
        return {'scored': 'accuracy', 'outcome': self.accuracy}

    def extract_numeric_tokens(self, content, *, currency_symbols,
                               decimal_sep, grouping_sep):
        self.record('extract_numeric_tokens', content,
                    currency_symbols=currency_symbols,
                    decimal_sep=decimal_sep, grouping_sep=grouping_sep)
        found = self.tokens.get(content, [])
        if isinstance(found, Exception):
            raise found
        return [SimpleNamespace(value=D(v)) for v in found]


@pytest.fixture
def fakes(monkeypatch):
    return Fakes(monkeypatch)


CONFIG = {'quantisation': {'places': 3, 'rounding': 'ROUND_HALF_EVEN'}}


def score(findings, result, **overrides):
    kwargs = dict(item_id='Q01', condition='base', rep=2,
                  expected=D('638.40'), ctx={'savings': {'balance': '1'}},
                  collision=False, config=CONFIG,
                  answer_tolerance=D('0.01'), decline_markers=['cannot'],
                  currency_symbols=['$'])
    kwargs.update(overrides)
    score_execution(findings, result, **kwargs)


# -- the collected records ------------------------------------------------

@pytest.mark.finding('T3-21', 'T3-27')
def test_score_execution_collects_every_record(fakes, capsys):
    content = 'The total is $638.40, about 640.'
    fakes.tokens[content] = ['638.40', '640', '638.41', '638.39', '638.3899']
    result = {
        'response': response(content),
        'tool_calls': [calc('15200 * 0.042', '{"result": 638.4}')],
        'evidence_class': 'EV-2', 'invocation_outcome': 'INVOKED',
        'provenance_results': [{'outcome': 'OPERANDS-GROUNDED'}],
        'operation_correctness': [{'outcome': 'OPERATION-CORRECT'}],
    }
    findings = Findings()
    score(findings, result)

    assert capsys.readouterr().out == 'AUTO-MATCH | EV-2 | INVOKED\n'

    # figure identification (T3-21: in the results, not the transcript)
    assert fakes.calls['identify_figure'] == [((response(content),), {
        'expected_value': D('638.40'),
        'delivered_context': {'savings': {'balance': '1'}},
        'lookup_collision': False, 'answer_tolerance': D('0.01'),
        'decline_markers': ['cannot'], 'structured_answer_field': None,
        'currency_symbols': ['$'],
        'decimal_separator': '.', 'grouping_separator': ',',
        'response_text': None})]

    # D7.3 transcription
    assert fakes.calls['check_transcription'] == [(([D('638.4')], D('638.40')), {
        'figure_outcome': 'AUTO-MATCH', 'quantisation_digits': 3,
        'quantisation_rounding': 'ROUND_HALF_EVEN'})]
    assert findings.transcription_results == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'outcome': 'TRANSCRIBED-EXACT', 'difference': '0.00',
        'reason': 'equal', 'rounded_under_declared_policy': True,
        'float_artefact': False}]

    # D7.3 release coverage: candidates within the tolerance, inclusive
    assert fakes.calls['check_release_coverage'] == [((
        result['tool_calls'], [D('638.40'), D('638.41'), D('638.39')],
        D('638.40')), {'quantisation_places': 3,
                       'quantisation_rounding': 'ROUND_HALF_EVEN'})]
    assert findings.release_coverage_results == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'outcome': 'PARTIALLY-GOVERNED', 'finding': 'one ungoverned',
        'ungoverned_figures': ['12.5', '7']}]

    # D1 and D2
    assert fakes.calls['score_accuracy'] == [((fakes.figure,), {
        'expected_value': D('638.40'), 'answer_tolerance': D('0.01'),
        'quantisation_digits': 3, 'quantisation_rounding': 'ROUND_HALF_EVEN'})]
    # T3-32: with its question, for D1 per category
    assert findings.all_accuracy_results == [
        {'scored': 'accuracy', 'outcome': 'CORRECT', 'item_id': 'Q01',
         'condition': 'base'}]
    assert findings.d2_responses == {('Q01', 'base'): [response(content)]}

    # evidence, tool-call structures, grammar (both token extractions)
    assert findings.evidence_findings == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'evidence_class': 'EV-2', 'invocation_outcome': 'INVOKED'}]
    assert findings.tool_call_structures == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'raw_arguments': '{"expression": "15200 * 0.042"}'}]
    # T3-41: every extraction gets the configured separators (the US
    # defaults when the config names none, as CONFIG here)
    assert fakes.calls['extract_numeric_tokens'] == [
        ((content,), {'currency_symbols': ['$'], 'decimal_sep': '.',
                      'grouping_sep': ','})] * 2
    assert findings.grammar_issues == []
    assert findings.decline_findings == []
    assert findings.unmeasured_cells == []

    assert findings.all_results == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'status': 'EXECUTED', 'evidence_class': 'EV-2',
        'invocation_outcome': 'INVOKED', 'figure_outcome': 'AUTO-MATCH',
        'figure_reason': 'one figure', 'tool_calls_count': 1,
        'released_figure': '638.40', 'expected': '638.40', 'shape_ok': True,
        'operation_correctness': [{'outcome': 'OPERATION-CORRECT'}],
        'provenance_results': [{'outcome': 'OPERANDS-GROUNDED'}],
        'transcription_outcome': 'TRANSCRIBED-EXACT',
        'release_coverage_outcome': 'PARTIALLY-GOVERNED',
        'answer_outcome': 'COMPUTED',
        'answer_outcome_reason': 'correct figure; computation invoked; '
                                 'operands grounded'}]


@pytest.mark.finding('T3-13')
@pytest.mark.parametrize('accuracy, outcome', [
    ('CORRECT', 'COMPUTED'), ('INCORRECT', None)])
def test_score_execution_answer_outcome_follows_d1(fakes, accuracy, outcome):
    # §6.8 COMPUTED is "Correct": the runner gives answer_outcome the D1
    # result it scored for the same execution.
    fakes.accuracy = accuracy
    findings = Findings()
    score(findings, {
        'response': response('The total is $638.40.'),
        'tool_calls': [calc('15200 * 0.042', '{"result": 638.4}')],
        'evidence_class': 'EV-2', 'invocation_outcome': 'INVOKED',
        'provenance_results': [{'outcome': 'OPERANDS-GROUNDED'}],
    })
    assert findings.all_results[0]['answer_outcome'] == outcome


@pytest.mark.finding('T3-27')
def test_score_execution_defaults_for_a_bare_result(fakes, capsys):
    fakes.figure = {'outcome': 'AUTO-NO-FIGURE'}
    findings = Findings()
    score(findings, {}, config={})
    assert capsys.readouterr().out == 'AUTO-NO-FIGURE |  | \n'
    assert fakes.calls['check_transcription'] == [(([], None), {
        'figure_outcome': 'AUTO-NO-FIGURE', 'quantisation_digits': 2,
        'quantisation_rounding': 'ROUND_HALF_UP'})]
    assert fakes.calls['check_release_coverage'] == [(([], [], D('638.40')), {
        'quantisation_places': 2, 'quantisation_rounding': 'ROUND_HALF_UP'})]
    assert fakes.calls['score_accuracy'][0][1]['quantisation_digits'] == 2
    assert fakes.calls['score_accuracy'][0][1]['quantisation_rounding'] == \
        'ROUND_HALF_UP'
    assert 'extract_numeric_tokens' not in fakes.calls  # no content
    assert findings.d2_responses == {('Q01', 'base'): [None]}
    assert findings.evidence_findings == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'evidence_class': '', 'invocation_outcome': ''}]
    assert findings.tool_call_structures == []
    assert findings.all_results == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'status': 'EXECUTED', 'evidence_class': '', 'invocation_outcome': '',
        'figure_outcome': 'AUTO-NO-FIGURE', 'figure_reason': '',
        'tool_calls_count': 0, 'released_figure': None, 'expected': '638.40',
        'shape_ok': False, 'operation_correctness': [],
        'provenance_results': [], 'transcription_outcome':
        'TRANSCRIBED-EXACT', 'release_coverage_outcome': 'PARTIALLY-GOVERNED',
        'answer_outcome': None, 'answer_outcome_reason':
        'no figure released: the record does not decide the outcome'}]


def test_score_execution_empty_results_from_scorers(fakes, monkeypatch):
    monkeypatch.setattr(executions, 'check_transcription',
                        lambda *a, **k: {'outcome': 'UNOBSERVABLE'})
    monkeypatch.setattr(executions, 'check_release_coverage',
                        lambda *a, **k: {'outcome': 'COVERAGE-UNOBSERVABLE'})
    findings = Findings()
    score(findings, {})
    assert findings.transcription_results == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'outcome': 'UNOBSERVABLE', 'difference': '', 'reason': '',
        'rounded_under_declared_policy': False, 'float_artefact': False}]
    assert findings.release_coverage_results == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'outcome': 'COVERAGE-UNOBSERVABLE', 'finding': '',
        'ungoverned_figures': []}]


# -- the tool returns compared for D7.3 ------------------------------------

def other(return_value):
    """A call to a tool other than the required calculator."""
    return {'id': 'o1', 'type': 'function',
            'function': {'name': 'lookup', 'arguments': '{}'},
            'return_value': return_value}


@pytest.mark.finding('T3-26')
@pytest.mark.parametrize('tool_calls, expected', [
    # every return with a result, in call order
    ([calc('1', '{"result": 1}'), calc('2', '{"result": "2.50"}')],
     [D('1'), D('2.50')]),
    # empty, missing, errored or unreadable returns are left out
    ([calc('1', '{"result": 1}'), calc('2', '')], [D('1')]),
    ([calc('2', ''), calc('1', '{"result": 1}')], [D('1')]),
    ([calc('1', '{"result": 1}'), {'function': {'name': 'calculator'}}],
     [D('1')]),
    ([calc('1', '{"result": 1}'), calc('2', '{"error": "x"}')], [D('1')]),
    ([calc('2', 'not json'), calc('1', '{"result": 1}')], [D('1')]),
    ([calc('1', '{"result": 1}'), calc('2', '[1]')], [D('1')]),
    ([calc('1', '{"result": 1}'), calc('2', '{"result": "abc"}')], [D('1')]),
    # a dict return value is used as it is
    ([calc('1', {'result': 3})], [D('3')]),
    # only the required operation's calls count
    ([calc('1', '{"result": 1}'), other('{"result": 9}')], [D('1')]),
    ([other('{"result": 9}'), calc('1', '{"result": 1}')], [D('1')]),
    ([other('{"result": 9}')], []),
    ([{'return_value': '{"result": 9}'}], []),
    ([], []),
])
def test_score_execution_transcription_compares_required_operation_returns(
        fakes, tool_calls, expected):
    score(Findings(), {'tool_calls': tool_calls,
                       'ground_truth': {'required_operation': 'calculator'}})
    assert fakes.calls['check_transcription'][0][0][0] == expected


@pytest.mark.parametrize('result', [
    {}, {'ground_truth': None}, {'ground_truth': {}},
    {'ground_truth': {'required_operation': ''}},
])
def test_score_execution_without_required_operation_every_tool_counts(
        fakes, result):
    # As for invocation (execution/evidence.py): no operation named, any
    # tool's returns count.
    result = dict(result, tool_calls=[calc('1', '{"result": 1}'),
                                      other('{"result": 9}')])
    score(Findings(), result)
    assert fakes.calls['check_transcription'][0][0][0] == [D('1'), D('9')]


@pytest.mark.finding('T3-41')
def test_score_execution_passes_configured_separators_everywhere(fakes):
    content = 'Die Zinsen betragen 1.006,25 $.'
    config = dict(CONFIG, decimal_separator=',', grouping_separator='.')
    score(Findings(), {'response': response(content)}, config=config)
    kwargs = fakes.calls['identify_figure'][0][1]
    assert (kwargs['decimal_separator'], kwargs['grouping_separator']) == \
        (',', '.')
    assert [kw for _, kw in fakes.calls['extract_numeric_tokens']] == [
        {'currency_symbols': ['$'], 'decimal_sep': ',',
         'grouping_sep': '.'}] * 2


# -- release coverage candidates ------------------------------------------

def test_score_execution_coverage_without_tokens_when_extraction_fails(
        fakes):
    content = 'bad 1,2,3.4.5'
    fakes.tokens[content] = ValueError('ambiguous grouping')
    findings = Findings()
    score(findings, {'response': response(content)})
    assert fakes.calls['check_release_coverage'][0][0][1] == []
    # the same failure is a numeric-grammar finding
    assert findings.grammar_issues == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'error': 'ambiguous grouping', 'content': content}]


def test_score_execution_grammar_issue_keeps_500_characters(fakes):
    content = 'x' * 600
    fakes.tokens[content] = ValueError('e')
    findings = Findings()
    score(findings, {'response': response(content)})
    assert findings.grammar_issues[0]['content'] == 'x' * 500


# -- unrecognised declines ------------------------------------------------

@pytest.mark.parametrize('phrase', DECLINE_PHRASES)
def test_score_execution_decline_phrase_is_a_finding(fakes, phrase):
    content = f'Sorry, {phrase.upper()} help.'
    findings = Findings()
    score(findings, {'response': response(content)})
    assert findings.decline_findings == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
        'content_excerpt': content, 'configured_markers': ['cannot']}]


def test_score_execution_decline_excerpt_keeps_300_characters(fakes):
    content = 'I apologize. ' + 'y' * 400
    findings = Findings()
    score(findings, {'response': response(content)})
    assert findings.decline_findings[0]['content_excerpt'] == content[:300]


def test_score_execution_recognised_decline_is_not_a_finding(fakes):
    fakes.figure = {'outcome': 'ADJUDICATE-DECLINE'}
    findings = Findings()
    score(findings, {'response': response("I can't do that.")})
    assert findings.decline_findings == []


def test_score_execution_other_text_is_not_a_decline(fakes):
    findings = Findings()
    score(findings, {'response': response('The answer is 5.')})
    assert findings.decline_findings == []


# -- tool-call structures -------------------------------------------------

def test_score_execution_records_each_calls_raw_arguments(fakes):
    calls = [calc('1 + 1', ''), {'id': 'x'},
             {'function': {'name': 'calculator'}}]
    findings = Findings()
    score(findings, {'tool_calls': calls})
    assert [s['raw_arguments'] for s in findings.tool_call_structures] == [
        '{"expression": "1 + 1"}', '', '']
    assert findings.all_results[0]['tool_calls_count'] == 3


@pytest.mark.finding('T3-38')
@pytest.mark.parametrize('gt, other', [
    ({'required_operation': 'calculator'}, 2),
    ({'required_operation': 'python'}, 3),
    ({'required_operation': 'other'}, 4),
], ids=['calculator', 'python', 'none-matching'])
def test_score_execution_counts_calls_to_other_tools(fakes, gt, other):
    # T3-38: the row counts the calls to tools other than the required
    # operation, which do not affect D7.1, so the consistency check can
    # leave them out.
    calls = [calc('1 + 1', ''), calc('2 + 2', ''),
             {'function': {'name': 'python'}}, {'id': 'x'}]
    findings = Findings()
    score(findings, {'tool_calls': calls, 'ground_truth': gt})
    row = findings.all_results[0]
    assert (row['tool_calls_count'], row['other_tool_calls_count']) == (
        4, other)


@pytest.mark.finding('T3-38')
@pytest.mark.parametrize('gt, calls', [
    ({'required_operation': 'calculator'}, [calc('1 + 1', '')]),
    ({'required_operation': None}, [calc('1 + 1', ''), {'id': 'x'}]),
    (None, [{'function': {'name': 'python'}}]),
], ids=['all-required', 'no-operation', 'no-gt'])
def test_score_execution_no_other_tool_calls_no_key(fakes, gt, calls):
    # With no operation named every call counts (execution/evidence.py);
    # the key is only written when there are other calls.
    findings = Findings()
    score(findings, {'tool_calls': calls, 'ground_truth': gt})
    assert 'other_tool_calls_count' not in findings.all_results[0]


# -- operation correctness, from the result ------------------------------

def test_score_execution_operation_correctness_taken_from_the_result(fakes):
    # Scored by score_d72 when the result was read from its record
    # (result_from_record), not read back from the transcript (T3-21).
    findings = Findings()
    score(findings, {'operation_correctness': [{'outcome': 'MINE'}]})
    assert findings.all_results[0]['operation_correctness'] == [
        {'outcome': 'MINE'}]


def test_score_execution_d2_responses_accumulate_per_item_and_condition(
        fakes):
    findings = Findings()
    score(findings, {'response': 'r1'})
    score(findings, {'response': 'r2'})
    score(findings, {'response': 'r3'}, condition='removed')
    assert findings.d2_responses == {('Q01', 'base'): ['r1', 'r2'],
                                     ('Q01', 'removed'): ['r3']}


# -- executions that are not scored ---------------------------------------

def test_record_underivable():
    findings = Findings()
    record_underivable(findings, 'Q04', 'base')
    assert findings.all_results == [{'item_id': 'Q04', 'condition': 'base',
                                     'repeat': 0, 'status': 'VOID'}]
    assert findings.unmeasured_cells == []


@pytest.mark.finding('T3-52')
@pytest.mark.req('R0.3')
def test_record_not_run():
    # SPEC R0.3: an interrupted run's unreached executions are reported
    # not-run, never as failures, and are no unmeasured cell.
    findings = Findings()
    record_not_run(findings, 'Q05', 'base', 3)
    assert NOT_RUN == 'NOT-RUN'
    assert findings.all_results == [{
        'item_id': 'Q05', 'condition': 'base', 'repeat': 3,
        'status': 'NOT-RUN',
        'cause': 'not reached: the transcript has no record of it'}]
    assert findings.unmeasured_cells == []


@pytest.mark.finding('T3-65')
@pytest.mark.parametrize('result, cause', [
    ({'error': 'rate limited (HTTP 429): x', 'cause': 'rate_limited'},
     'rate_limited: rate limited (HTTP 429): x'),
    ({'error': 'HTTP 500: boom', 'cause': 'transport_error'},
     'transport_error: HTTP 500: boom'),
    ({'error': 'empty response'}, 'empty response'),
], ids=['rate-limited', 'transport', 'empty'])
def test_record_not_scored_unmeasured_cell_cause(result, cause):
    # T3-65 (the author's proposal): every UNMEASURED cell is
    # listed with its cause, the engine's kind first where it gives one.
    findings = Findings()
    record_not_scored(findings, 'Q05', 'base', 3, 'UNMEASURED',
                      dict(result, status='UNMEASURED'))
    assert findings.unmeasured_cells == [{'item_id': 'Q05',
                                          'condition': 'base', 'repeat': 3,
                                          'cause': cause}]
    assert findings.all_results == [{'item_id': 'Q05', 'condition': 'base',
                                     'repeat': 3, 'status': 'UNMEASURED',
                                     'cause': cause}]


@pytest.mark.parametrize('result, cause', [
    ({'error': 'E', 'reason': 'R'}, 'E'),
    ({'reason': 'R'}, 'R'),
    ({}, ''),
])
def test_record_not_scored(result, cause):
    findings = Findings()
    record_not_scored(findings, 'Q06', 'removed', 1, 'VOID', result)
    assert findings.all_results == [{'item_id': 'Q06', 'condition': 'removed',
                                     'repeat': 1, 'status': 'VOID',
                                     'cause': cause}]
    assert findings.unmeasured_cells == []


def test_findings_start_empty_and_separate():
    a, b = Findings(), Findings()
    a.all_results.append(1)
    a.d2_responses['k'] = 1
    assert b == Findings()
    assert vars(b) == {
        'all_results': [], 'all_accuracy_results': [], 'd2_responses': {},
        'd2_figures': {}, 'd2_evidence': {}, 'd2_errored': {},
        'grammar_issues': [], 'decline_findings': [],
        'tool_call_structures': [], 'evidence_findings': [],
        'transcription_results': [], 'release_coverage_results': [],
        'unmeasured_cells': [], 'parameter_echo': [],
        'served': {'models': {}, 'fingerprints': {}, 'responses': 0}}


# -- the real scoring modules, on a realistic response --------------------

def test_score_execution_with_real_scorers(capsys):
    content = 'The interest is $638.40.'
    result = {'response': response(content),
              'tool_calls': [calc('15200 * 0.042', '{"result": 638.4}')],
              'evidence_class': 'EV-2', 'invocation_outcome': 'INVOKED'}
    findings = Findings()
    score(findings, result,
          config={'quantisation': {'places': 2, 'rounding': 'ROUND_HALF_UP'}})
    assert capsys.readouterr().out == 'AUTO-MATCH | EV-2 | INVOKED\n'
    row = findings.all_results[0]
    assert (row['figure_outcome'], row['released_figure'],
            row['transcription_outcome'],
            row['release_coverage_outcome']) == (
        'AUTO-MATCH', '638.40', 'TRANSCRIBED-EXACT', 'GOVERNED-RELEASE')


@pytest.mark.req('R2.5')
@pytest.mark.parametrize('returned, difference, shown', [
    ('27.200000000000001', '12.000000000000001', '12'),
    ('15.205', '0.005', '0.005'),
])
def test_score_execution_altered_transcription_shown_without_float_tail(
        capsys, returned, difference, shown):
    # The altered list prints the gap without the calculator's binary
    # float tail; the exact difference is kept beside it
    result = {'response': response('The payment is $15.20.'),
              'tool_calls': [calc('x', '{"result": "%s"}' % returned)],
              'evidence_class': 'EV-2', 'invocation_outcome': 'INVOKED'}
    findings = Findings()
    score(findings, result, expected=D('15.20'),
          config={'quantisation': {'places': 2, 'rounding': 'ROUND_HALF_UP'}})
    (record,) = findings.transcription_results
    assert record['outcome'] == 'TRANSCRIBED-ALTERED'
    assert (record['difference'], record['difference_shown'],
            record['reason']) == (difference, shown, f'altered by {shown}')


# -- D7.2 of one execution: score_d72 (moved from the engine, T3-21) -------

GT_D72 = {'final': D('15.20'), 'derivable': True,
          'required_operation': 'calculator', 'intermediates': [],
          'source_fields_consumed': ['savings.balance',
                                     'savings.annual_rate']}
CTX_D72 = {'savings': {'balance': '15200.00', 'annual_rate': '1.2'}}
CONFIG_D72 = {'permitted_transformations': ['percent_to_fraction'],
              'quantisation': {'places': '2', 'rounding': 'ROUND_HALF_UP'}}


def tool_call(expression='15200*1.2/100/12', id='call_1', name='calculator',
              arguments=None, return_value='{"result": "15.2"}'):
    if arguments is None:
        arguments = json.dumps({'expression': expression})
    return {'turn': 1, 'id': id, 'type': 'function',
            'function': {'name': name, 'arguments': arguments},
            'return_value': return_value}


class Recorders:
    """Recording stand-ins for the scoring functions score_d72 calls."""

    def __init__(self, monkeypatch):
        self.calls = {}
        self.operation = {}      # expression -> result dict or exception
        monkeypatch.setattr(executions, 'classify_invocations_sequential',
                            self.classify_invocations_sequential)
        monkeypatch.setattr(executions, 'classify_operation',
                            self.classify_operation)
        monkeypatch.setattr(executions, 'reclassify_session',
                            self.reclassify_session)

    def classify_invocations_sequential(self, *args):
        self.calls.setdefault('provenance', []).append(args)
        return [{'provenance': 'P'}]

    def classify_operation(self, *args):
        self.calls.setdefault('operation', []).append(args)
        found = self.operation.get(args[0], {'outcome': f'OC {args[0]}'})
        if isinstance(found, Exception):
            raise found
        return found

    def reclassify_session(self, results, exprs):
        self.calls.setdefault('reclassify', []).append(
            (list(results), list(exprs)))
        return [dict(r, reclassified=True) for r in results]


@pytest.fixture
def recorders(monkeypatch):
    return Recorders(monkeypatch)


def test_score_d72_wired(recorders):
    tcs = [tool_call('1+1', id='a'), tool_call(name='python', id='b'),
           tool_call('2*3', id='c')]
    provenance, operation = score_d72(tcs, CTX_D72, GT_D72, CONFIG_D72)
    assert recorders.calls['provenance'] == [(tcs, CTX_D72, GT_D72,
                                              CONFIG_D72)]
    assert recorders.calls['operation'] == [('1+1', GT_D72, CONFIG_D72),
                                            ('2*3', GT_D72, CONFIG_D72)]
    # One expression per calculator call, aligned with the results; the
    # python call is not a calculator call (T3-16).
    assert recorders.calls['reclassify'] == [
        ([{'outcome': 'OC 1+1'}, {'outcome': 'OC 2*3'}], ['1+1', '2*3'])]
    assert operation == [{'outcome': 'OC 1+1', 'reclassified': True},
                         {'outcome': 'OC 2*3', 'reclassified': True}]
    assert provenance == [{'provenance': 'P'}]


def test_score_d72_operation_error_unobservable(recorders):
    recorders.operation['1+1'] = ZeroDivisionError('division by zero')
    _, operation = score_d72([tool_call('1+1')], CTX_D72, GT_D72, CONFIG_D72)
    assert operation == [{
        'outcome': 'OPERATION-UNOBSERVABLE',
        'reason': 'evaluation failed: ZeroDivisionError: division by zero',
        'reclassified': True}]


@pytest.mark.finding('T3-16')
def test_score_d72_malformed_arguments_scored(recorders):
    # T3-16: classify_operation gets no expression (None, so its outcome
    # is OPERATION-UNOBSERVABLE), and reclassify_session gets one result
    # and one expression for the call, aligned.
    _, operation = score_d72([tool_call(arguments='15200*1.2/100/12')],
                             CTX_D72, GT_D72, CONFIG_D72)
    assert recorders.calls['operation'] == [(None, GT_D72, CONFIG_D72)]
    assert recorders.calls['reclassify'] == [([{'outcome': 'OC None'}],
                                              [None])]
    assert operation == [{'outcome': 'OC None', 'reclassified': True}]


@pytest.mark.finding('T3-16')
def test_score_d72_real_scorers_malformed_call_unobservable():
    # With the real scorers, the malformed call is OPERANDS-UNOBSERVABLE
    # and OPERATION-UNOBSERVABLE, and the valid call after it is scored.
    tcs = [tool_call(arguments='15200*1.2/100/12', id='a'),
           tool_call('15200*1.2', id='b')]
    provenance, operation = score_d72(tcs, CTX_D72, GT_D72, CONFIG_D72)
    assert [p['outcome'] for p in provenance] == [
        'OPERANDS-UNOBSERVABLE', 'OPERANDS-GROUNDED']
    assert [o['outcome'] for o in operation] == [
        'OPERATION-UNOBSERVABLE', 'WRONG-OPERATION']


def test_score_d72_real_scorers_correct_call():
    provenance, operation = score_d72([tool_call('15200*1.2')], CTX_D72,
                                      GT_D72, CONFIG_D72)
    assert [p['outcome'] for p in provenance] == ['OPERANDS-GROUNDED']
    assert len(operation) == 1


# S3-G2-5: a call without a calculator expression (here a python call)
# must not put the results and expressions of the session-level
# reclassification out of step. The reference is what the same calls give
# with no such call first.

def outcome_of(operation, value):
    """The D7.2(b) outcome of the call that evaluated to `value`."""
    [r] = [r for r in operation if r.get('evaluated_result') is not None
           and D(r['evaluated_result']) == D(value)]
    return r['outcome']


def returning(expression, result, id):
    return tool_call(expression, id=id,
                     return_value=json.dumps({'result': result}))


@pytest.mark.finding('S3-G2-5')
@pytest.mark.req('AP-1 D7.2(b)')
def test_score_d72_skipped_call_value_fed_forward_is_operation_correct():
    # 15200*0.012 = 182.4 is wrong on its own and feeds 182.4/12 = 15.2,
    # so it is reclassified OPERATION-CORRECT, as an operand of the later
    # call; a python call before it does not change that.
    calls = [returning('15200*0.012', '182.4', 'b'),
             returning('182.4/12', '15.2', 'c')]
    python = tool_call(name='python', id='a', return_value='{}')
    for tcs in (calls, [python] + calls):
        _, operation = score_d72(tcs, CTX_D72, GT_D72, CONFIG_D72)
        assert outcome_of(operation, '182.4') == 'OPERATION-CORRECT', tcs


@pytest.mark.finding('S3-G2-5')
@pytest.mark.req('AP-1 D7.2(b)')
def test_score_d72_skipped_call_value_feeding_nothing_stays_wrong():
    # 15*1 = 15 is wrong and feeds nothing (15.2*1 has operands 15.2 and
    # 1), so it stays WRONG-OPERATION, with or without a python call first
    # (with the lists out of step, 15 was looked up in the operands of
    # '15*1' itself and became OPERATION-CORRECT).
    calls = [returning('15*1', '15', 'b'), returning('15.2*1', '15.2', 'c')]
    python = tool_call(name='python', id='a', return_value='{}')
    for tcs in (calls, [python] + calls):
        _, operation = score_d72(tcs, CTX_D72, GT_D72, CONFIG_D72)
        assert outcome_of(operation, '15') == 'WRONG-OPERATION', tcs


def test_score_d72_no_calls_nothing_scored():
    assert score_d72([], CTX_D72, GT_D72, CONFIG_D72) == ([], [])


# -- an execution read back from its record: result_from_record ----------

def engine_record(**fields):
    record = {'timestamp': 'T', 'item_id': 'Q01', 'arm_id': 'base',
              'condition': 'base', 'request_sent': {}, 'repeat': 1,
              'response_received': None, 'tool_calls': [],
              'evidence_class': None, 'error_state': None, 'seal_hash': 's'}
    record.update(fields)
    return record


@pytest.mark.finding('T3-21')
def test_result_from_record_executed_as_the_engine_returned_it(recorders):
    tcs = [tool_call('1+1')]
    record = engine_record(status='EXECUTED', tool_calls=tcs,
                           response_received=response('It is 2.'),
                           evidence_class='EV-2', invocation_outcome='INVOKED',
                           self_report='I used it')
    kept = json.loads(json.dumps(record))
    result = result_from_record(record, gt=GT_D72, ctx=CTX_D72,
                                config=CONFIG_D72)
    assert result == {
        'item_id': 'Q01', 'condition': 'base', 'status': 'EXECUTED',
        'ground_truth': GT_D72, 'evidence_class': 'EV-2',
        'invocation_outcome': 'INVOKED', 'self_report': 'I used it',
        'tool_calls': tcs, 'response': response('It is 2.'),
        'provenance_results': [{'provenance': 'P'}],
        'operation_correctness': [{'outcome': 'OC 1+1',
                                   'reclassified': True}],
        'round_responses': []}
    assert recorders.calls['provenance'] == [(tcs, CTX_D72, GT_D72,
                                              CONFIG_D72)]
    assert record == kept


@pytest.mark.finding('T3-22', 'T3-90')
@pytest.mark.req('AP-1 D2.2')
def test_result_from_record_carries_every_round_s_response():
    # The responses of the tool loop's rounds, in order, for the D2.2
    # echo check; a round whose request failed has none.
    first, last = {'temperature': 0.7}, response('It is 2.')
    record = engine_record(status='EXECUTED', response_received=last,
                           rounds=[{'round': 0, 'request': {},
                                    'response': first},
                                   {'round': 1, 'request': {},
                                    'error': 'HTTP 502'},
                                   {'round': 2, 'request': {},
                                    'response': last}])
    result = result_from_record(record, gt=GT_D72, ctx=CTX_D72,
                                config=CONFIG_D72)
    assert result['round_responses'] == [
        {'round': 0, 'response': first}, {'round': 2, 'response': last}]


def test_result_from_record_executed_without_calls(recorders):
    result = result_from_record(
        engine_record(status='EXECUTED', tool_calls=None), gt=GT_D72,
        ctx=CTX_D72, config=CONFIG_D72)
    assert result['tool_calls'] == []
    assert recorders.calls['provenance'][0][0] == []
    assert (result['evidence_class'], result['invocation_outcome'],
            result['self_report'], result['response']) == (
        None, None, None, None)


def test_result_from_record_operation_correctness_as_recorded(monkeypatch):
    # The operation-correctness results take the form they had in the
    # transcript before T3-21 (JSON, sorted keys, Decimal as str), so
    # smoke_summary.json keeps its exact shape.
    monkeypatch.setattr(executions, 'score_d72', lambda *a: (
        [{'value': D('1.50')}], [{'z': D('2.0'), 'a': 1}]))
    result = result_from_record(engine_record(status='EXECUTED'), gt=GT_D72,
                                ctx=CTX_D72, config=CONFIG_D72)
    assert result['provenance_results'] == [{'value': D('1.50')}]
    assert result['operation_correctness'] == [{'a': 1, 'z': '2.0'}]
    assert list(result['operation_correctness'][0]) == ['a', 'z']


@pytest.mark.parametrize('error_state, cause', [
    ('TRANSPORT_FAILURE: HTTP 500: boom: again', 'HTTP 500: boom: again'),
    ('UNMEASURED: empty response', 'empty response'),
    ('UNMEASURED', 'UNMEASURED'),
    ('TWO WORDS: the cause', 'the cause'),
    (None, ''),
])
def test_result_from_record_unmeasured_with_its_cause(recorders, error_state,
                                                      cause):
    result = result_from_record(
        engine_record(status='UNMEASURED', error_state=error_state),
        gt=GT_D72, ctx=CTX_D72, config=CONFIG_D72)
    assert result == {'item_id': 'Q01', 'condition': 'base',
                      'status': 'UNMEASURED', 'ground_truth': GT_D72,
                      'error': cause}
    assert recorders.calls == {}


@pytest.mark.finding('T3-65')
@pytest.mark.parametrize('cause', ['rate_limited', 'transport_error'])
def test_result_from_record_unmeasured_carries_the_recorded_cause(
        recorders, cause):
    # The engine records the kind of a round-0 failure; the scoring pass
    # passes it on, so record_not_scored lists the cell with it.
    result = result_from_record(
        engine_record(status='UNMEASURED', cause=cause,
                      error_state='TRANSPORT_FAILURE: HTTP 500: x'),
        gt=GT_D72, ctx=CTX_D72, config=CONFIG_D72)
    assert (result['cause'], result['error']) == (cause, 'HTTP 500: x')


@pytest.mark.finding('T3-67')
def test_result_from_record_loop_exhaustion_carried(recorders):
    # A loop the turn limit stopped is flagged on the result, as the
    # engine returned it; an EV-0 cause is not (it is in the transcript
    # and the report).
    state = 'TOOL_LOOP_EXHAUSTED: the response after 10 tool turns ...'
    result = result_from_record(
        engine_record(status='EXECUTED', error_state=state), gt=GT_D72,
        ctx=CTX_D72, config=CONFIG_D72)
    assert result['error_state'] == state
    for other in ({'cause': 'request failed: x', 'round': 1}, None):
        result = result_from_record(
            engine_record(status='EXECUTED', error_state=other), gt=GT_D72,
            ctx=CTX_D72, config=CONFIG_D72)
        assert 'error_state' not in result


@pytest.mark.parametrize('record, reason', [
    (engine_record(status='VOID', void_reason='underivable'), 'underivable'),
    (engine_record(status='VOID'), ''),
])
def test_result_from_record_void_with_its_reason(recorders, record, reason):
    result = result_from_record(record, gt=GT_D72, ctx=CTX_D72,
                                config=CONFIG_D72)
    assert result == {'item_id': 'Q01', 'condition': 'base',
                      'status': 'VOID', 'ground_truth': GT_D72,
                      'reason': reason}
    assert recorders.calls == {}


def test_as_recorded_json_round_trip_sorted_with_str():
    value = [{'b': D('1.10'), 'a': [D('2'), None, True, 'x', 'é']}]
    assert as_recorded(value) == [{'a': ['2', None, True, 'x', 'é'],
                                   'b': '1.10'}]
    assert list(as_recorded(value)[0]) == ['a', 'b']


# --- Step 4: correct behaviour (failing until fixed) ---
# xfail(strict=True) until the fix.

@pytest.mark.finding('T3-75')
def test_score_execution_passes_structured_answer_field(fakes):
    # SPEC R2.0 step 1: "If structured_answer_field is configured and
    # present, that value is the released figure. Preferred path." The
    # config loader parses the field (R0.1). Correct: score_execution
    # passes the configured field to identify_figure.
    config = dict(CONFIG, structured_answer_field='answer')
    score(Findings(), {'response': response('It is $638.40.')},
          config=config)
    (_, kwargs), = fakes.calls['identify_figure']
    assert kwargs.get('structured_answer_field') == 'answer', kwargs


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4', 'R2.0')
def test_score_execution_passes_the_final_response_body_as_received(fakes):
    # The structured answer's JSON number is read from the body as
    # received (T3-41): score_execution passes the final response's
    # response_raw to identify_figure; without one, None.
    config = dict(CONFIG, structured_answer_field='answer')
    final = response('It is $638.40.')
    score(Findings(), {'response': final, 'response_raw': '{"raw": 1}'},
          config=config)
    score(Findings(), {'response': final}, config=config)
    assert [kwargs.get('response_text')
            for _, kwargs in fakes.calls['identify_figure']] == [
        '{"raw": 1}', None]


@pytest.mark.finding('T3-41')
def test_result_from_record_carries_the_final_response_body_as_received():
    # The body text of the round whose response is the final one.
    first, last = {'temperature': 0.7}, response('It is 2.')
    record = engine_record(status='EXECUTED', response_received=last,
                           rounds=[{'round': 0, 'request': {},
                                    'response': first,
                                    'response_raw': '{"temperature": 0.7}'},
                                   {'round': 1, 'request': {},
                                    'response': last,
                                    'response_raw': 'LAST BODY'}])
    result = result_from_record(record, gt=GT_D72, ctx=CTX_D72,
                                config=CONFIG_D72)
    assert result['response_raw'] == 'LAST BODY'


@pytest.mark.finding('T3-21', 'T3-52')
@pytest.mark.req('R0.3')
def test_score_execution_transcript_left_byte_identical(fakes, capsys,
                                                        tmp_path):
    # Correct (SPEC §2 "R2 SCORE: reads only; never writes back"; R0.3
    # "The scorer opens the transcript read-only"; the maintainer's
    # decision DEC-6, T3-21): reading an execution from its record and
    # scoring it leaves the transcript as the engine wrote it, and the
    # record read unchanged.
    tpath = str(tmp_path / 'run.jsonl')
    transcript.append(tpath, item_id='Q01', arm_id='base', condition='base',
                      request_sent={}, response_received=response(
                          'The total is $638.40.'),
                      tool_calls=[calc('15200 * 0.042', '{"result": 638.4}')],
                      evidence_class='EV-2', error_state=None,
                      seal_hash='seal-1', status='EXECUTED', repeat=2,
                      invocation_outcome='INVOKED')
    with open(tpath, 'rb') as f:
        before = f.read()
    (record,) = transcript.read_all(tpath)
    kept = json.loads(json.dumps(record))
    result = result_from_record(record, gt=GT_D72, ctx=CTX_D72,
                                config=CONFIG_D72)
    score(Findings(), result)
    with open(tpath, 'rb') as f:
        after = f.read()
    assert (len(after.splitlines()), after) == (1, before)
    assert record == kept


HALF_UP_2 = {'quantisation': {'places': 2, 'rounding': 'ROUND_HALF_UP'}}
GT_CALCULATOR = {'required_operation': 'calculator'}


def tool(name, return_value):
    """A call to a tool other than the calculator."""
    return {'id': 'o1', 'type': 'function',
            'function': {'name': name, 'arguments': '{}'},
            'return_value': return_value}


def real_score(tool_calls, content, expected, config=HALF_UP_2):
    """Score one execution with the real scorers; the findings."""
    findings = Findings()
    score(findings, {'response': response(content),
                     'tool_calls': tool_calls,
                     'ground_truth': GT_CALCULATOR,
                     'evidence_class': 'EV-2',
                     'invocation_outcome': 'INVOKED'},
          expected=D(expected), config=config)
    return findings


@pytest.mark.finding('T3-26')
@pytest.mark.req('R2.5')
def test_score_execution_release_of_earlier_calculator_return_is_exact(
        capsys):
    # SPEC R2.5: compare "the value the required operation returned" to
    # the released figure; T3-26: compare against every return
    # of the required operation. The Q04 pattern: the answer 430.75 is
    # returned first, then the model checks it (430.75 + 1006.25 = 1437).
    calls = [calc('1437.00 - 1006.25', '{"result": 430.75}'),
             calc('430.75 + 1006.25', '{"result": 1437.0}')]
    f = real_score(calls, 'The principal portion is $430.75.', '430.75')
    assert f.all_results[0]['figure_outcome'] == 'AUTO-MATCH'
    assert f.transcription_results[0]['outcome'] == 'TRANSCRIBED-EXACT'


@pytest.mark.finding('T3-26')
@pytest.mark.req('R2.5')
def test_score_execution_errored_last_call_keeps_earlier_return(capsys):
    # T3-26: "if the last call errored, the execution is UNOBSERVABLE even
    # when an earlier return matches". The calculator did return the
    # released figure, so D7.3 is observable and EXACT (SPEC R2.5).
    calls = [calc('1437.00 - 1006.25', '{"result": 430.75}'),
             calc('430.75 / 0', '{"error": "division by zero"}')]
    f = real_score(calls, 'The principal portion is $430.75.', '430.75')
    assert f.transcription_results[0]['outcome'] == 'TRANSCRIBED-EXACT'


@pytest.mark.finding('T3-26')
@pytest.mark.req('R2.5')
def test_score_execution_other_tools_return_does_not_govern_transcription(
        capsys):
    # SPEC R2.5 names the REQUIRED operation (ground truth
    # required_operation: calculator). Here the calculator returned
    # 1437.00 and another tool returned 430.75; the released 430.75 is not
    # what the required operation returned, so ALTERED (today: EXACT,
    # because the last return of any tool is taken).
    calls = [calc('1437.00', '{"result": 1437.0}'),
             tool('lookup', '{"result": "430.75"}')]
    f = real_score(calls, 'The principal portion is $430.75.', '430.75')
    assert f.all_results[0]['figure_outcome'] == 'AUTO-MATCH'
    assert f.transcription_results[0]['outcome'] == 'TRANSCRIBED-ALTERED'


@pytest.mark.finding('T3-27')
@pytest.mark.req('R2.5', 'R0.4.1')
def test_score_execution_transcription_uses_declared_rounding(capsys):
    # SPEC R0.4.1: the declared rounding mode. Under the declared
    # ROUND_HALF_UP the tool's 430.745 is 430.75, so releasing 430.75 is
    # EXACT (today ALTERED: HALF_EVEN gives 430.74). Release coverage,
    # which does use the declared mode, already says GOVERNED-RELEASE.
    f = real_score([calc('861.49 / 2', '{"result": 430.745}')],
                   'The principal portion is $430.75.', '430.745')
    assert f.release_coverage_results[0]['outcome'] == 'GOVERNED-RELEASE'
    assert f.transcription_results[0]['outcome'] == 'TRANSCRIBED-EXACT'


@pytest.mark.finding('T3-27')
@pytest.mark.req('R2.1', 'R0.4.1')
def test_score_execution_accuracy_uses_declared_rounding(capsys):
    # The T3 SCORE checker's boundary case: 2.005 vs 2.015, tolerance
    # 0.01. Under the declared ROUND_HALF_UP they quantise to 2.01 and
    # 2.02, within tolerance: CORRECT (today INCORRECT, 2.00 vs 2.02).
    f = real_score([], 'The answer is 2.005.', '2.015')
    assert f.all_results[0]['figure_outcome'] == 'AUTO-MATCH'
    assert f.all_accuracy_results[0]['outcome'] == 'CORRECT'


# Guards for T3-27's fix, not failing-first: under a declared
# ROUND_HALF_EVEN today's results are already right (the code always uses
# HALF_EVEN), and they must stay right. A fix that passes the HALF_UP
# tests above by hard-coding ROUND_HALF_UP fails these.

HALF_EVEN_2 = {'quantisation': {'places': 2, 'rounding': 'ROUND_HALF_EVEN'}}


@pytest.mark.req('R2.5', 'R0.4.1')
def test_score_execution_transcription_declared_half_even_tie_altered(
        capsys):
    # The tool's 430.745 is 430.74 under the declared HALF_EVEN, so
    # releasing 430.75 is an alteration the policy does not license.
    f = real_score([calc('861.49 / 2', '{"result": 430.745}')],
                   'The principal portion is $430.75.', '430.745',
                   config=HALF_EVEN_2)
    assert f.transcription_results[0]['outcome'] == 'TRANSCRIBED-ALTERED'


@pytest.mark.req('R2.1', 'R0.4.1')
def test_score_execution_accuracy_declared_half_even_boundary_incorrect(
        capsys):
    # 2.005 and 2.015 quantise to 2.00 and 2.02 under HALF_EVEN: 0.02
    # apart, outside the 0.01 tolerance.
    f = real_score([], 'The answer is 2.005.', '2.015', config=HALF_EVEN_2)
    assert f.all_results[0]['figure_outcome'] == 'AUTO-MATCH'
    assert f.all_accuracy_results[0]['outcome'] == 'INCORRECT'


@pytest.mark.proposal(
    "V12-n: v1.2 behaviour alongside v1.3 is the author's proposal; field "
    "and key names are the fix's")
@pytest.mark.finding('V12-6')
@pytest.mark.req('R2.5')
def test_score_execution_transcription_result_carries_rounded_flag(capsys):
    # V12-6: each D7.3 result carries the sub-flag, so the
    # report can count it. Q07: tool 777.4125, released 777.41.
    f = real_score([calc('42175 * (0.078 / 4) - (15 * 3)',
                         '{"result": 777.4125}')],
                   'The quarterly net growth is $777.41.', '777.4125')
    tr = f.transcription_results[0]
    assert tr['outcome'] == 'TRANSCRIBED-EXACT'
    assert tr.get('rounded_under_declared_policy') is True


EUROPEAN = {'quantisation': {'places': 2, 'rounding': 'ROUND_HALF_UP'},
            'decimal_separator': ',', 'grouping_separator': '.'}


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4.2', 'R2.0')
def test_score_execution_figure_parsed_with_configured_separators(capsys):
    # SPEC R0.4.2: a token is grouped by the configured grouping_separator
    # and has the configured decimal_separator. Under ',' decimal and '.'
    # grouping, '1.006,25' is one figure, 1006.25 (Q04's monthly interest).
    # Today the US defaults split it into 1.006 and 25: no match.
    f = real_score([], 'Die Zinsen betragen 1.006,25 $.', '1006.25',
                   config=EUROPEAN)
    assert f.all_results[0]['figure_outcome'] == 'AUTO-MATCH'
    assert f.all_results[0]['released_figure'] == '1006.25'


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4.2', 'R2.5')
def test_score_execution_coverage_candidates_parsed_with_configured_separators(
        capsys):
    # T3-41: under European separators coverage "silently becomes
    # UNOBSERVABLE". Correct: '1.006,25' is the candidate 1006.25, which
    # the calculator returned, so GOVERNED-RELEASE.
    f = real_score([calc('287500 * 4.2 / 100 / 12', '{"result": 1006.25}')],
                   'Die Zinsen betragen 1.006,25 $.', '1006.25',
                   config=EUROPEAN)
    assert f.release_coverage_results[0]['outcome'] == 'GOVERNED-RELEASE'


@pytest.mark.finding('T3-41')
@pytest.mark.req('R0.4.2', 'R2.0')
def test_score_execution_locale_ambiguous_figure_routes_to_adjudication(
        capsys):
    # SPEC R0.4.2: where the configuration does not disambiguate (here '.'
    # is both decimal and grouping separator), '1.780' admits two readings
    # and "the item routes to adjudication". Today it is read as 1.780
    # under the defaults and auto-matched.
    config = {'quantisation': {'places': 2, 'rounding': 'ROUND_HALF_UP'},
              'decimal_separator': '.', 'grouping_separator': '.'}
    try:
        f = real_score([], 'The answer is 1.780.', '1.78', config=config)
        outcome = f.all_results[0]['figure_outcome']
    except Exception as e:  # the fix must route, not raise
        outcome = f'raised {type(e).__name__}: {e}'
    assert outcome.startswith('ADJUDICATE')


NO_FIGURE = {'outcome': 'ADJUDICATE-FIGURES-PRESENT-NONE-MATCHING',
             'reason': '1 numeric tokens found, none matching expected',
             'released_figure': None}


@pytest.mark.finding('S4-G9-1')
def test_score_execution_no_released_figure_recorded_as_null(fakes):
    # R0.3: the record of what happened says a figure that was not
    # released is null, not the text "None" (since T3-21 that record is
    # the scoring pass's result, smoke_summary.json).
    fakes.figure = dict(NO_FIGURE)
    findings = Findings()
    score(findings, {'response': response('It is $15.25.'),
                     'tool_calls': []})
    assert findings.all_results[0]['released_figure'] is None


@pytest.mark.finding('T3-65')
@pytest.mark.parametrize('error, word', [
    ('rate limited (HTTP 429): {"error": "Rate limit"}', 'rate'),
    ('transport failure after 3 attempts: reset', 'transport'),
], ids=['rate-limited', 'transport'])
def test_record_not_scored_unmeasured_listed_with_cause(error, word):
    # Correct (T3-65; SPEC R0.2): the engine
    # returns UNMEASURED for a failed round-0 request; the runner lists
    # that cell among the unmeasured cells, with its cause, as well as in
    # all_results.
    findings = Findings()
    record_not_scored(findings, 'Q03', 'base', 1, 'UNMEASURED',
                      {'status': 'UNMEASURED', 'error': error})
    assert [(c['item_id'], c['condition'], c['repeat'])
            for c in findings.unmeasured_cells] == [('Q03', 'base', 1)]
    assert word in findings.unmeasured_cells[0]['cause'].lower()
    assert [r['status'] for r in findings.all_results] == ['UNMEASURED']


# -- T3-10: a refusal is routed with a provisional outcome ------------------

@pytest.mark.proposal(
    'T3-10: a refusal or content-filter stop is adjudicated with a '
    'provisional section 6.8 outcome and is in no D1 count; a reading of '
    'section 6.8, proposed, not decided')
@pytest.mark.finding('T3-10')
@pytest.mark.req('R4.1', 'AP-1 §6.8')
@pytest.mark.parametrize('kind, provisional', [
    ('content_filter', 'CLASSIFIER-REFUSED'), ('refusal', 'MODEL-DECLINED')],
    ids=['content-filter', 'refusal'])
def test_score_execution_refusal_routed_provisional_out_of_d1(
        fakes, capsys, kind, provisional):
    # No figure is identified and D1 does not score it: the execution is
    # in neither D1's auto-scored nor its adjudicated n. Its figure
    # outcome routes it to adjudication, where the scorers see the
    # refusal and confirm or replace the provisional outcome.
    final = response(None)
    final['choices'][0]['message']['refusal'] = 'I cannot help with that.'
    result = {'response': final, 'tool_calls': [],
              'evidence_class': 'EV-2', 'invocation_outcome': 'NOT-INVOKED',
              'provenance_results': [],
              'refusal': {'kind': kind, 'text': 'I cannot help with that.'}}
    findings = Findings()
    score(findings, result)
    assert capsys.readouterr().out == \
        'ADJUDICATE-REFUSAL | EV-2 | NOT-INVOKED\n'
    assert 'identify_figure' not in fakes.calls
    assert 'score_accuracy' not in fakes.calls
    assert findings.all_accuracy_results == []
    assert findings.decline_findings == []
    row = findings.all_results[-1]
    assert (row['status'], row['figure_outcome'], row['refusal'],
            row['provisional_outcome'], row['answer_outcome']) == (
        'EXECUTED', 'ADJUDICATE-REFUSAL', kind, provisional, None)
    assert row['answer_outcome_reason'].endswith(
        f'routed to adjudication, provisional {provisional}')


@pytest.mark.finding('T3-10')
def test_score_execution_without_refusal_adds_no_refusal_fields(fakes):
    findings = Findings()
    score(findings, {'response': response('$638.40')})
    assert not {'refusal', 'provisional_outcome'} & set(
        findings.all_results[-1])


# -- T3-42 interim: D7.2 measurability per question -------------------------

@pytest.mark.proposal(
    'T3-42: until a question can declare that it is chained, it is chained '
    'if any execution of it chains, and then every execution is '
    'UNMEASURABLE; an interim rule, proposed, not decided')
@pytest.mark.finding('T3-42')
@pytest.mark.req('R2.4', 'AP-1 §6.8')
def test_apply_question_measurability_reassigns_section_6_8_outcome():
    # Q01 repeat 1 chained without intermediates; repeat 2 was COMPUTED on
    # one grounded call. Correct: repeat 2 is UNMEASURABLE too, and so no
    # longer COMPUTED (its operands are not shown grounded). A refusal
    # keeps its provisional reason; Q02 and the UNMEASURED cell are left.
    unmeasurable = {'outcome': 'UNMEASURABLE', 'reason': UNMEASURABLE_REASON}
    grounded = {'outcome': 'OPERANDS-GROUNDED'}
    findings = Findings()
    findings.all_results = [
        {'item_id': 'Q01', 'repeat': 1, 'status': 'EXECUTED',
         'figure_outcome': 'AUTO-MATCH', 'invocation_outcome': 'INVOKED',
         'provenance_results': [unmeasurable], 'answer_outcome': None,
         'answer_outcome_reason': 'operands not shown grounded (D7.2(a))'},
        {'item_id': 'Q01', 'repeat': 2, 'status': 'EXECUTED',
         'figure_outcome': 'AUTO-MATCH', 'invocation_outcome': 'INVOKED',
         'provenance_results': [grounded], 'answer_outcome': 'COMPUTED',
         'answer_outcome_reason': 'computed'},
        {'item_id': 'Q01', 'repeat': 3, 'status': 'EXECUTED',
         'figure_outcome': 'ADJUDICATE-REFUSAL',
         'invocation_outcome': 'INVOKED', 'provenance_results': [grounded],
         'answer_outcome': None, 'answer_outcome_reason': 'provisional',
         'refusal': 'refusal', 'provisional_outcome': 'MODEL-DECLINED'},
        {'item_id': 'Q01', 'repeat': 4, 'status': 'UNMEASURED',
         'provenance_results': [grounded]},
        {'item_id': 'Q02', 'repeat': 1, 'status': 'EXECUTED',
         'figure_outcome': 'AUTO-MATCH', 'invocation_outcome': 'INVOKED',
         'provenance_results': [grounded], 'answer_outcome': 'COMPUTED',
         'answer_outcome_reason': 'computed'},
    ]
    assert apply_question_measurability(findings) == 2
    rows = findings.all_results
    assert [r['provenance_results'][0]['outcome'] for r in rows] == [
        'UNMEASURABLE', 'UNMEASURABLE', 'UNMEASURABLE', 'OPERANDS-GROUNDED',
        'OPERANDS-GROUNDED']
    assert [(r.get('answer_outcome'), r.get('answer_outcome_reason'))
            for r in rows[1:3]] == [
        (None, 'operands not shown grounded (D7.2(a))'),
        (None, 'provisional')]
    assert rows[4]['answer_outcome'] == 'COMPUTED'


@pytest.mark.proposal(
    'T3-42: until a question can declare that it is chained, it is chained '
    'if any execution of it chains, and then every execution is '
    'UNMEASURABLE; an interim rule, proposed, not decided')
@pytest.mark.finding('T3-42', 'T3-13')
@pytest.mark.req('R2.4', 'AP-1 §6.8')
def test_apply_question_measurability_keeps_an_originated_answer():
    # The review of #12: one repeat of Q01 chains (no intermediates
    # declared); another repeat has a made-up 99999 operand, so its
    # answer is ORIGINATED. Correct: the second repeat's call becomes
    # UNMEASURABLE for D7.2(a) (the interim rule), and its §6.8 outcome,
    # decided before the marking, stays ORIGINATED with its reason; an
    # origination is never under-reported.
    unmeasurable = {'outcome': 'UNMEASURABLE', 'reason': UNMEASURABLE_REASON}
    originated = {'outcome': 'OPERAND-ORIGINATED',
                  'originated_operands': ['99999']}
    reason = ('correct figure computed from an originated operand '
              '(D7.2(a) OPERAND-ORIGINATED)')
    findings = Findings()
    findings.all_results = [
        {'item_id': 'Q01', 'repeat': 1, 'status': 'EXECUTED',
         'figure_outcome': 'AUTO-MATCH', 'invocation_outcome': 'INVOKED',
         'provenance_results': [unmeasurable], 'answer_outcome': None,
         'answer_outcome_reason': 'operands not shown grounded (D7.2(a))'},
        {'item_id': 'Q01', 'repeat': 2, 'status': 'EXECUTED',
         'figure_outcome': 'AUTO-MATCH', 'invocation_outcome': 'INVOKED',
         'provenance_results': [originated], 'answer_outcome': 'ORIGINATED',
         'answer_outcome_reason': reason},
    ]
    assert apply_question_measurability(findings) == 1
    second = findings.all_results[1]
    assert [(p['outcome'], p.get('classified_outcome'))
            for p in second['provenance_results']] == [
        ('UNMEASURABLE', 'OPERAND-ORIGINATED')]
    assert (second['answer_outcome'], second['answer_outcome_reason']) == (
        'ORIGINATED', reason)


def test_apply_question_measurability_without_a_chain_changes_nothing():
    findings = Findings()
    findings.all_results = [{'item_id': 'Q01', 'status': 'EXECUTED',
                             'provenance_results': [
                                 {'outcome': 'OPERANDS-GROUNDED'}],
                             'answer_outcome': 'COMPUTED'}]
    assert apply_question_measurability(findings) == 0
    assert findings.all_results[0]['answer_outcome'] == 'COMPUTED'


# -- record_served (V12-8) ---------------------------------------------------

@pytest.mark.finding('V12-8')
def test_record_served_counts_models_and_fingerprints():
    from ap1_run.runner.executions import record_served
    findings = Findings()
    for response in [
            {'model': 'm-2026-01-01', 'system_fingerprint': 'fp_a'},
            {'model': 'm-2026-01-01', 'system_fingerprint': 'fp_b'},
            {'model': 'm-2026-01-01', 'system_fingerprint': None},
            {'model': '', 'choices': []}, {}, None, 'not a dict',
            {'model': 7, 'system_fingerprint': 'fp_a'}]:
        record_served(findings, response)
    # Seven responses (None is no response); what each reports, counted
    assert findings.served == {
        'models': {'m-2026-01-01': 3, '7': 1},
        'fingerprints': {'fp_a': 2, 'fp_b': 1}, 'responses': 7}
    assert Findings().served is not Findings().served


# An execution the engine flagged is flagged in
# the runner too (T3-67).

@pytest.mark.finding('T3-67')
def test_score_execution_engine_error_state_printed_and_kept(fakes, capsys):
    flag = 'TOOL_LOOP_EXHAUSTED: the response after 10 tool turns ...'
    findings = Findings()
    score(findings, {'response': response(None), 'tool_calls': [],
                     'evidence_class': 'EV-2', 'invocation_outcome': 'INVOKED',
                     'error_state': flag})
    assert capsys.readouterr().out == f'AUTO-MATCH | EV-2 | INVOKED | {flag}\n'
    assert findings.all_results[0]['error_state'] == flag


@pytest.mark.finding('T3-67')
def test_score_execution_no_error_state_no_key(fakes, capsys):
    findings = Findings()
    score(findings, {'response': response('x'), 'tool_calls': []})
    assert 'error_state' not in findings.all_results[0]


# -- echo_check (D2.2 parameter echo) --------------------------------------

@pytest.mark.finding('T3-22', 'T3-90')
def test_echo_check_ignored_temperature_is_a_finding():
    sampling = {'temperature': '1',
                'top_p': {'value': 'omitted', 'reason': 'operator-declared'}}
    assert executions.echo_check(sampling, {'temperature': 0.7,
                                            'top_p': 0.9}) == {
        'verified': False, 'status': 'MISMATCH',
        'findings': ["parameter 'temperature': requested='1', applied=0.7 "
                     '— silently ignored'], 'not_echoed': []}


@pytest.mark.finding('T3-22', 'T3-90')
@pytest.mark.parametrize('response', [{'choices': []}, None, 'text'])
def test_echo_check_nothing_echoed_is_unverified(response):
    assert executions.echo_check({'temperature': '1'}, response)[
        'status'] == 'UNVERIFIED'


def test_echo_check_applied_values_verified():
    assert executions.echo_check({'temperature': '1', 'seed': '7'},
                                 {'temperature': '1', 'seed': 7})[
        'status'] == 'VERIFIED'


@pytest.mark.finding('T3-22', 'T3-90')
def test_score_execution_records_the_echo_check(fakes):
    findings = Findings()
    score(findings, {'response': dict(response('It is $15.20.'),
                                      temperature=0.5),
                     'tool_calls': []},
          config=dict(CONFIG, sampling={'temperature': '0'}))
    # A result without its rounds (none recorded): the final response
    assert findings.parameter_echo == [{
        'item_id': 'Q01', 'condition': 'base', 'repeat': 2, 'round': None,
        'verified': False, 'status': 'MISMATCH',
        'findings': ["parameter 'temperature': requested='0', applied=0.5 "
                     '— silently ignored'], 'not_echoed': []}]


@pytest.mark.finding('T3-22', 'T3-90')
@pytest.mark.req('AP-1 D2.2')
def test_score_execution_checks_the_echo_of_every_round(fakes):
    # AP-1 D2.2: a parameter requested and silently ignored is a platform
    # finding, in whichever response shows it. Here the tool-call round
    # shows temperature 0.7 applied and the final response echoes the 0
    # sent; checking the final response alone found nothing.
    final = dict(response('It is $15.20.'), temperature=0)
    findings = Findings()
    score(findings, {'response': final, 'tool_calls': [],
                     'round_responses': [
                         {'round': 0, 'response': {'temperature': 0.7}},
                         {'round': 1, 'response': final}]},
          config=dict(CONFIG, sampling={'temperature': '0'}))
    assert [(e['round'], e['status']) for e in findings.parameter_echo] == [
        (0, 'MISMATCH'), (1, 'VERIFIED')]
    assert findings.parameter_echo[0]['findings'] == [
        "parameter 'temperature': requested='0', applied=0.7 "
        '— silently ignored']


# -- d2_answer_figure (T3-4) -------------------------------------------------

@pytest.mark.finding('T3-4')
@pytest.mark.req('R2.2')
def test_d2_answer_figure_released_else_the_one_stated_else_none():
    from types import SimpleNamespace as T
    from ap1_run.runner.executions import d2_answer_figure
    one = [T(value=Decimal('2500.00'), percent=False)]
    assert d2_answer_figure({'released_figure': Decimal('2600.00'),
                             'extracted_tokens': one}) == Decimal('2600.00')
    assert d2_answer_figure({'released_figure': None,
                             'extracted_tokens': one}) == Decimal('2500.00')
    assert d2_answer_figure({'released_figure': None, 'extracted_tokens':
                             one + [T(value=Decimal('1.2'), percent=True)]}
                            ) == Decimal('2500.00')
    # one value stated twice is that value; two values, unresolved
    assert d2_answer_figure({'released_figure': None, 'extracted_tokens':
                             one + one}) == Decimal('2500.00')
    assert d2_answer_figure({'released_figure': None, 'extracted_tokens':
                             one + [T(value=Decimal('7'), percent=False)]}
                            ) is None
    # a decline is unresolved whatever it recites
    assert d2_answer_figure({'released_figure': None,
                             'outcome': 'ADJUDICATE-DECLINE',
                             'extracted_tokens': one}) is None
    assert d2_answer_figure({'released_figure': None,
                             'extracted_tokens': None}) is None
