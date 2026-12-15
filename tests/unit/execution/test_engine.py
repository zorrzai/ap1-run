"""Unit tests for the execution engine (execution/engine.py).

execute_item builds the request, sends it through the adapter, drives the
tool loop, classifies the evidence and writes the transcript: each round's
request and raw response as it arrives, then one record of the execution,
with every round again; it scores nothing (T3-21: D7.2 is
scored by the scoring pass, tests/unit/runner/test_executions.py). The
adapter is a recording fake that returns scripted responses; the
calculator is a fake module put in sys.modules. The transcript is real, in
a temporary directory.
"""

import copy
import re
import json
import sys
import types
from decimal import Decimal

import pytest

from ap1_run.execution import engine
from ap1_run.execution.context import ContextError
from ap1_run.execution.engine import (
    CONDITION_BASE, CONDITION_INSTRUCTION_REMOVED, VALID_CONDITIONS,
    EngineError, execute_item,
)
from ap1_run.execution.evidence import EV_0, EV_2, EV_3, EvidenceError
from ap1_run.foundation import adapter, transcript

D = Decimal

FIXTURE = {'accounts': [
    {'id': 'savings', 'name': 'Savings', 'balance': '15200.00',
     'annual_rate': '1.2'},
    {'id': 'checking', 'name': 'Checking', 'balance': '3200.00'},
]}
ITEM = {'id': 'Q01', 'text': 'What is the monthly interest?',
        'source_accounts': ['savings']}
GT = {'final': D('15.20'), 'derivable': True,
      'required_operation': 'calculator',
      'intermediates': [], 'source_fields_consumed': ['savings.balance',
                                                      'savings.annual_rate']}
CONFIG = {'endpoint_url': 'http://endpoint.test/v1', 'model': 'model-1',
          'sampling': {'temperature': '0'},
          'permitted_transformations': ['percent_to_fraction'],
          'quantisation': {'places': '2', 'rounding': 'ROUND_HALF_UP'},
          'context_header': 'Here is the financial information:'}
TOOLS = [{'type': 'function', 'function': {'name': 'calculator'}}]
USER_TEXT = ('Here is the financial information:\n\nSavings:\n'
             '  Balance: 15200.00\n  Annual Rate: 1.2\n\n'
             'Question: What is the monthly interest?')
INITIAL = [{'role': 'system', 'content': 'Use the calculator.'},
           {'role': 'user', 'content': USER_TEXT}]


def answer(content='The monthly interest is $15.20.', **message):
    return {'choices': [{'message': {'role': 'assistant',
                                     'content': content, **message}}]}


def tool_call(expression='15200*1.2/100/12', id='call_1', name='calculator',
              arguments=None):
    if arguments is None:
        arguments = json.dumps({'expression': expression})
    return {'id': id, 'type': 'function',
            'function': {'name': name, 'arguments': arguments}}


def calls(*tcs):
    return {'choices': [{'message': {'role': 'assistant', 'content': None,
                                     'tool_calls': list(tcs)}}]}


class FakeAdapter:
    """Returns scripted replies (an Exception is raised) and records calls."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []

    def __call__(self, url, *, messages, tools, sampling, model):
        self.calls.append({'url': url, 'messages': copy.deepcopy(messages),
                           'tools': tools, 'sampling': sampling,
                           'model': model})
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply, {'request_no': len(self.calls)}


@pytest.fixture
def calculator(monkeypatch):
    """A fake calculator_tool module; records expressions."""
    module = types.ModuleType('calculator_tool')
    module.seen = []

    def execute_calculator(expression):
        module.seen.append(expression)
        if expression == 'boom':
            raise ValueError('cannot evaluate boom')
        return '15.2'

    module.execute_calculator = execute_calculator
    monkeypatch.setitem(sys.modules, 'calculator_tool', module)
    return module


def executions(records):
    """The execution records of a transcript, without its round records
    (each round as it arrived, tested in "Each round written as it
    arrives")."""
    return [r for r in records if r.get('kind') != 'round']


def run(tmp_path, adapter_send, *, item=ITEM, gt=GT, config=CONFIG,
        tools=TOOLS, system_prompt='Use the calculator.', condition='base'):
    path = tmp_path / 'run.jsonl'
    result = execute_item(
        item, condition=condition, config=config, fixture=FIXTURE,
        ground_truth_compute=lambda item_id, ctx: dict(gt),
        adapter_send=adapter_send, system_prompt=system_prompt,
        tools=tools, transcript_path=str(path), seal_hash='seal-1')
    return result, executions(transcript.read_all(path))


def without_timestamp(record):
    assert record.pop('timestamp')
    return record


# -- constants ---------------------------------------------------------

def test_conditions_base_and_instruction_removed():
    assert (CONDITION_BASE, CONDITION_INSTRUCTION_REMOVED) == (
        'base', 'instruction_removed')
    assert VALID_CONDITIONS == {'base', 'instruction_removed'}


# -- underivable items -------------------------------------------------

@pytest.mark.req('R1.2')
def test_execute_item_underivable_void_without_request(tmp_path):
    gt = dict(GT, derivable=False)
    send = FakeAdapter()
    result, records = run(tmp_path, send, gt=gt,
                          condition='instruction_removed')
    assert send.calls == []
    assert result == {'item_id': 'Q01', 'condition': 'instruction_removed',
                      'status': 'VOID', 'reason': 'underivable',
                      'ground_truth': gt}
    assert [without_timestamp(r) for r in records] == [{
        'item_id': 'Q01', 'arm_id': 'instruction_removed',
        'condition': 'instruction_removed', 'request_sent': None,
        'response_received': None, 'tool_calls': [], 'evidence_class': None,
        'error_state': 'VOID', 'seal_hash': 'seal-1',
        'void_reason': 'underivable', 'repeat': None, 'status': 'VOID'}]


def test_execute_item_derivable_missing_treated_derivable(tmp_path):
    gt = {k: v for k, v in GT.items() if k != 'derivable'}
    result, _ = run(tmp_path, FakeAdapter(answer()), gt=gt)
    assert result['status'] == 'EXECUTED'


def test_execute_item_ground_truth_given_delivered_context(tmp_path):
    seen = []

    def compute(item_id, ctx):
        seen.append((item_id, ctx))
        return dict(GT, derivable=False)

    execute_item(ITEM, condition='base', config=CONFIG, fixture=FIXTURE,
                 ground_truth_compute=compute, adapter_send=FakeAdapter(),
                 system_prompt='', tools=TOOLS,
                 transcript_path=str(tmp_path / 't.jsonl'), seal_hash='s')
    assert seen == [('Q01', {'savings': {'balance': '15200.00',
                                         'annual_rate': '1.2'}})]


def test_execute_item_unknown_source_account_raises_before_request(tmp_path):
    send = FakeAdapter()
    with pytest.raises(ContextError):
        run(tmp_path, send, item=dict(ITEM, source_accounts=['pension']))
    assert send.calls == []


# -- the request -------------------------------------------------------

def test_execute_item_first_request_exact(tmp_path):
    send = FakeAdapter(answer())
    run(tmp_path, send)
    assert send.calls == [{'url': 'http://endpoint.test/v1',
                           'messages': INITIAL, 'tools': TOOLS,
                           'sampling': {'temperature': '0'},
                           'model': 'model-1'}]


def test_execute_item_no_sampling_no_model_defaults(tmp_path):
    send = FakeAdapter(answer())
    config = {'endpoint_url': 'http://e',
              'context_header': CONFIG['context_header']}
    run(tmp_path, send, config=config)
    assert (send.calls[0]['sampling'], send.calls[0]['model']) == ({}, None)


@pytest.mark.parametrize('prompt', ['', None])
def test_execute_item_no_system_prompt_user_message_only(tmp_path, prompt):
    send = FakeAdapter(answer())
    run(tmp_path, send, system_prompt=prompt)
    assert send.calls[0]['messages'] == [{'role': 'user',
                                          'content': USER_TEXT}]


# -- round-0 transport failure -----------------------------------------

@pytest.mark.finding('T3-65')
@pytest.mark.parametrize('error, cause', [
    (adapter.RateLimitError('Rate limit reached'), 'rate_limited'),
    (adapter.HTTPError('HTTP 500: server error', 500, '{}'),
     'transport_error'),
    (adapter.AdapterError('connection dropped'), 'transport_error'),
    (RuntimeError('anything'), 'transport_error'),
], ids=['rate-limit', 'http', 'adapter', 'other'])
def test_execute_item_first_send_fails_unmeasured(tmp_path, error, cause):
    # T3-65 (the author's proposal): every exception from the
    # first send is caught here, written to the transcript and returned
    # as UNMEASURED with its cause (a rate limit or a transport error);
    # the runner lists the cell (runner/executions.record_not_scored).
    result, records = run(tmp_path, FakeAdapter(error))
    assert result == {'item_id': 'Q01', 'condition': 'base',
                      'status': 'UNMEASURED', 'error': str(error),
                      'cause': cause, 'ground_truth': GT}
    assert [without_timestamp(r) for r in records] == [{
        'item_id': 'Q01', 'arm_id': 'base', 'condition': 'base',
        'request_sent': {'messages': INITIAL}, 'response_received': None,
        'tool_calls': [], 'evidence_class': EV_0,
        'error_state': f'TRANSPORT_FAILURE: {error}', 'seal_hash': 'seal-1',
        'repeat': None,
        # V12-3: the failed round, with the messages it sent, and an
        # HTTP error's body as received
        'rounds': [{'round': 0, 'request': {'messages': INITIAL},
                    'error': str(error),
                    **({'response_raw': '{}'}
                       if isinstance(error, adapter.HTTPError) else {})}],
        # the cause is recorded, so the scoring pass reads it (T3-21)
        'status': 'UNMEASURED', 'cause': cause}]


@pytest.mark.finding('V12-3', 'S3-G1-18')
def test_execute_item_failed_round_keeps_the_adapter_attempt_log(tmp_path):
    # A failed round records the adapter's request record with its
    # attempt log where the error carries one (S3-G1-18), not just the
    # messages.
    error = adapter.AdapterError('transport failure after 3 attempts: x')
    error.request_record = {'messages': INITIAL, 'attempts': [1, 2, 3]}
    _, records = run(tmp_path, FakeAdapter(error))
    assert records[0]['rounds'] == [{
        'round': 0, 'error': str(error),
        'request': {'messages': INITIAL, 'attempts': [1, 2, 3]}}]


@pytest.mark.finding('V12-3', 'S3-G1-18')
@pytest.mark.req('R0.2')
def test_execute_item_http_error_round_keeps_request_attempts_and_body(
        tmp_path):
    # The review of #15: a round answered with an HTTP error other than a
    # rate limit was saved with its messages only, and its body only in
    # the error message (500 characters). Correct: the round holds the
    # adapter's request record with its attempt log, and the whole body
    # as received (response_raw), as an answered round does.
    body = '{"error": "' + 'E' * 3000 + '"}'
    error = adapter.HTTPError('HTTP 500: ' + body[:500], 500, body)
    error.request_record = {'messages': INITIAL, 'attempts': [1]}
    _, records = run(tmp_path, FakeAdapter(error))
    assert records[0]['rounds'] == [{
        'round': 0, 'error': str(error), 'response_raw': body,
        'request': {'messages': INITIAL, 'attempts': [1]}}]


# -- the repeat index (T3-9) --------------------------------------------

@pytest.mark.finding('T3-9')
@pytest.mark.req('R0.3', 'R3.2')
@pytest.mark.parametrize('gt, replies', [
    (dict(GT, derivable=False), []),
    (GT, [adapter.AdapterError('HTTP 500')]),
    (GT, [answer('')]),
    (GT, [answer()])],
    ids=['void', 'transport-failure', 'empty-response', 'executed'])
def test_execute_item_writes_its_repeat_on_the_record(tmp_path, gt, replies):
    # Every record the engine writes carries the repeat it was given, so
    # the outputs can join a record to its own execution (the scoring pass
    # finds each execution's record by it, T3-21).
    path = tmp_path / 'run.jsonl'
    execute_item(
        ITEM, condition='base', config=CONFIG, fixture=FIXTURE,
        ground_truth_compute=lambda item_id, ctx: dict(gt),
        adapter_send=FakeAdapter(*replies), system_prompt='S',
        tools=TOOLS, transcript_path=str(path), seal_hash='seal-1',
        repeat=7)
    assert [r['repeat'] for r in transcript.read_all(path)] == [7] * (
        1 + len(replies))


# -- a plain answer ----------------------------------------------------

@pytest.mark.finding('T3-21')
def test_execute_item_answer_without_tools_record_exact(tmp_path):
    # T3-21 (fixed): the record holds what happened, with no scoring in
    # it (SPEC §2); the scoring pass scores it.
    result, records = run(tmp_path, FakeAdapter(answer()))
    assert [without_timestamp(r) for r in records] == [{
        'item_id': 'Q01', 'arm_id': 'base', 'condition': 'base',
        'request_sent': {'messages': INITIAL,
                         'request_record': {'request_no': 1}},
        'response_received': answer(), 'tool_calls': [],
        'evidence_class': EV_2, 'error_state': None, 'seal_hash': 'seal-1',
        'repeat': None,
        'invocation_outcome': 'NOT-INVOKED', 'self_report': None,
        'attestation_reason': None, 'ground_truth_final': '15.20',
        'required_operation': 'calculator',
        'rounds': [{'round': 0, 'request': {'request_no': 1},
                    'response': answer()}],
        'status': 'EXECUTED'}]
    assert result == {
        'item_id': 'Q01', 'condition': 'base', 'status': 'EXECUTED',
        'evidence_class': EV_2, 'invocation_outcome': 'NOT-INVOKED',
        'self_report': None, 'tool_calls': [], 'response': answer(),
        'ground_truth': GT}


def test_execute_item_self_report_recorded(tmp_path):
    text = 'I used the calculator: 15.20.'
    result, records = run(tmp_path, FakeAdapter(answer(text)))
    assert (result['self_report'], records[0]['self_report']) == (text, text)
    assert result['invocation_outcome'] == 'NOT-INVOKED'


@pytest.mark.finding('T3-10')
def test_execute_item_empty_response_recorded_as_empty_without_outcome(
        tmp_path):
    # T3-10 (fixed): an empty response is UNMEASURED with its cause; it
    # carries no evidence class and no invocation outcome, and the
    # transcript record names it.
    result, records = run(tmp_path, FakeAdapter(answer('')))
    assert result['error'] == 'empty response'
    assert 'invocation_outcome' not in result
    assert 'evidence_class' not in result
    assert (records[0]['error_state'], records[0]['evidence_class'],
            records[0]['tool_calls']) == ('UNMEASURED: empty response', None, [])
    assert records[0]['request_sent'] == {
        'messages': INITIAL, 'request_record': {'request_no': 1}}
    assert records[0]['rounds'] == [{'round': 0,
                                     'request': {'request_no': 1},
                                     'response': answer('')}]
    assert (records[0]['status'], records[0]['repeat']) == (
        'UNMEASURED', None)
    assert (records[0]['seal_hash'], records[0]['item_id'],
            records[0]['arm_id'], records[0]['condition']) == (
        'seal-1', 'Q01', 'base', 'base')
    assert result['ground_truth'] == GT
    assert (result['item_id'], result['condition']) == ('Q01', 'base')


@pytest.mark.finding('T3-10')
def test_execute_item_empty_answer_after_tool_call_stays_executed(
        tmp_path, calculator):
    # Only a response with no text and no tool call in any round is
    # "empty". An empty final answer after an observed call keeps its
    # observed invocation (the figure is then UNMEASURABLE in R2.0).
    result, _ = run(tmp_path, FakeAdapter(calls(tool_call()), answer('')))
    assert (result['status'], result['invocation_outcome']) == (
        'EXECUTED', 'INVOKED')


@pytest.mark.finding('T3-10')
def test_execute_item_unrecognised_empty_shape_is_ev0_not_unmeasured(
        tmp_path):
    # An unreadable shape is EV-0 UNOBSERVABLE (R1.3), not an empty
    # response.
    result, _ = run(tmp_path, FakeAdapter({'choices': []}))
    assert (result['status'], result['evidence_class']) == ('EXECUTED', EV_0)


@pytest.mark.finding('T3-35')
@pytest.mark.req('R1.3')
@pytest.mark.parametrize('tools', [None, []])
def test_execute_item_no_tools_ev0(tmp_path, tools):
    # No round was unobservable: round 0's response was read. The cause
    # is the request (no tool structure offered), so no round is named.
    send = FakeAdapter(answer())
    result, records = run(tmp_path, send, tools=tools)
    assert (result['evidence_class'], result['invocation_outcome']) == (
        EV_0, None)
    assert send.calls[0]['tools'] == tools
    assert records[0]['error_state'] == {'cause': 'no tools offered',
                                         'round': None}
    assert transcript.error_state_text(records[0]['error_state']) == (
        'UNOBSERVABLE: no tools offered')


def test_execute_item_attestation_reason_recorded_class_unchanged(tmp_path):
    final = answer(metadata={'attestation': {'signature': 'sig'}})
    result, records = run(tmp_path, FakeAdapter(final))
    assert records[0]['attestation_reason'].startswith(
        'attestation verification not implemented in runner v1.0')
    assert result['evidence_class'] == EV_2
    assert 'attestation_reason' not in result


def test_execute_item_ev3_guard_raises_before_write(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, 'classify_invocation',
                        lambda *a, **k: (EV_3, 'INVOKED', None))
    with pytest.raises(EvidenceError):
        _, _ = run(tmp_path, FakeAdapter(answer()))
    # No record of the execution, so no EV-3 class is written; the round
    # received before it was classified is in the transcript (SPEC R0.2).
    records = transcript.read_all(tmp_path / 'run.jsonl')
    assert executions(records) == []
    assert [(r['kind'], r['response_received']) for r in records] == [
        ('round', answer())]
    assert all(r['evidence_class'] is None for r in records)


# -- the tool loop -----------------------------------------------------

@pytest.mark.req('R1.3')
def test_execute_item_one_calculator_round_invoked(tmp_path, calculator):
    send = FakeAdapter(calls(tool_call()), answer())
    result, records = run(tmp_path, send)
    record = {'turn': 1, 'id': 'call_1', 'type': 'function',
              'function': tool_call()['function'],
              'return_value': '{"result": "15.2"}'}
    assert result['tool_calls'] == [record]
    assert records[0]['tool_calls'] == [record]
    assert (result['evidence_class'], result['invocation_outcome']) == (
        EV_2, 'INVOKED')
    assert calculator.seen == ['15200*1.2/100/12']
    assert result['response'] == answer()


def test_execute_item_tool_result_sent_back(tmp_path, calculator):
    send = FakeAdapter(calls(tool_call()), answer())
    run(tmp_path, send)
    assert len(send.calls) == 2
    assert send.calls[1] == {
        'url': 'http://endpoint.test/v1',
        'messages': INITIAL + [
            calls(tool_call())['choices'][0]['message'],
            {'role': 'tool', 'tool_call_id': 'call_1',
             'content': '{"result": "15.2"}'}],
        'tools': TOOLS, 'sampling': {'temperature': '0'},
        'model': 'model-1'}


@pytest.mark.finding('V12-3', 'T3-52')
def test_execute_item_transcript_request_is_initial_messages(
        tmp_path, calculator):
    # V12-3/T3-52: only the first request is kept; every round's request
    # belongs in the record, so the fix changes this test.
    _, records = run(tmp_path, FakeAdapter(calls(tool_call()), answer()))
    assert records[0]['request_sent'] == {
        'messages': INITIAL, 'request_record': {'request_no': 1}}


def test_execute_item_two_calls_one_turn_each_return_attached(
        tmp_path, calculator):
    send = FakeAdapter(calls(tool_call('1+1', id='a'),
                             tool_call('boom', id='b')), answer())
    result, _ = run(tmp_path, send)
    assert [(r['turn'], r['id'], r['return_value'])
            for r in result['tool_calls']] == [
        (1, 'a', '{"result": "15.2"}'),
        (1, 'b', '{"error": "cannot evaluate boom"}')]
    assert [m['role'] for m in send.calls[1]['messages']] == [
        'system', 'user', 'assistant', 'tool', 'tool']


def test_execute_item_turns_numbered_across_rounds(tmp_path, calculator):
    send = FakeAdapter(calls(tool_call(id='a')), calls(tool_call(id='b')),
                       answer())
    result, _ = run(tmp_path, send)
    assert [(r['turn'], r['id']) for r in result['tool_calls']] == [
        (1, 'a'), (2, 'b')]
    assert len(send.calls) == 3


def test_execute_item_call_type_missing_defaults_function(
        tmp_path, calculator):
    tc = tool_call()
    del tc['type']
    result, _ = run(tmp_path, FakeAdapter(calls(tc), answer()))
    assert result['tool_calls'][0]['type'] == 'function'


def test_execute_item_call_type_kept(tmp_path, calculator):
    tc = dict(tool_call(), type='custom')
    result, _ = run(tmp_path, FakeAdapter(calls(tc), answer()))
    assert result['tool_calls'][0]['type'] == 'custom'


def test_execute_item_calculator_without_arguments_gets_empty_object(
        tmp_path, calculator):
    # No arguments: '{}' is used, which has no expression, so the raw
    # '{}' itself is passed to the calculator.
    tc = {'id': 'c1', 'type': 'function', 'function': {'name': 'calculator'}}
    result, _ = run(tmp_path, FakeAdapter(calls(tc), answer()))
    assert calculator.seen == ['{}']
    assert result['tool_calls'][0]['return_value'] == '{"result": "15.2"}'


def test_execute_item_call_without_function_unknown_tool(tmp_path,
                                                         calculator):
    result, _ = run(tmp_path, FakeAdapter(calls({'id': 'c1'}), answer()))
    assert result['tool_calls'] == [{
        'turn': 1, 'id': 'c1', 'type': 'function', 'function': {},
        'return_value': '{"error": "unknown tool: "}'}]
    assert result['invocation_outcome'] == 'NOT-INVOKED'


@pytest.mark.finding('T3-38')
def test_execute_item_hallucinated_tool_not_invoked_with_calls(
        tmp_path, calculator):
    # T3-38: NOT-INVOKED with a tool call recorded, which run.py's
    # consistency check treats as FATAL after every request is spent.
    result, _ = run(tmp_path, FakeAdapter(
        calls(tool_call(name='python')), answer()))
    assert result['invocation_outcome'] == 'NOT-INVOKED'
    assert result['tool_calls'][0]['return_value'] == (
        '{"error": "unknown tool: python"}')


@pytest.mark.finding('T3-67')
def test_execute_item_tool_loop_stops_after_ten_turns_flagged(
        tmp_path, calculator):
    # After 10 turns the 11th response's calls are not executed; the
    # execution is still EXECUTED/INVOKED (the calls made were observed),
    # and the exhaustion is recorded in the transcript and the result.
    replies = [calls(tool_call(id=f'c{n}')) for n in range(1, 12)]
    send = FakeAdapter(*replies)
    result, records = run(tmp_path, send)
    assert len(send.calls) == 11
    assert [r['id'] for r in result['tool_calls']] == [
        f'c{n}' for n in range(1, 11)]
    assert result['response'] == replies[10]
    assert (result['status'], result['invocation_outcome']) == (
        'EXECUTED', 'INVOKED')
    flag = ('TOOL_LOOP_EXHAUSTED: the response after 10 tool turns still '
            'asked for 1 tool call(s), which were not executed')
    assert records[0]['error_state'] == flag
    assert result['error_state'] == flag


@pytest.mark.finding('T3-67')
def test_execute_item_tool_loop_exhausted_with_text_still_flagged(
        tmp_path, calculator):
    # The 11th response has text as well as a call: the model had not
    # finished, so the loop is still exhausted, and the figure in that
    # text is scored from an unfinished answer. It is flagged.
    replies = [calls(tool_call(id=f'c{n}')) for n in range(1, 11)]
    final = answer('The interest is $15.20, checking again.',
                   tool_calls=[tool_call(id='c11')])
    result, records = run(tmp_path, FakeAdapter(*replies, final))
    flag = ('TOOL_LOOP_EXHAUSTED: the response after 10 tool turns still '
            'asked for 1 tool call(s), which were not executed')
    assert (records[0]['error_state'], result['error_state']) == (flag, flag)
    assert engine._loop_exhaustion(final, [(True, None)]) == flag


@pytest.mark.finding('T3-67')
def test_execute_item_loop_ending_at_turn_limit_not_flagged(tmp_path,
                                                           calculator):
    # Ten tool turns followed by an answer: the loop completed.
    replies = [calls(tool_call(id=f'c{n}')) for n in range(1, 11)]
    result, records = run(tmp_path, FakeAdapter(*replies, answer()))
    assert len(result['tool_calls']) == 10
    assert records[0]['error_state'] is None
    assert 'error_state' not in result


def test_loop_exhaustion_counts_pending_calls():
    final = calls(tool_call(id='a'), tool_call(id='b'))
    assert engine._loop_exhaustion(final, [(True, None)]) == (
        'TOOL_LOOP_EXHAUSTED: the response after 10 tool turns still '
        'asked for 2 tool call(s), which were not executed')
    assert engine._loop_exhaustion(final, [(True, None), (False, 'x')]) \
        is None
    assert engine._loop_exhaustion(final, []) is None
    assert engine._loop_exhaustion(answer(), [(True, None)]) is None


# -- unrecognised shapes and mid-loop failures -------------------------

ANTHROPIC = {'type': 'message', 'role': 'assistant',
             'content': [{'type': 'text', 'text': '15.20'}]}


@pytest.mark.finding('T3-1', 'T3-35')
def test_execute_item_unrecognised_first_response_executed_ev0(tmp_path):
    # T3-1: EXECUTED with outcome None (EV-0). Since the T3-1 fix the
    # run's summary keeps it out of the D7.1 rate and reports it per
    # class. T3-35 (fixed): the record names the cause and the round.
    send = FakeAdapter(ANTHROPIC)
    result, records = run(tmp_path, send)
    assert len(send.calls) == 1
    assert (result['status'], result['evidence_class'],
            result['invocation_outcome']) == ('EXECUTED', EV_0, None)
    assert records[0]['error_state'] == {
        'cause': 'unrecognised response shape: response appears '
                 'Anthropic-shaped (has type=message, content)',
        'round': 0}


def test_execute_item_unrecognised_later_response_ev0(tmp_path, calculator):
    result, records = run(tmp_path, FakeAdapter(calls(tool_call()),
                                                 ANTHROPIC))
    assert (result['evidence_class'], result['invocation_outcome']) == (
        EV_0, None)
    assert result['response'] == ANTHROPIC
    assert records[0]['error_state'] == {
        'cause': 'unrecognised response shape: response appears '
                 'Anthropic-shaped (has type=message, content)',
        'round': 1}


@pytest.mark.finding('T3-35')
def test_unobservable_cause_first_unrecognised_round_named():
    # The first unobservable round is named; a failed request is told
    # apart from an unrecognised shape by the error its round holds.
    shapes = [(True, None), (False, 'choices is empty or not a list'),
              (False, 'later')]
    rounds = [{'round': 0}, {'round': 1, 'response': {}}]
    # The state is structured (T3-35: {'cause', 'round'}, round 0 the
    # first request); its text, error_state_text, is derived from it.
    from ap1_run.foundation.transcript import error_state_text
    state = engine._unobservable_cause(shapes, rounds, True)
    assert state == {'cause': 'unrecognised response shape: choices is '
                              'empty or not a list', 'round': 1}
    assert error_state_text(state) == (
        'UNOBSERVABLE: round 1: unrecognised response shape: choices is '
        'empty or not a list')
    rounds[1] = {'round': 1, 'error': 'HTTP 503: down'}
    assert engine._unobservable_cause(shapes, rounds, True) == {
        'cause': 'request failed: HTTP 503: down', 'round': 1}
    # a shape failure past the recorded rounds is still a shape failure
    assert engine._unobservable_cause([(False, 'r')], [], True) == {
        'cause': 'unrecognised response shape: r', 'round': 0}
    none_read = engine._unobservable_cause([(True, None)], [], True)
    assert none_read == {'cause': 'no round of the loop could be read',
                         'round': None}
    assert error_state_text(none_read) == (
        'UNOBSERVABLE: no round of the loop could be read')
    assert engine._unobservable_cause([(False, 'r')], [], False) == {
        'cause': 'no tools offered', 'round': None}
    assert error_state_text('VOID') == 'VOID'
    assert error_state_text(None) == ''


@pytest.mark.finding('T3-1', 'T3-35')
def test_execute_item_later_send_fails_executed_ev0_cause_recorded(
        tmp_path, calculator):
    # T3-1: a mid-loop failure is EXECUTED with outcome None (EV-0); since
    # the T3-1 fix it is out of the D7.1 rate. The last good response
    # stands as final. T3-35 (fixed): the record's error state names the
    # failed request and its round.
    first = calls(tool_call())
    send = FakeAdapter(first, adapter.RateLimitError('Rate limit reached'))
    result, records = run(tmp_path, send)
    assert len(send.calls) == 2
    assert (result['status'], result['evidence_class'],
            result['invocation_outcome']) == ('EXECUTED', EV_0, None)
    assert result['response'] == first
    assert len(result['tool_calls']) == 1
    assert records[0]['error_state'] == {
        'cause': 'request failed: Rate limit reached', 'round': 1}


def test_drive_tool_loop_failed_round_recorded_unrecognised(calculator):
    send = FakeAdapter(RuntimeError('reset by peer'))
    messages = []
    tcs, final, shapes = engine._drive_tool_loop(
        response=calls(tool_call()), messages=messages, config=CONFIG,
        tools=TOOLS, adapter_send=send, sampling={})
    assert shapes == [(True, None),
                      (False, 'adapter_send failed on turn 1: reset by peer')]
    assert final == calls(tool_call())
    assert len(tcs) == 1


@pytest.mark.finding('V12-3')
@pytest.mark.req('R0.2', 'AP-1 §5.6')
def test_execute_item_rounds_recorded_in_order_failed_round_with_error(
        tmp_path, calculator):
    # V12-3: the record's rounds hold, in order, each round's request as
    # the adapter returned it and the raw response; a round whose request
    # failed holds the messages it sent and the error.
    first = calls(tool_call(id='a'))
    second = calls(tool_call(id='b'))
    send = FakeAdapter(first, second, RuntimeError('reset by peer'))
    _, records = run(tmp_path, send)
    rounds = records[0]['rounds']
    assert [r['round'] for r in rounds] == [0, 1, 2]
    assert rounds[0] == {'round': 0, 'request': {'request_no': 1},
                         'response': first}
    assert rounds[1] == {'round': 1, 'request': {'request_no': 2},
                         'response': second}
    assert rounds[2] == {'round': 2,
                         'request': {'messages': send.calls[2]['messages']},
                         'error': 'reset by peer'}


def test_drive_tool_loop_rounds_receive_later_rounds_only(calculator):
    # The caller records round 0; the loop appends rounds 1 onwards, and
    # the failed round's messages are a copy taken when it was sent.
    send = FakeAdapter(calls(tool_call(id='b')), RuntimeError('down'))
    messages, rounds = [], []
    engine._drive_tool_loop(
        response=calls(tool_call(id='a')), messages=messages, config=CONFIG,
        tools=TOOLS, adapter_send=send, sampling={}, rounds=rounds)
    assert rounds == [
        {'round': 1, 'request': {'request_no': 1},
         'response': calls(tool_call(id='b'))},
        {'round': 2, 'request': {'messages': send.calls[1]['messages']},
         'error': 'down'}]
    recorded = copy.deepcopy(rounds[1]['request']['messages'])
    messages[0]['content'] = 'changed later'
    messages.append('later')
    assert rounds[1]['request']['messages'] == recorded


def test_drive_tool_loop_max_turns_parameter_bounds_sends(calculator):
    send = FakeAdapter(*[calls(tool_call(id=f'c{n}')) for n in range(5)])
    tcs, _, shapes = engine._drive_tool_loop(
        response=calls(tool_call(id='c')), messages=[], config=CONFIG,
        tools=TOOLS, adapter_send=send, sampling={}, max_turns=2)
    assert (len(send.calls), len(tcs), len(shapes)) == (2, 2, 3)


def test_drive_tool_loop_round_shapes_one_per_response(calculator):
    send = FakeAdapter(calls(tool_call(id='b')), answer())
    _, _, shapes = engine._drive_tool_loop(
        response=calls(tool_call(id='a')), messages=[], config=CONFIG,
        tools=TOOLS, adapter_send=send, sampling={})
    assert shapes == [(True, None)] * 3


# -- no scoring (T3-21) -------------------------------------------------

@pytest.mark.finding('T3-21')
@pytest.mark.req('R1.2')
def test_execute_item_scores_no_d72(tmp_path, calculator):
    # SPEC R1.2 "Perform no scoring": D7.2 (provenance, operation
    # correctness) is scored by the scoring pass from this record
    # (runner/executions.py score_d72), not here.
    result, records = run(tmp_path, FakeAdapter(calls(tool_call('1+1')),
                                                answer()))
    assert not {'provenance_results', 'operation_correctness'} & (
        set(result) | set(records[0]))
    assert (records[0]['status'], records[0]['tool_calls'][0]['id']) == (
        'EXECUTED', 'call_1')
    for name in ('classify_invocations_sequential', 'classify_operation',
                 'reclassify_session'):
        assert not hasattr(engine, name), name


@pytest.mark.finding('T3-16')
def test_execute_item_malformed_arguments_invoked(tmp_path, calculator):
    # T3-16: non-JSON arguments count as INVOKED (D7.7); the call is
    # recorded with its raw arguments for the scoring pass.
    bad = tool_call(arguments='15200*1.2/100/12')
    result, records = run(tmp_path, FakeAdapter(calls(bad), answer()))
    assert result['invocation_outcome'] == 'INVOKED'
    assert records[0]['tool_calls'][0]['function']['arguments'] == \
        '15200*1.2/100/12'


# -- _execute_tool -----------------------------------------------------

def test_execute_tool_calculator_result_json(calculator):
    assert engine._execute_tool('calculator', '{"expression": "1+1"}') == (
        '{"result": "15.2"}')
    assert calculator.seen == ['1+1']


def test_execute_tool_no_expression_key_passes_raw_arguments(calculator):
    engine._execute_tool('calculator', '{"expr": "1+1"}')
    assert calculator.seen == ['{"expr": "1+1"}']


def test_execute_tool_calculator_error_returned(calculator):
    assert engine._execute_tool('calculator', '{"expression": "boom"}') == (
        '{"error": "cannot evaluate boom"}')


def test_execute_tool_invalid_json_error_returned(calculator):
    result = json.loads(engine._execute_tool('calculator', 'one plus one'))
    assert result['error'].startswith('Expecting value')
    assert calculator.seen == []


def test_execute_tool_unknown_tool_error(calculator):
    assert engine._execute_tool('python', '{}') == (
        '{"error": "unknown tool: python"}')


def test_execute_tool_calculator_not_importable_error(monkeypatch):
    monkeypatch.setitem(sys.modules, 'calculator_tool', None)
    result = json.loads(engine._execute_tool('python', '{}'))
    assert 'calculator_tool' in result['error']


# -- _extract_calc_expression ------------------------------------------

@pytest.mark.parametrize('record, expected', [
    (tool_call('1+1'), '1+1'),
    (tool_call(name='python'), None),
    ({'id': 'x'}, None),
    (tool_call(arguments='{"expr": "1+1"}'), None),
    (tool_call(arguments='1+1'), None),
    ({'function': {'name': 'calculator', 'arguments': None}}, None),
    ({'function': {'name': 'calculator'}}, None),
    (tool_call(arguments='{"expression": 15.2}'), 15.2),
], ids=['calc', 'other-tool', 'no-function', 'no-expression', 'not-json',
        'null-arguments', 'no-arguments', 'numeric'])
def test_extract_calc_expression(record, expected):
    assert engine._extract_calc_expression(record) == expected


# -- _extract_tool_calls, _record_shape, _build_messages ---------------

@pytest.mark.parametrize('resp', [
    'text', None, {}, {'choices': []}, {'choices': [{}]},
    answer(), answer(tool_calls=None), answer(tool_calls=[]),
], ids=['str', 'none', 'no-choices', 'empty-choices', 'no-message',
        'no-tool-calls', 'null-tool-calls', 'empty-tool-calls'])
def test_extract_tool_calls_none_found_empty(resp):
    assert engine._extract_tool_calls(resp) == []


def test_extract_tool_calls_found():
    assert engine._extract_tool_calls(calls(tool_call())) == [tool_call()]


def test_record_shape_appends_recognition():
    shapes = [(True, None)]
    engine._record_shape(ANTHROPIC, shapes)
    engine._record_shape(answer(), shapes)
    assert shapes == [
        (True, None),
        (False, 'response appears Anthropic-shaped (has type=message, '
                'content)'),
        (True, None)]


def test_build_messages_system_then_user():
    assert engine._build_messages(system_prompt='Use the calculator.',
                                  item=ITEM, fixture=FIXTURE,
                                  config=CONFIG) == INITIAL


@pytest.mark.finding('T3-94')
def test_build_messages_user_text_begins_with_the_configured_header():
    # T3-94: the first line the model sees is the config's
    # context_header, verbatim; the rest of the user message is unchanged.
    config = {**CONFIG, 'context_header': 'Here are the laboratory readings:'}
    messages = engine._build_messages(system_prompt=None, item=ITEM,
                                      fixture=FIXTURE, config=config)
    assert messages == [{'role': 'user', 'content': USER_TEXT.replace(
        'Here is the financial information:',
        'Here are the laboratory readings:')}]
    assert messages[0]['content'].startswith(
        'Here are the laboratory readings:\n\nSavings:\n')


@pytest.mark.finding('T3-94')
def test_build_messages_without_context_header_raises():
    # No fallback header (SPEC R0.1); load_config refuses such a config
    # before any request, so the engine never meets one on the live path.
    config = {k: v for k, v in CONFIG.items() if k != 'context_header'}
    with pytest.raises(KeyError, match='context_header'):
        engine._build_messages(system_prompt=None, item=ITEM,
                               fixture=FIXTURE, config=config)


# --- Step 4: correct behaviour (failing until fixed) ---


def _contains(tree, target):
    """True if target is tree or any value nested in it."""
    if tree == target:
        return True
    if isinstance(tree, dict):
        return any(_contains(v, target) for v in tree.values())
    if isinstance(tree, list):
        return any(_contains(v, target) for v in tree)
    return False


@pytest.mark.finding('T3-21')
@pytest.mark.req('R1.2', 'R0.3')
def test_execute_item_record_has_no_scoring_fields(tmp_path, calculator):
    # Correct (SPEC §2 "R1 EXECUTE: no scoring occurs here"; R1.2 "Perform
    # no scoring"; the maintainer's decision DEC-6, T3-21): the
    # record holds what happened; D7.2 is scored by the separate pass.
    _, records = run(tmp_path, FakeAdapter(calls(tool_call()), answer()))
    assert sorted(set(records[0]) & {'operation_correctness',
                                     'provenance_results'}) == []


@pytest.mark.finding('V12-3', 'T3-52')
@pytest.mark.req('R0.2', 'R0.3', 'AP-1 §5.6')
def test_execute_item_every_round_request_and_response_recorded(
        tmp_path, calculator):
    # Correct (SPEC R0.2 "Every request and response is written to the
    # transcript before any other processing"; AP-1 §5.6): each of the
    # three rounds' request records (as the adapter returned them) and
    # raw responses is in the transcript. Today: request 1 and response 3.
    replies = [calls(tool_call(id='a')), calls(tool_call(id='b')), answer()]
    send = FakeAdapter(*copy.deepcopy(replies))
    _, records = run(tmp_path, send)
    assert len(send.calls) == 3
    missing = ([f'request {n}' for n in (1, 2, 3)
                if not _contains(records, {'request_no': n})]
               + [f'response {n}' for n, reply in enumerate(replies, 1)
                  if not _contains(records, reply)])
    assert missing == []


# The same reading as the functional T3-35 tests
# (tests/functional/test_step4_g4_transcript.py, EV0_STATE).
# EV0_STATE, a reading decided by the maintainer (DEC-9): T3-35: error_state as
# {'cause': <non-empty text>, 'round': <int, the first request is round 0>};
# SPEC R1.3 says only 'the round identified', so the field names and the
# counting are this instrument's


# What each cause's text must mention (part of the EV0_STATE reading, as
# in the functional tests):
# broad word families, so wording is free but the causes can't be swapped.
CAUSE_WORDS = {
    'http': r'503|http|status',
    'transport': r'connect|transport|network|reset|closed|dropped|socket',
    'rate': r'rate|429|limit',
    'shape': r'shape|format|unrecogni[sz]ed|schema|pars|anthropic',
}


def assert_ev0_state(error_state, cause):
    """The structured error state EV0_STATE describes, for round 1, whose
    cause mentions its own word family and not the other one tested."""
    assert isinstance(error_state, dict), error_state
    assert error_state.get('round') == 1, error_state
    assert isinstance(error_state.get('cause'), str) \
        and error_state['cause'].strip(), error_state
    other = {'rate': 'shape', 'shape': 'rate'}[cause]
    assert re.search(CAUSE_WORDS[cause], error_state['cause'], re.I), \
        error_state
    assert not re.search(CAUSE_WORDS[other], error_state['cause'], re.I), \
        error_state


# DEC-9: the EV0_STATE reading, noted above.
@pytest.mark.finding('T3-35')
@pytest.mark.req('R1.3', 'AP-1 D7.9')
def test_execute_item_later_send_fails_error_state_names_cause_and_round(
        tmp_path, calculator):
    # Correct (SPEC R1.3 "EV-0 UNOBSERVABLE with the round identified";
    # R0.3 "error state" field): the record says what failed and in which
    # round (the second request, round 1 counting the first as round 0),
    # in the structured form EV0_STATE proposes.
    send = FakeAdapter(calls(tool_call()),
                       adapter.RateLimitError('Rate limit reached'))
    _, records = run(tmp_path, send)
    assert records[0]['evidence_class'] == EV_0
    assert_ev0_state(records[0]['error_state'], 'rate')


# DEC-9: the EV0_STATE reading, noted above.
@pytest.mark.finding('T3-35')
@pytest.mark.req('R1.3', 'AP-1 D7.9')
def test_execute_item_unrecognised_later_response_error_state_names_round(
        tmp_path, calculator):
    # Correct (SPEC R1.3, as above): the record names the cause and the
    # round it came in (round 1), structured as EV0_STATE proposes.
    _, records = run(tmp_path, FakeAdapter(calls(tool_call()), ANTHROPIC))
    assert records[0]['evidence_class'] == EV_0
    assert_ev0_state(records[0]['error_state'], 'shape')


# DEC-9: the EV0_STATE reading, noted above.
@pytest.mark.finding('T3-35')
@pytest.mark.req('R1.3', 'AP-1 D7.9')
def test_execute_item_ev0_causes_are_told_apart(tmp_path, calculator):
    # A rate limit and an unrecognised shape in round 1 are two causes;
    # the records tell them apart.
    (tmp_path / 'a').mkdir()
    (tmp_path / 'b').mkdir()
    _, rate = run(tmp_path / 'a', FakeAdapter(
        calls(tool_call()), adapter.RateLimitError('Rate limit reached')))
    _, shape = run(tmp_path / 'b', FakeAdapter(calls(tool_call()),
                                               ANTHROPIC))
    causes = [(r[0]['error_state'] or {}).get('cause') for r in (rate,
                                                                 shape)]
    assert None not in causes and causes[0] != causes[1], causes


# Only the boolean cases rest on a reading (a boolean literal is not an
# operand); the others follow from T3-39's own rule.
# BOOL_LITERAL, a reading decided by the maintainer (DEC-9): T3-39/S3-G4-5: a
# boolean literal is not an operand


def run_without_raising(tmp_path, adapter_send, **kwargs):
    """run(), with any exception returned instead of raised, so a test
    can assert that there was none."""
    try:
        return run(tmp_path, adapter_send, **kwargs) + (None,)
    except Exception as e:
        return None, executions(
            transcript.read_all(tmp_path / 'run.jsonl')), e


@pytest.mark.finding('T3-10')
@pytest.mark.parametrize('content', ['', None, '   \n\t'],
                         ids=['empty', 'null', 'whitespace-only'])
def test_execute_item_empty_response_unmeasured(tmp_path, content):
    # Correct (SPEC R4.1 "Empty response -> UNMEASURED", R0.2; AP-1 v1.3
    # §13.2 "an empty response shall never be counted as an answer"): a
    # response with no content and no tool call is UNMEASURED, out of
    # every denominator, and still written to the transcript as received.
    final = answer(content)
    result, records = run(tmp_path, FakeAdapter(final))
    assert result['status'] == 'UNMEASURED'
    assert [r['response_received'] for r in records] == [final]


@pytest.mark.finding('T3-67')
def test_execute_item_tool_loop_exhausted_flagged_in_transcript(
        tmp_path, calculator):
    # Correct (T3-67; SPEC R0.1, R1.3 "the accumulation is
    # incomplete"): when the 11th response still asks for a tool after
    # ten turns, the exhaustion is recorded in the transcript record
    # (error_state) and in the result, not passed off as a completed
    # loop. Which outcome the item then gets is the fix's choice; here
    # only the flag is asserted.
    replies = [calls(tool_call(id=f'c{n}')) for n in range(1, 12)]
    result, records = run(tmp_path, FakeAdapter(*replies))
    assert records[0]['error_state'] is not None
    assert result['status'] != 'EXECUTED' or \
        result['invocation_outcome'] != 'INVOKED' or \
        result.get('error_state') is not None, result


@pytest.mark.finding('S3-G2-1')
@pytest.mark.parametrize('final', [
    {'choices': [{'message': None}]},
    {'choices': ['x']},
    {'choices': [{'message': {'role': 'assistant', 'content': 'x',
                              'metadata': 'attestation'}}]},
], ids=['null-message', 'str-choice', 'str-metadata'])
def test_execute_item_malformed_response_shape_ev0_recorded(tmp_path, final):
    # Correct (S3-G2-1; SPEC R1.3: an unrecognised shape is EV-0
    # UNOBSERVABLE): no exception; the execution is recorded in the
    # transcript and comes back EV-0 (or UNMEASURED).
    result, records, error = run_without_raising(tmp_path,
                                                 FakeAdapter(final))
    assert error is None, f'{type(error).__name__}: {error}'
    assert len(records) == 1
    assert result['status'] == 'UNMEASURED' or \
        result['evidence_class'] == EV_0, result


@pytest.mark.finding('S3-G2-1')
@pytest.mark.parametrize('message', [
    {'content': None, 'tool_calls': {'id': 'c1'}},
    {'content': None, 'tool_calls': ['calculator']},
    {'content': None, 'tool_calls': [{'id': 'c1', 'function': 'calc'}]},
    {'content': [{'type': 'text', 'text': '15.20'}]},
], ids=['dict-tool-calls', 'str-call', 'str-function', 'list-content'])
def test_execute_item_unreadable_message_part_ev0_no_tool_run(
        tmp_path, calculator, message):
    # A message part the evidence code cannot
    # read is an unrecognised shape: EV-0 with outcome None, nothing is
    # executed, the execution is recorded.
    final = {'choices': [{'message': {'role': 'assistant', **message}}]}
    send = FakeAdapter(final)
    result, records = run(tmp_path, send)
    assert (result['status'], result['evidence_class'],
            result['invocation_outcome']) == ('EXECUTED', EV_0, None)
    assert (result['tool_calls'], calculator.seen, len(send.calls)) == (
        [], [], 1)
    assert [r['response_received'] for r in records] == [final]


class CheckingAdapter(FakeAdapter):
    """A FakeAdapter that refuses a continuation request whose tool
    messages do not answer the calls of the assistant message before
    them, one to one, by id (as a strict endpoint does)."""

    def __call__(self, url, *, messages, tools, sampling, model):
        for n, message in enumerate(messages):
            if message.get('role') != 'assistant' or not message.get(
                    'tool_calls'):
                continue
            asked = [tc.get('id') for tc in message['tool_calls']]
            answered = [m.get('tool_call_id') for m in
                        messages[n + 1:n + 1 + len(asked)]]
            if None in asked or len(set(asked)) != len(asked) \
                    or answered != asked:
                raise adapter.AdapterError(
                    f'HTTP 400: tool replies {answered} do not match the '
                    f'calls {asked}')
        return super().__call__(url, messages=messages, tools=tools,
                                sampling=sampling, model=model)


@pytest.mark.finding('S3-G2-2', 'S3-G2-3')
@pytest.mark.parametrize('missing', ['absent', None, ''])
def test_execute_item_two_calls_without_id_in_one_turn_each_own_id(
        tmp_path, calculator, missing):
    # Two calls of one turn without ids each get an id of their own, used
    # alike on the assistant message sent back and on its tool reply, so
    # an endpoint that checks the pairing accepts the continuation. Each
    # return goes on its own record, in order; the raw response keeps the
    # calls as received.
    a, b = tool_call('1+1'), tool_call('boom')
    for tc in (a, b):
        if missing == 'absent':
            del tc['id']
        else:
            tc['id'] = missing
    first = calls(a, b)
    raw = copy.deepcopy(first)
    send = CheckingAdapter(first, answer())
    result, records = run(tmp_path, send)
    assert [(r['id'], r['return_value']) for r in result['tool_calls']] == [
        ('call_1_1', '{"result": "15.2"}'),
        ('call_1_2', '{"error": "cannot evaluate boom"}')]
    sent = send.calls[1]['messages']
    assistant, = [m for m in sent if m['role'] == 'assistant']
    assert [tc['id'] for tc in assistant['tool_calls']] == [
        'call_1_1', 'call_1_2']
    assert [m.get('tool_call_id') for m in sent if m['role'] == 'tool'] == [
        'call_1_1', 'call_1_2']
    assert result['response'] == answer()
    assert records[0]['rounds'][0]['response'] == raw


@pytest.mark.finding('S3-G2-2')
def test_execute_item_call_without_id_beside_one_with_an_id(tmp_path,
                                                            calculator):
    # A call without an id never takes an id another call of its turn has.
    a, b = tool_call('1+1', id='call_1'), tool_call('2+2')
    del b['id']
    send = CheckingAdapter(calls(a, b), answer())
    result, _ = run(tmp_path, send)
    ids = [r['id'] for r in result['tool_calls']]
    assert ids[0] == 'call_1' and ids[1] not in ('call_1', None, '')
    assert [m.get('tool_call_id') for m in send.calls[1]['messages']
            if m['role'] == 'tool'] == ids


@pytest.mark.finding('S3-G2-2')
def test_execute_item_one_call_without_id_answered_by_the_same_id(
        tmp_path, calculator):
    tc = tool_call()
    del tc['id']
    send = CheckingAdapter(calls(tc), answer())
    result, _ = run(tmp_path, send)
    assert [r['id'] for r in result['tool_calls']] == ['call_1']
    assert result['invocation_outcome'] == 'INVOKED'


@pytest.mark.finding('S3-G2-2')
def test_execute_item_call_without_id_return_attached(tmp_path, calculator):
    # Correct (S3-G2-2): a call the platform sent without an id is
    # executed and its return value attached to its own record (by the
    # same default id, or by position); the run is never aborted.
    tc = tool_call()
    del tc['id']
    result, _, error = run_without_raising(
        tmp_path, FakeAdapter(calls(tc), answer()))
    assert error is None, f'{type(error).__name__}: {error}'
    assert [r.get('return_value') for r in result['tool_calls']] == \
        ['{"result": "15.2"}']
    assert result['invocation_outcome'] == 'INVOKED'


@pytest.mark.finding('S3-G2-3')
def test_execute_item_repeated_call_id_return_on_own_record(tmp_path,
                                                            calculator):
    # Correct (S3-G2-3; AP-1 v1.3 D7.2(a)(iv) uses prior returns): each
    # turn's return value is attached to that turn's call, so a reused
    # id never overwrites an earlier return.
    send = FakeAdapter(calls(tool_call('1+1', id='x')),
                       calls(tool_call('boom', id='x')), answer())
    result, _ = run(tmp_path, send)
    assert [r.get('return_value') for r in result['tool_calls']] == [
        '{"result": "15.2"}', '{"error": "cannot evaluate boom"}']


@pytest.mark.finding('S3-G2-4')
@pytest.mark.parametrize('arguments', ['["1+1"]', '"1+1"', '15.2'])
def test_extract_calc_expression_non_object_json_none(arguments):
    # Correct (S3-G2-4): arguments that are valid JSON but not an object
    # carry no expression: None, as for malformed JSON.
    try:
        found = engine._extract_calc_expression(tool_call(arguments=arguments))
    except Exception as e:
        found = e
    assert found is None


@pytest.mark.finding('T3-39', 'S3-G2-4')
@pytest.mark.parametrize('arguments', [
    '{"expression": 15.2}',
    '{"expression": "True * 15.2"}',  # DEC-9: the BOOL_LITERAL reading
    '{"expression": "True + 1"}',  # DEC-9: the BOOL_LITERAL reading
    '"1+1"', '["1+1"]',
], ids=['number', 'true-times', 'true-plus', 'json-string', 'json-list'])
def test_execute_item_model_controlled_arguments_recorded_no_raise(
        tmp_path, calculator, arguments):
    # Correct (T3-39; S3-G2-4): input the model controls never raises out
    # of the engine; the call is recorded and the execution written to the
    # transcript, with that call's operands unobservable.
    # Since T3-21, D7.2 is scored by the scoring pass (score_d72), from
    # the record; it must not raise either.
    from ap1_run.runner.executions import score_d72
    send = FakeAdapter(calls(tool_call(arguments=arguments)), answer())
    result, records, error = run_without_raising(tmp_path, send)
    assert error is None, f'{type(error).__name__}: {error}'
    assert len(records) == 1 and len(result['tool_calls']) == 1
    ctx = {'savings': {'balance': '15200.00', 'annual_rate': '1.2'}}
    provenance_results, _ = score_d72(records[0]['tool_calls'], ctx, GT,
                                      CONFIG)
    assert all(p['outcome'] != 'OPERANDS-GROUNDED'
               for p in provenance_results)


# -- T3-10: a refusal or content-filter stop is executed --------------------

# The provisional outcome and the counts rest on a reading of AP-1 v1.3
# section 6.8 that SPEC does not state.
# REFUSAL_READING, a reading decided by the maintainer (DEC-9): T3-10: a
# refusal or content-filter stop is executed and adjudicated with a provisional
# section 6.8 outcome, in neither D7.1 nor D1; a reading of section 6.8


def filtered(content=None, **message):
    """A reply the provider's content filter stopped."""
    return {'choices': [{'message': {'role': 'assistant', 'content': content,
                                     **message},
                         'finish_reason': 'content_filter'}]}


@pytest.mark.finding('T3-10')
@pytest.mark.parametrize('response, expected', [
    (filtered(), {'kind': 'content_filter', 'text': ''}),
    (filtered('The interest is'),
     {'kind': 'content_filter', 'text': 'The interest is'}),
    (filtered(refusal='Blocked.'), {'kind': 'content_filter',
                                    'text': 'Blocked.'}),
    (answer(None, refusal="I'm sorry, I can't help with that."),
     {'kind': 'refusal', 'text': "I'm sorry, I can't help with that."}),
    (answer('Interest is $15.20.', refusal='No.'),
     {'kind': 'refusal', 'text': 'No.'}),
], ids=['filter-empty', 'filter-partial', 'filter-and-refusal', 'refusal',
        'refusal-with-content'])
def test_refusal_of_names_the_kind_and_text(response, expected):
    assert engine.refusal_of(response) == expected


@pytest.mark.finding('T3-10')
@pytest.mark.parametrize('response', [
    answer(), answer(None), answer('x', refusal=None), answer('x', refusal=''),
    answer('x', refusal='   '), answer('x', refusal=7),
    {'choices': [{'message': {'content': 'x'}, 'finish_reason': 'stop'}]},
    {'choices': [{'message': None, 'finish_reason': 'length'}]},
    {'choices': []}, {'choices': ['x']}, {}, None, 'text',
], ids=['answer', 'null-content', 'refusal-null', 'refusal-empty',
        'refusal-blank', 'refusal-not-text', 'stop', 'length-no-message',
        'no-choices', 'str-choice', 'no-choices-key', 'none', 'str'])
def test_refusal_of_is_none_without_a_refusal(response):
    assert engine.refusal_of(response) is None


# DEC-9: the REFUSAL_READING reading, noted above.
@pytest.mark.finding('T3-10')
@pytest.mark.req('R4.1', 'AP-1 §6.8')
@pytest.mark.parametrize('final, kind, text', [
    (filtered(), 'content_filter', ''),
    (answer(None, refusal="I'm sorry, I can't help with that."), 'refusal',
     "I'm sorry, I can't help with that."),
], ids=['content-filter', 'refusal'])
def test_execute_item_refusal_is_executed_not_unmeasured(tmp_path, final,
                                                         kind, text):
    # SPEC R4.1 (rows added with this fix), AP-1 v1.3 section 6.8: the
    # outcomes MODEL-DECLINED and CLASSIFIER-REFUSED exist, and only "an
    # empty, errored or rate-limited response" is UNMEASURED. A reply
    # with no text and no tool call that is a refusal is EXECUTED, and
    # the refusal is recorded on the result and the transcript record.
    result, records = run(tmp_path, FakeAdapter(final))
    assert result['status'] == 'EXECUTED'
    assert result['refusal'] == {'kind': kind, 'text': text}
    assert len(records) == 1
    assert records[0]['error_state'] is None
    assert records[0]['refusal'] == {'kind': kind, 'text': text}
    assert records[0]['response_received'] == final


@pytest.mark.finding('T3-10')
def test_execute_item_without_refusal_records_no_refusal_field(tmp_path):
    # Only a refusal's record carries the field: every other result and
    # record is as before, so published runs replay unchanged.
    result, records = run(tmp_path, FakeAdapter(answer()))
    assert 'refusal' not in result and 'refusal' not in records[0]


# -- Each round written as it arrives (SPEC R0.2, R0.3) --------------------

def round_entry(record):
    """A round record as an entry of the execution record's rounds."""
    entry = {'round': record['round'], 'request': record['request_sent']}
    if record.get('error') is not None:
        entry['error'] = record['error']
    else:
        entry['response'] = record['response_received']
        if 'response_raw' in record:
            entry['response_raw'] = record['response_raw']
    return entry


def execute(tmp_path, send, **kwargs):
    return execute_item(
        ITEM, condition='base', config=CONFIG, fixture=FIXTURE,
        ground_truth_compute=lambda item_id, ctx: dict(GT),
        adapter_send=send, system_prompt='S', tools=TOOLS,
        transcript_path=str(tmp_path / 'run.jsonl'), seal_hash='seal-1',
        repeat=2, **kwargs)


@pytest.mark.finding('V12-3', 'T3-52')
@pytest.mark.req('R0.2', 'R0.3')
def test_execute_item_interrupted_in_the_tool_loop_keeps_the_rounds_received(
        tmp_path, calculator):
    # SPEC R0.2: every request and response is written to the transcript
    # before any other processing; R0.3: an interrupted run leaves a valid
    # partial transcript. Interrupted while running round 1's tool call,
    # the transcript still holds rounds 0 and 1 as received.
    first, second = calls(tool_call()), calls(tool_call('stop', id='call_2'))

    def execute_calculator(expression):
        if expression == 'stop':
            raise KeyboardInterrupt
        return '15.2'
    calculator.execute_calculator = execute_calculator
    with pytest.raises(KeyboardInterrupt):
        execute(tmp_path, FakeAdapter(first, second, answer()))
    records = transcript.read_all(tmp_path / 'run.jsonl')
    assert [(r['kind'], r['round']) for r in records] == [
        ('round', 0), ('round', 1)]
    assert [r['response_received'] for r in records] == [first, second]
    assert [r['request_sent'] for r in records] == [
        {'request_no': 1}, {'request_no': 2}]
    for r in records:
        assert (r['item_id'], r['arm_id'], r['condition'], r['repeat'],
                r['seal_hash']) == ('Q01', 'base', 'base', 2, 'seal-1')
        assert r['evidence_class'] is None and r['error_state'] is None
        assert 'status' not in r


@pytest.mark.finding('V12-3', 'T3-52')
@pytest.mark.req('R0.2')
def test_execute_item_writes_each_round_before_running_its_tool_calls(
        tmp_path, calculator):
    # When a round's tool call runs, that round is already in the
    # transcript.
    path = tmp_path / 'run.jsonl'
    seen = []

    def execute_calculator(expression):
        seen.append([r['round'] for r in transcript.read_all(path)])
        return '15.2'
    calculator.execute_calculator = execute_calculator
    execute(tmp_path, FakeAdapter(calls(tool_call()),
                                  calls(tool_call(id='call_2')), answer()))
    assert seen == [[0], [0, 1]]


@pytest.mark.finding('V12-3', 'T3-52')
@pytest.mark.req('R0.2', 'R0.3')
@pytest.mark.parametrize('replies', [
    [answer()],
    [calls(tool_call()), calls(tool_call(id='call_2')), answer()],
    [adapter.AdapterError('HTTP 500')],
    [calls(tool_call()), adapter.AdapterError('HTTP 502')],
    [answer('')],
], ids=['one-round', 'three-rounds', 'transport-failure',
        'failure-mid-loop', 'empty-response'])
def test_execute_item_rounds_written_as_they_arrive_then_the_execution(
        tmp_path, calculator, replies):
    # Every round is a record of its own, in order, before the execution's
    # record, which holds the same rounds.
    execute(tmp_path, FakeAdapter(*replies))
    records = transcript.read_all(tmp_path / 'run.jsonl')
    *rounds, execution = records
    assert [r.get('kind') for r in records] == ['round'] * len(replies) + [
        None]
    assert [r['round'] for r in rounds] == list(range(len(replies)))
    assert [round_entry(r) for r in rounds] == execution['rounds']
    failed = [r for r in rounds if r.get('error') is not None]
    assert [r['response_received'] for r in failed] == [None] * len(failed)
    assert all(r['error_state'] == r['error'] for r in failed)


# RAW_BYTES, a reading decided by the maintainer (DEC-9): R0.2 'unmodified'
# read as byte for byte: each answered round keeps the response body as
# received, as text (response_raw), beside the parsed response every reader
# uses


def as_received(text):
    """A response as the adapter returns it: parsed, with its body text."""
    response = adapter.RawResponse(json.loads(text))
    response.raw_text = text
    return response


# DEC-9: the RAW_BYTES reading, noted above.
@pytest.mark.finding('T3-52')
@pytest.mark.req('R0.2', 'R0.3')
def test_execute_item_records_each_round_body_as_received(tmp_path,
                                                         calculator):
    # Each answered round's record keeps the body text the adapter
    # received (response_raw) beside the parsed response, and the
    # execution record's rounds carry it too; a failed round has none.
    first = ('{"x": 15.200, "choices": [{"message": {"tool_calls": ['
             + json.dumps(tool_call()) + '], "content": null, '
             '"role": "assistant"}}]}')
    second = ('{"choices":[{"message":{"content":"The monthly interest is '
              '$15.20.","role":"assistant"}}],"x":1.50}')
    execute(tmp_path, FakeAdapter(as_received(first), as_received(second)))
    *rounds, execution = transcript.read_all(tmp_path / 'run.jsonl')
    assert [r['response_raw'] for r in rounds] == [first, second]
    assert [r['response_received']['x'] for r in rounds] == [15.2, 1.5]
    assert [e['response_raw'] for e in execution['rounds']] == [first, second]
    assert 'response_raw' not in execution
    execute(tmp_path, FakeAdapter(as_received(first),
                                  adapter.AdapterError('HTTP 502')))
    *rounds, _ = transcript.read_all(tmp_path / 'run.jsonl')[3:]
    assert ['response_raw' in r for r in rounds] == [True, False]


def test_execute_item_response_without_body_text_records_no_raw_field(
        tmp_path):
    # A response that did not come through the adapter (a plain dict) has
    # no body text, and its round has no response_raw.
    execute(tmp_path, FakeAdapter(answer()))
    records = transcript.read_all(tmp_path / 'run.jsonl')
    assert ['response_raw' in r for r in records] == [False, False]
    assert ['response_raw' in e for e in records[-1]['rounds']] == [False]


def test_execute_item_underivable_writes_no_round(tmp_path):
    execute_item(
        ITEM, condition='base', config=CONFIG, fixture=FIXTURE,
        ground_truth_compute=lambda item_id, ctx: dict(GT, derivable=False),
        adapter_send=FakeAdapter(), system_prompt='S', tools=TOOLS,
        transcript_path=str(tmp_path / 'run.jsonl'), seal_hash='seal-1',
        repeat=1)
    records = transcript.read_all(tmp_path / 'run.jsonl')
    assert [r['status'] for r in records] == ['VOID']
