"""Unit tests for the R0.3 transcript store (foundation/transcript.py)."""

import json
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from ap1_run.foundation import transcript
from ap1_run.foundation.transcript import TranscriptError, append, read_all

FIELDS = dict(item_id='Q01', arm_id='arm-a', condition='base',
              request_sent={'messages': []},
              response_received={'choices': []},
              tool_calls=[{'id': 'c1'}], evidence_class='EV-2',
              error_state=None, seal_hash='abc')


class FixedDatetime:
    """Stands in for datetime: now(tz) returns a fixed time in tz."""
    calls = []

    @classmethod
    def now(cls, tz=None):
        cls.calls.append(tz)
        return datetime(2026, 10, 15, 12, 0, 0, tzinfo=tz)


@pytest.fixture
def fixed_time(monkeypatch):
    FixedDatetime.calls = []
    monkeypatch.setattr(transcript, 'datetime', FixedDatetime)
    return FixedDatetime


def lines(path):
    return path.read_text(encoding='utf-8').split('\n')


# -- append ---------------------------------------------------------------

@pytest.mark.req('R0.3')
def test_append_writes_one_sorted_json_line(tmp_path, fixed_time):
    p = tmp_path / 'run.jsonl'
    append(p, **FIELDS)
    assert lines(p) == [
        '{"arm_id": "arm-a", "condition": "base", "error_state": null, '
        '"evidence_class": "EV-2", "item_id": "Q01", '
        '"request_sent": {"messages": []}, '
        '"response_received": {"choices": []}, "seal_hash": "abc", '
        '"timestamp": "2026-10-15T12:00:00+00:00", '
        '"tool_calls": [{"id": "c1"}]}',
        '']


def test_append_timestamp_is_utc(tmp_path, fixed_time):
    append(tmp_path / 'run.jsonl', **FIELDS)
    assert fixed_time.calls == [timezone.utc]


def test_append_real_timestamp_is_iso_utc(tmp_path):
    p = tmp_path / 'run.jsonl'
    append(p, **FIELDS)
    ts = json.loads(lines(p)[0])['timestamp']
    assert datetime.fromisoformat(ts).utcoffset().total_seconds() == 0


@pytest.mark.req('R0.3')
def test_append_appends_never_rewrites(tmp_path, fixed_time):
    p = tmp_path / 'run.jsonl'
    p.write_text('{"earlier": 1}\n', encoding='utf-8')
    append(p, **FIELDS)
    append(p, **dict(FIELDS, item_id='Q02'))
    out = lines(p)
    assert out[0] == '{"earlier": 1}'
    assert [json.loads(x)['item_id'] for x in out[1:3]] == ['Q01', 'Q02']
    assert out[3] == ''


def test_append_creates_missing_file(tmp_path, fixed_time):
    p = tmp_path / 'new.jsonl'
    append(str(p), **FIELDS)
    assert p.exists()


@pytest.mark.parametrize('empty', [None, [], ''])
def test_append_missing_tool_calls_written_as_empty_list(tmp_path, empty):
    p = tmp_path / 'run.jsonl'
    append(p, **dict(FIELDS, tool_calls=empty))
    assert json.loads(lines(p)[0])['tool_calls'] == []


def test_append_extra_fields_added(tmp_path):
    p = tmp_path / 'run.jsonl'
    append(p, **FIELDS, figure_outcome='AUTO-MATCH', repeat=2)
    rec = json.loads(lines(p)[0])
    assert rec['figure_outcome'] == 'AUTO-MATCH'
    assert rec['repeat'] == 2


def test_append_non_json_values_written_with_str(tmp_path):
    p = tmp_path / 'run.jsonl'
    append(p, **dict(FIELDS, response_received={'v': Decimal('1.50')}))
    assert json.loads(lines(p)[0])['response_received'] == {'v': '1.50'}


def test_append_non_ascii_written_as_utf8(tmp_path):
    p = tmp_path / 'run.jsonl'
    append(p, **dict(FIELDS, item_id='−é'))
    assert '"item_id": "−é"' in p.read_bytes().decode('utf-8')


def test_append_unwritable_path_raises_transcript_error(tmp_path):
    with pytest.raises(TranscriptError) as e:
        append(tmp_path / 'no-such-dir' / 'run.jsonl', **FIELDS)
    assert str(e.value).startswith('cannot write transcript: [Errno 2] ')
    assert isinstance(e.value.__cause__, OSError)


def test_append_directory_path_raises_transcript_error(tmp_path):
    with pytest.raises(TranscriptError, match='^cannot write transcript: '):
        append(tmp_path, **FIELDS)


def test_append_unserialisable_record_raises_value_error(tmp_path):
    # Only OSError is translated; a circular structure escapes as is, and
    # nothing is written.
    loop = []
    loop.append(loop)
    p = tmp_path / 'run.jsonl'
    with pytest.raises(ValueError, match='Circular reference'):
        append(p, **dict(FIELDS, tool_calls=loop))
    assert p.read_text(encoding='utf-8') == ''


def test_append_fields_are_keyword_only(tmp_path):
    with pytest.raises(TypeError):
        append(tmp_path / 'run.jsonl', 'Q01')


# -- read_all -------------------------------------------------------------

def test_read_all_missing_file_is_empty_with_a_warning(tmp_path):
    # The review of #15: a missing transcript reads as empty, so a run
    # that crashed right after its pre-registration record, or whose
    # transcript was deleted, is reported all NOT-RUN. It still reads as
    # empty (an interrupted run is a partial transcript, never a
    # failure), and now says the file is absent.
    path = tmp_path / 'absent.jsonl'
    with pytest.warns(UserWarning) as w:
        assert read_all(path) == []
    assert [str(m.message) for m in w] == [
        f'transcript {path} does not exist: read as a transcript with no '
        f'records']


def test_read_all_empty_file_is_empty_without_a_warning(tmp_path, recwarn):
    path = tmp_path / 'empty.jsonl'
    path.write_bytes(b'')
    assert read_all(path) == []
    assert len(recwarn) == 0


def test_read_all_returns_records_in_order(tmp_path):
    p = tmp_path / 'run.jsonl'
    p.write_text('{"a": 1}\n{"a": 2}\n', encoding='utf-8')
    assert read_all(str(p)) == [{'a': 1}, {'a': 2}]


def test_read_all_round_trips_append(tmp_path, fixed_time):
    p = tmp_path / 'run.jsonl'
    append(p, **FIELDS)
    [rec] = read_all(p)
    assert rec == dict(FIELDS, timestamp='2026-10-15T12:00:00+00:00')


def test_read_all_skips_blank_and_whitespace_lines(tmp_path):
    p = tmp_path / 'run.jsonl'
    p.write_text('\n  {"a": 1}  \n\n \t\n{"a": 2}', encoding='utf-8')
    assert read_all(p) == [{'a': 1}, {'a': 2}]


def test_read_all_reads_utf8(tmp_path):
    p = tmp_path / 'run.jsonl'
    p.write_bytes('{"s": "−é"}\n'.encode('utf-8'))
    assert read_all(p) == [{'s': '−é'}]


def test_read_all_invalid_line_raises_with_line_number(tmp_path):
    p = tmp_path / 'run.jsonl'
    p.write_text('{"a": 1}\n\n{"a": \n', encoding='utf-8')
    with pytest.raises(TranscriptError) as e:
        read_all(p)
    assert str(e.value).startswith('invalid JSON at line 3: Expecting value')
    assert isinstance(e.value.__cause__, json.JSONDecodeError)


# --- Step 4: correct behaviour (failing until fixed) ---

@pytest.mark.finding('S3-G1-16')
@pytest.mark.req('R0.3')
def test_append_store_owns_the_timestamp(tmp_path, fixed_time):
    # The transcript store stamps each record (R0.3); a caller cannot
    # backdate it. A colliding extra is refused, or the store's time wins.
    p = tmp_path / 'run.jsonl'
    try:
        append(p, **FIELDS, timestamp='1999-01-01')
        written = json.loads(lines(p)[0])['timestamp']
    except (TranscriptError, TypeError, ValueError):
        written = 'refused'
    assert written in ('refused', '2026-10-15T12:00:00+00:00')


@pytest.mark.finding('S3-G1-17')
@pytest.mark.req('R0.3')
@pytest.mark.filterwarnings('ignore:transcript .* is incomplete')
def test_read_all_interrupted_last_line_keeps_complete_records(tmp_path):
    # read_all's docstring: "An interrupted run leaves a valid partial
    # transcript; unreached items are not-run, never failures." A run
    # killed mid-write leaves a torn final line; the complete records
    # before it are returned (the torn line reported, not parsed).
    p = tmp_path / 'run.jsonl'
    p.write_text('{"a": 1}\n{"a": 2', encoding='utf-8')
    try:
        records = read_all(p)
    except TranscriptError as e:
        records = f'raised TranscriptError: {e}'
    assert records[:1] == [{'a': 1}], records


# --- Number grammar and transport hardening (S3-G1) ---

@pytest.mark.finding('S3-G1-16')
def test_append_timestamp_extra_refused_and_nothing_written(tmp_path):
    p = tmp_path / 'run.jsonl'
    with pytest.raises(TranscriptError) as e:
        append(p, **FIELDS, timestamp='1999-01-01')
    assert str(e.value) == ('timestamp is set by the transcript store, not '
                            'by the caller')
    assert not p.exists()


@pytest.mark.finding('S3-G1-17')
def test_read_all_torn_last_line_warns_with_line_number(tmp_path):
    p = tmp_path / 'run.jsonl'
    p.write_text('{"a": 1}\n\n{"a": 2', encoding='utf-8')
    with pytest.warns(UserWarning) as w:
        assert read_all(p) == [{'a': 1}]
    assert len(w) == 1
    assert str(w[0].message).startswith(
        f'transcript {p}: line 3 is incomplete (interrupted write) and was '
        f'left out: ')


@pytest.mark.finding('S3-G1-17')
def test_read_all_complete_last_line_without_newline_is_read(tmp_path):
    p = tmp_path / 'run.jsonl'
    p.write_text('{"a": 1}\n{"a": 2}', encoding='utf-8')
    assert read_all(p) == [{'a': 1}, {'a': 2}]


@pytest.mark.finding('S3-G1-17')
def test_read_all_invalid_last_line_with_newline_still_raises(tmp_path):
    # Only a line cut off before its newline is an interrupted write.
    p = tmp_path / 'run.jsonl'
    p.write_text('{"a": 1}\n{"a": 2\n', encoding='utf-8')
    with pytest.raises(TranscriptError, match='^invalid JSON at line 2'):
        read_all(p)


@pytest.mark.finding('S3-G1-17')
def test_read_all_torn_last_line_inside_a_multibyte_character(tmp_path):
    # A write killed in the middle of a UTF-8 character leaves bytes that
    # do not decode; the complete records before it are still returned,
    # with the warning, as for any torn last line.
    p = tmp_path / 'run.jsonl'
    whole = json.dumps({'item_id': 'Q01'}) + '\n'
    torn = json.dumps({'item_id': 'Q02', 'text': 'résumé'},
                      ensure_ascii=False).encode('utf-8')
    cut = torn.index('é'.encode('utf-8')) + 1     # inside the 2 bytes
    p.write_bytes(whole.encode('utf-8') + torn[:cut])
    with pytest.warns(UserWarning, match='line 2 is incomplete'):
        assert transcript.read_all(p) == [{'item_id': 'Q01'}]


@pytest.mark.finding('S3-G1-17')
def test_read_all_bad_utf8_in_a_complete_line_raises(tmp_path):
    p = tmp_path / 'run.jsonl'
    p.write_bytes(b'{"item_id": "Q\xff1"}\n')
    with pytest.raises(transcript.TranscriptError, match='line 1'):
        transcript.read_all(p)


# -- round_entry and the raw body (SPEC R0.2) -------------------------------

RAW_BYTES = ("R0.2 'unmodified' read as byte for byte: each answered round "
             "keeps the response body as received, as text (response_raw), "
             "beside the parsed response every reader uses; the reading and "
             "the field are this test's proposal, for review")

ROUND = {'kind': 'round', 'round': 0, 'request_sent': {'messages': []},
         'response_received': {'x': 15.2}, 'error': None}


@pytest.mark.proposal(RAW_BYTES)
@pytest.mark.finding('T3-52')
@pytest.mark.req('R0.2')
def test_round_entry_carries_the_raw_body_when_the_record_has_it():
    record = dict(ROUND, response_raw='{"x": 15.200}')
    assert transcript.round_entry(record) == {
        'round': 0, 'request': {'messages': []}, 'response': {'x': 15.2},
        'response_raw': '{"x": 15.200}'}


@pytest.mark.finding('T3-52')
def test_round_entry_of_a_record_without_the_raw_body_has_none():
    # A transcript written before the raw body was kept (the published
    # runs) reads as before.
    assert transcript.round_entry(ROUND) == {
        'round': 0, 'request': {'messages': []}, 'response': {'x': 15.2}}
    failed = dict(ROUND, error='HTTP 500', response_received=None)
    assert transcript.round_entry(failed) == {
        'round': 0, 'request': {'messages': []}, 'error': 'HTTP 500'}
