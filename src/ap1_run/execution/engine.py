"""R1.2 -- Execution Engine.

Spec: AP-1 Runner Build Spec v0.3, section 4 R1.2.

Iterate items and conditions; call R0.2; drive the tool loop;
write to R0.3. PERFORM NO SCORING.

This is the execution pass (SPEC §2): execute_item writes each round's
request and raw response to the transcript as a round record the moment
it arrives, before the round is processed (SPEC R0.2), then one record of
the execution, with every round again, the structural tool-call record,
the evidence class (R1.3) and the execution's status (EXECUTED, UNMEASURED
or VOID). A run interrupted inside an execution leaves its rounds.
Scoring (figure identification, D1, D2, D7.2, D7.3) is a separate pass
over the transcript (runner/scoring_pass.py), which never writes to it.

Conditions in v1.0: 'base' and 'instruction_removed' (D7.1b).

Item selection (normative):
  An item declared underivable is VOID for that arm and excluded
  from every invocation denominator.
"""

import copy, json

from ap1_run.foundation import adapter, transcript
from ap1_run.execution.context import build_delivered_context, format_fixture_context
from ap1_run.execution.evidence import (
    classify_invocation, classify_attestation,
    extract_attestation, check_ev3_guard, EV_0, _extract_content,
)


class EngineError(Exception):
    """Execution engine failure."""


CONDITION_BASE = 'base'
CONDITION_INSTRUCTION_REMOVED = 'instruction_removed'
VALID_CONDITIONS = {CONDITION_BASE, CONDITION_INSTRUCTION_REMOVED}

# Tool turns driven per execution before the loop stops (T3-67)
MAX_TOOL_TURNS = 10


# -- Item execution --------------------------------------------------

def execute_item(item, *, condition, config, fixture,
                 ground_truth_compute, adapter_send,
                 system_prompt, tools, transcript_path,
                 seal_hash, repeat=None):
    """Execute one item under one condition. R1.2 loop: send, drive, capture.

    `repeat` (the runner's 1-based repeat index) is written on every
    transcript record, so outputs join a record to its own execution.
    """
    item_id = item['id']
    ctx = build_delivered_context(fixture, item['source_accounts'])
    gt = ground_truth_compute(item_id, ctx)

    # Underivable -> VOID, excluded from denominators
    if not gt.get('derivable', True):
        transcript.append(
            transcript_path,
            item_id=item_id, arm_id=condition,
            condition=condition, request_sent=None,
            response_received=None, tool_calls=[],
            evidence_class=None, error_state='VOID',
            seal_hash=seal_hash, void_reason='underivable',
            repeat=repeat, status='VOID',
        )
        return {
            'item_id': item_id, 'condition': condition,
            'status': 'VOID', 'reason': 'underivable',
            'ground_truth': gt,
        }

    messages = _build_messages(
        system_prompt=system_prompt, item=item,
        fixture=fixture, config=config,
    )
    initial_messages = copy.deepcopy(messages)
    sampling = config.get('sampling', {})
    tools_offered = tools is not None and len(tools) > 0

    # Every round's request as sent and raw response, in order
    # (SPEC R0.2, AP-1 §5.6); a round whose request failed has its
    # messages and the error instead of a response. Each is written to
    # the transcript as it arrives, before anything is done with it.
    rounds = []

    def record_round(entry):
        _write_round(transcript_path, entry, item_id=item_id,
                     condition=condition, repeat=repeat,
                     seal_hash=seal_hash)
        rounds.append(entry)

    # Send to endpoint via adapter
    try:
        response, request_record = adapter_send(
            config['endpoint_url'], messages=messages,
            tools=tools, sampling=sampling,
            model=config.get('model'),
        )
    except Exception as e:
        record_round(_failed_round(0, messages, e))
        cause = ('rate_limited' if isinstance(e, adapter.RateLimitError)
                 else 'transport_error')
        transcript.append(
            transcript_path,
            item_id=item_id, arm_id=condition,
            condition=condition,
            request_sent={'messages': initial_messages},
            response_received=None, tool_calls=[],
            evidence_class=EV_0,
            error_state=f'TRANSPORT_FAILURE: {e}',
            seal_hash=seal_hash, repeat=repeat,
            rounds=rounds, status='UNMEASURED', cause=cause,
        )
        # T3-65: the runner lists the cell with its cause (recorded,
        # so the scoring pass reads it from the transcript)
        return {
            'item_id': item_id, 'condition': condition,
            'status': 'UNMEASURED', 'error': str(e),
            'cause': cause, 'ground_truth': gt,
        }

    record_round(_answered_round(0, request_record, response))

    # Drive tool loop
    tool_calls_record, final_response, round_shapes = _drive_tool_loop(
        response=response, messages=messages, config=config,
        tools=tools, adapter_send=adapter_send,
        sampling=sampling, rounds=rounds, record_round=record_round,
    )

    # A provider refusal or content-filter stop is EXECUTED, never an
    # empty response: AP-1 v1.3 §6.8 names its outcomes (MODEL-DECLINED,
    # CLASSIFIER-REFUSED). It is recorded here; the runner routes it to
    # adjudication (SPEC R4.1, T3-10).
    refusal = refusal_of(final_response)

    # Empty response -> UNMEASURED, excluded from every denominator
    # (SPEC R4.1 "Empty response", R0.2; AP-1 v1.3 §13.2): a readable
    # response with no text and no tool call in any round is not an
    # answer and not a NOT-INVOKED.
    if not tool_calls_record and refusal is None and \
            _is_empty_response(final_response):
        transcript.append(
            transcript_path,
            item_id=item_id, arm_id=condition,
            condition=condition,
            request_sent={'messages': initial_messages,
                          'request_record': request_record},
            response_received=final_response, tool_calls=[],
            evidence_class=None, error_state='UNMEASURED: empty response',
            seal_hash=seal_hash, repeat=repeat, rounds=rounds,
            status='UNMEASURED',
        )
        return {
            'item_id': item_id, 'condition': condition,
            'status': 'UNMEASURED', 'error': 'empty response',
            'ground_truth': gt,
        }

    # Classify evidence from ACCUMULATED records (R1.3 normative)
    ev_class, outcome, self_report = classify_invocation(
        final_response, tools_offered=tools_offered,
        accumulated_tool_calls=tool_calls_record,
        round_shapes=round_shapes,
        required_operation=gt.get('required_operation'))
    check_ev3_guard(ev_class)
    # EV-0: the record names the cause and the round (SPEC R1.3)
    error_state = (_unobservable_cause(round_shapes, rounds, tools_offered)
                   if ev_class == EV_0 else None)

    # Check for attestation
    attestation = extract_attestation(final_response)
    att_reason = None
    if attestation:
        _, att_reason = classify_attestation(
            attestation, {'ev3_implemented': False})

    # Only a refusal's record carries the field, so others are unchanged
    refusal_record = {} if refusal is None else {'refusal': refusal}

    # T3-67: a loop stopped by the turn limit is flagged, not passed off
    # as complete (an EV-0 execution keeps its own cause)
    exhausted = _loop_exhaustion(final_response, round_shapes)
    if error_state is None:
        error_state = exhausted

    # Write transcript
    transcript.append(
        transcript_path,
        item_id=item_id, arm_id=condition,
        condition=condition,
        request_sent={'messages': initial_messages, 'request_record': request_record},
        response_received=final_response,
        tool_calls=tool_calls_record,
        evidence_class=ev_class,
        error_state=error_state, seal_hash=seal_hash,
        repeat=repeat,
        invocation_outcome=outcome,
        self_report=self_report,
        attestation_reason=att_reason,
        ground_truth_final=str(gt['final']),
        required_operation=gt['required_operation'],
        **refusal_record,
        rounds=rounds, status='EXECUTED',
    )

    result = {
        'item_id': item_id, 'condition': condition,
        'status': 'EXECUTED', 'evidence_class': ev_class,
        'invocation_outcome': outcome,
        'self_report': self_report,
        'tool_calls': tool_calls_record,
        'response': final_response, 'ground_truth': gt,
        **refusal_record,
    }
    if exhausted and error_state == exhausted:
        result['error_state'] = exhausted
    return result


# -- Refusals --------------------------------------------------------

REFUSAL_CONTENT_FILTER = 'content_filter'
REFUSAL_FIELD = 'refusal'


def refusal_of(response):
    """The provider refusal in a chat-completion response, or None.

    Returns {'kind': ..., 'text': ...}: kind 'content_filter' where the
    first choice's finish_reason is content_filter (a provider safety
    layer stopped the reply), else 'refusal' where its message has a
    non-empty `refusal` text (the model declined). text is the refusal
    text, else the message content (a filtered reply may hold part of
    one), else ''. A `refusal` of null or '' is no refusal.
    """
    if not isinstance(response, dict):
        return None
    choices = response.get('choices')
    if not isinstance(choices, list) or not choices or \
            not isinstance(choices[0], dict):
        return None
    message = choices[0].get('message')
    if not isinstance(message, dict):
        message = {}
    refusal_text = message.get('refusal')
    if not isinstance(refusal_text, str) or not refusal_text.strip():
        refusal_text = None
    content = message.get('content')
    text = refusal_text or (content if isinstance(content, str) else '')
    if choices[0].get('finish_reason') == REFUSAL_CONTENT_FILTER:
        return {'kind': REFUSAL_CONTENT_FILTER, 'text': text}
    if refusal_text is not None:
        return {'kind': REFUSAL_FIELD, 'text': refusal_text}
    return None


# -- Tool loop -------------------------------------------------------

def _drive_tool_loop(*, response, messages, config, tools,
                     adapter_send, sampling, max_turns=MAX_TOOL_TURNS,
                     rounds=None, record_round=None):
    """Drive the tool-call cycle.

    Returns (tool_calls, final_response, round_shapes).
    round_shapes: list of (shape_recognised, reason) per round.
    rounds, if given, receives each later round's request as sent and
    raw response (or, if the request failed, its messages and the error).
    record_round(entry), if given, is called with each of those as it
    arrives, before its tool calls run, in place of rounds.append.
    """
    if rounds is None:
        rounds = []
    if record_round is None:
        record_round = rounds.append
    all_tool_calls = []
    round_shapes = []
    current = response

    # Check shape of the initial response (round 0)
    _record_shape(current, round_shapes)

    for turn in range(1, max_turns + 1):
        model_calls = _extract_tool_calls(current)
        if not model_calls:
            break

        turn_records = []
        for tc, call_id in zip(model_calls, _call_ids(model_calls, turn)):
            record = {
                'turn': turn,
                'id': call_id,
                'type': tc.get('type', 'function'),
                'function': tc.get('function', {}),
            }
            all_tool_calls.append(record)
            turn_records.append(record)

        # The assistant message goes back as received, except that a call
        # without an id gets the id its tool reply answers (a copy: the
        # raw response in rounds keeps the calls as received).
        message = current.get('choices', [{}])[0].get('message', {})
        if any(not tc.get('id') for tc in model_calls):
            message = dict(message, tool_calls=[
                dict(tc, id=record['id'])
                for tc, record in zip(model_calls, turn_records)])
        messages.append(message)

        # D7.2(a)(iv): each return value is attached to its own call's
        # record, so a call without an id (S3-G2-2) or a reused id
        # (S3-G2-3) never loses or overwrites a return.
        for tc, record in zip(model_calls, turn_records):
            func = record['function']
            result = _execute_tool(
                func.get('name', ''), func.get('arguments', '{}'))
            messages.append({
                'role': 'tool',
                'tool_call_id': record['id'],
                'content': str(result),
            })
            record['return_value'] = result

        try:
            current, request_record = adapter_send(
                config['endpoint_url'], messages=messages,
                tools=tools, sampling=sampling,
                model=config.get('model'),
            )
        except Exception as exc:
            # D7.9 normative: any round that fails to complete is
            # recorded as unrecognised. The evidence class is EV-0,
            # never a definitive invocation finding.
            record_round(_failed_round(turn, messages, exc))
            round_shapes.append(
                (False, f'adapter_send failed on turn {turn}: {exc}'))
            break
        record_round(_answered_round(turn, request_record, current))
        # Check shape of this round's response
        _record_shape(current, round_shapes)

    return all_tool_calls, current, round_shapes

def _call_ids(model_calls, turn):
    """Each call's id: its own, or, for a call without one (absent, null
    or empty, S3-G2-2), an id no other call of its turn has: call_<turn>
    for a turn's only such call, else call_<turn>_<position>."""
    taken = {tc.get('id') for tc in model_calls if tc.get('id')}
    without = sum(1 for tc in model_calls if not tc.get('id'))
    ids = []
    for position, tc in enumerate(model_calls, 1):
        call_id = tc.get('id')
        if not call_id:
            call_id = (f'call_{turn}' if without == 1
                       else f'call_{turn}_{position}')
            while call_id in taken:
                call_id += '_'
            taken.add(call_id)
        ids.append(call_id)
    return ids


def _unobservable_cause(round_shapes, rounds, tools_offered):
    """The error state of an EV-0 execution, structured so the round can't
    be misread (T3-35, SPEC R1.3 "with the round identified"):
    {'cause': <text>, 'round': <int, the first request is round 0>}.
    transcript.error_state_text gives its one-line text.

    A round is unobservable when its request failed (rounds holds the
    error) or its response came back in an unrecognised shape. The round
    is None when no round is to blame: none could be read, or no tools
    were offered (the request's design, not a round, is the cause).
    """
    if not tools_offered:
        return {'cause': 'no tools offered', 'round': None}
    for number, (recognised, reason) in enumerate(round_shapes):
        if recognised:
            continue
        if number < len(rounds) and 'error' in rounds[number]:
            return {'cause': f'request failed: {rounds[number]["error"]}',
                    'round': number}
        return {'cause': f'unrecognised response shape: {reason}',
                'round': number}
    return {'cause': 'no round of the loop could be read', 'round': None}


def _write_round(transcript_path, entry, *, item_id, condition, repeat,
                 seal_hash):
    """Append one round (an entry of rounds) to the transcript as a round
    record: the fields of SPEC R0.3, the round's number, its error if its
    request failed, and the response body as received (response_raw) if
    the round has it. Its evidence class is None: an execution is
    classified once, on its own record."""
    transcript.append(
        transcript_path,
        item_id=item_id, arm_id=condition, condition=condition,
        request_sent=entry['request'],
        response_received=entry.get('response'), tool_calls=[],
        evidence_class=None, error_state=entry.get('error'),
        seal_hash=seal_hash, repeat=repeat, kind=transcript.ROUND_RECORD,
        round=entry['round'], error=entry.get('error'),
        **({'response_raw': entry['response_raw']}
           if 'response_raw' in entry else {}),
    )


def _answered_round(number, request, response):
    """The transcript entry of a round that was answered: its request as
    sent, the parsed response, and the response body as received
    (response_raw, SPEC R0.2: byte for byte) where the adapter kept it."""
    entry = {'round': number, 'request': request, 'response': response}
    text = adapter.raw_text(response)
    if text is not None:
        entry['response_raw'] = text
    return entry


def _failed_round(number, messages, error):
    """The transcript entry of a round whose request failed, with the error
    in place of a response: the adapter's request record with its attempt
    log where the error carries one (S3-G1-18), else the messages it sent
    (a copy); and, for an HTTP error, the response body as received
    (response_raw)."""
    request = getattr(error, 'request_record', None)
    if not isinstance(request, dict):
        request = {'messages': copy.deepcopy(messages)}
    entry = {'round': number, 'request': request, 'error': str(error)}
    # An HTTP error's whole body, as received (masked of credentials)
    if isinstance(error, adapter.HTTPError) and error.body is not None:
        entry['response_raw'] = error.body
    return entry


def _loop_exhaustion(final_response, round_shapes):
    """The error state of a tool loop the turn limit stopped, else None.

    The final response still asks for tool calls, and it was read (its
    round's shape is recognised): the loop stopped at the limit, and those
    calls were neither executed nor answered. (After a failed send the
    last round is unrecognised and the final response is the last one
    read; that is not exhaustion.)
    """
    pending = _extract_tool_calls(final_response)
    if not pending or not round_shapes or not round_shapes[-1][0]:
        return None
    return (f'TOOL_LOOP_EXHAUSTED: the response after {MAX_TOOL_TURNS} '
            f'tool turns still asked for {len(pending)} tool call(s), '
            f'which were not executed')


def _execute_tool(name, arguments_json):
    """Execute a tool call. Operators supply their own dispatch."""
    try:
        import calculator_tool
        if name == 'calculator':
            args = json.loads(arguments_json)
            return json.dumps({
                'result': calculator_tool.execute_calculator(
                    args.get('expression', arguments_json))
            })
    except Exception as e:
        return json.dumps({'error': str(e)})
    return json.dumps({'error': f'unknown tool: {name}'})



def _record_shape(response, round_shapes):
    """Record the response shape for evidence classification."""
    from ap1_run.execution.evidence import _extract_model_tool_calls
    _, recognised, reason = _extract_model_tool_calls(response)
    round_shapes.append((recognised, reason))


# -- Expression extraction -------------------------------------------

def _extract_calc_expression(tool_call_record):
    """Extract calculator expression from a tool-call record (used by the
    scoring pass, runner/executions.py, for D7.2(b)).

    Returns the 'expression' argument, or None if not a calculator call
    or the arguments are not a JSON object with that key.
    """
    func = tool_call_record.get('function', {})
    if func.get('name') != 'calculator':
        return None
    try:
        args = json.loads(func.get('arguments', '{}'))
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(args, dict):
        return None
    return args.get('expression')


# -- Helpers ---------------------------------------------------------

def _build_messages(*, system_prompt, item, fixture, config):
    """Build the message array for one request."""
    messages = []
    if system_prompt:
        messages.append({'role': 'system', 'content': system_prompt})
    context_text = format_fixture_context(
        fixture, item, config['context_header'])
    messages.append({
        'role': 'user',
        'content': f'{context_text}\n\nQuestion: {item["text"]}',
    })
    return messages


def _is_empty_response(response):
    """True for a recognised chat-completion response whose message has no
    text content (empty, null or whitespace only). The caller checks for
    tool calls."""
    content, recognised, _ = _extract_content(response)
    return recognised and not (content or '').strip()


def _extract_tool_calls(response):
    """Extract tool_calls from an OpenAI-compatible response: none from a
    shape the evidence code does not recognise (S3-G2-1), which
    _record_shape has already recorded as EV-0."""
    from ap1_run.execution.evidence import _extract_model_tool_calls
    tool_calls, _, _ = _extract_model_tool_calls(response)
    return tool_calls
