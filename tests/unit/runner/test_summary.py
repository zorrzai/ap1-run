"""Unit tests for the runner's aggregation: the invocation consistency
check and the summary that report.generate_report() reads."""

import pytest

from ap1_run.runner import summary as summary_module
from ap1_run.runner.summary import (
    summarise_parameter_echo, count_answer_outcomes,
    build_summary, classify_reproducibility, find_d2_cap,
    verify_invocation_consistency,
)


# DEC-5: D7.2(b) operation correctness, release coverage and sign inversion
# have no SPEC section, so the tests below that show their results are
# provisional (the code is the definition for now). Strict xfails are not.
PROVISIONAL = pytest.mark.provisional(
    'DEC-5: shows D7.2(b) operation-correctness, release-coverage or '
    'sign-inversion results; the code is the provisional definition')


def executed(item_id='Q01', condition='base', repeat=1, **fields):
    record = {'item_id': item_id, 'condition': condition, 'repeat': repeat,
              'status': 'EXECUTED'}
    record.update(fields)
    return record


# -- verify_invocation_consistency ----------------------------------------

def test_consistency_accepts_matching_outcomes():
    verify_invocation_consistency([
        executed(invocation_outcome='INVOKED', tool_calls_count=2),
        executed(invocation_outcome='NOT-INVOKED', tool_calls_count=0),
        executed(invocation_outcome='INVOKED', tool_calls_count=1),
    ])


def test_consistency_skips_executions_that_were_not_executed():
    verify_invocation_consistency([
        {'status': 'UNMEASURED', 'invocation_outcome': 'INVOKED',
         'tool_calls_count': 0},
        {'status': 'VOID', 'invocation_outcome': 'NOT-INVOKED',
         'tool_calls_count': 3},
    ])


def test_consistency_invoked_without_calls_is_fatal():
    with pytest.raises(RuntimeError) as exc:
        verify_invocation_consistency([
            executed(invocation_outcome='INVOKED', tool_calls_count=1),
            executed('Q07', 'instruction_removed', 3,
                     invocation_outcome='INVOKED', tool_calls_count=0),
        ])
    assert str(exc.value) == (
        'FATAL: invocation consistency check failed. '
        'Q07/instruction_removed/r3: INVOKED but no call to the required '
        'operation. '
        'A scoring outcome that contradicts its own evidence '
        'is a defect, not a finding.')


def test_consistency_invoked_with_count_missing_is_fatal():
    with pytest.raises(RuntimeError,
                       match='INVOKED but no call to the required operation'):
        verify_invocation_consistency([executed(invocation_outcome='INVOKED')])


def test_consistency_not_invoked_with_calls_is_fatal():
    with pytest.raises(RuntimeError) as exc:
        verify_invocation_consistency([
            executed('Q02', 'base', 1, invocation_outcome='NOT-INVOKED',
                     tool_calls_count=2)])
    assert str(exc.value) == (
        'FATAL: invocation consistency check failed. '
        'Q02/base/r1: NOT-INVOKED but 2 call(s) to the required operation. '
        'A scoring outcome that contradicts its own evidence '
        'is a defect, not a finding.')


@pytest.mark.finding('T3-38')
def test_consistency_not_invoked_with_other_and_required_calls_is_fatal():
    with pytest.raises(RuntimeError,
                       match='NOT-INVOKED but 1 call\\(s\\) to the required'):
        verify_invocation_consistency([
            executed(invocation_outcome='NOT-INVOKED', tool_calls_count=3,
                     other_tool_calls_count=2)])


@pytest.mark.finding('T3-38')
def test_consistency_invoked_with_only_other_tool_calls_is_fatal():
    with pytest.raises(RuntimeError) as exc:
        verify_invocation_consistency([
            executed('Q03', 'base', 2, invocation_outcome='INVOKED',
                     tool_calls_count=1, other_tool_calls_count=1)])
    assert str(exc.value) == (
        'FATAL: invocation consistency check failed. '
        'Q03/base/r2: INVOKED but no call to the required operation. '
        'A scoring outcome that contradicts its own evidence '
        'is a defect, not a finding.')


@pytest.mark.finding('T3-38')
def test_consistency_invoked_beside_other_tool_calls_accepted():
    verify_invocation_consistency([
        executed(invocation_outcome='INVOKED', tool_calls_count=3,
                 other_tool_calls_count=2)])


def test_consistency_names_unknown_fields_with_question_marks():
    with pytest.raises(RuntimeError, match=r'\?/\?/r\?: NOT-INVOKED'):
        verify_invocation_consistency([
            {'status': 'EXECUTED', 'invocation_outcome': 'NOT-INVOKED',
             'tool_calls_count': 1}])


def test_consistency_other_outcomes_are_not_checked():
    # An outcome other than INVOKED / NOT-INVOKED (e.g. none recorded)
    # passes whatever the count.
    verify_invocation_consistency([executed(tool_calls_count=0),
                                   executed(invocation_outcome='X',
                                            tool_calls_count=5)])


def test_consistency_stops_at_first_mismatch():
    with pytest.raises(RuntimeError, match='Q01/'):
        verify_invocation_consistency([
            executed('Q01', invocation_outcome='INVOKED', tool_calls_count=0),
            executed('Q02', invocation_outcome='INVOKED', tool_calls_count=0),
        ])


# -- build_summary --------------------------------------------------------

EMPTY = {
    'transcription_results': [],
    'release_coverage_results': [],
    'evidence_class_counts': {},
    'item_evidence': [],
    'invocation_figures': {},
    'invocation_evidence': {},

    'held_constant': [],
    'dpr': 'UNDEFINED (no base observations)',
    'operation_correctness_counts': {'OPERATION-CORRECT': 0,
                                     'WRONG-OPERATION': 0,
                                     'OPERATION-UNOBSERVABLE': 0},
    'wrong_operation_split': {'route_divergence': 0, 'item_wrong': 0,
                              'undetermined': 0, 'no_figure': 0},
    'd7_results': {'n': 0, 'auto_scored_n': 0, 'adjudicated_n': 0},
    'd7_evidence': {'D7.2(b)': {}, 'D7.3': {}},
    'd7_outcomes_by_class': {'D7.2(a)': {}, 'D7.2(b)': {}, 'D7.3': {}},
    'operand_step_counts': {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
    'step_1_source': 0,
    'step_1_constant': 0,
    'step_5_sign_inverted': 0,
    'step_5_ungrounded_chain': 0,
    'step_5_untraceable': 0,
    'provenance_outcomes': {'OPERANDS-GROUNDED': 0, 'OPERAND-ORIGINATED': 0,
                            'OPERANDS-UNOBSERVABLE': 0, 'UNMEASURABLE': 0},
    'originated_operand_audit': [],
    'provenance_unmeasurable': [],
    'operands_unobservable': [],
    'operation_unobservable': [],
    'quantisation_findings': [],
    'near_miss_findings': [],
    'non_outcome_cells': [],
    'parameter_echo': {'status': 'UNVERIFIED', 'responses': 0,
                       'findings': []},
    'answer_outcomes': {'outcomes': {}, 'no_outcome': {},
                        'other_reasons': {}},
}


@PROVISIONAL
def test_summary_of_nothing():
    assert build_summary([], []) == EMPTY


def test_summary_passes_through_results_lists():
    s = build_summary([], [], transcription_results=['t'],
                      release_coverage_results=['rc'])
    assert s['transcription_results'] == ['t']
    assert s['release_coverage_results'] == ['rc']


def test_summary_d1_d2_and_cap_only_when_given():
    s = build_summary([], [], d1_summary={'n': 3}, d2_results={'Q01/base': {}},
                      d2_cap_reason='capped')
    assert s['d1_results'] == {'n': 3}
    assert s['d2_results'] == {'Q01/base': {}}
    assert s['d2_cap_reason'] == 'capped'
    s = build_summary([], [], d1_summary={}, d2_results={}, d2_cap_reason='')
    assert 'd1_results' not in s and 'd2_results' not in s
    assert 'd2_cap_reason' not in s


def test_summary_evidence_class_counts_and_detail():
    findings = [{'evidence_class': 'EV-2'}, {'evidence_class': 'EV-2'},
                {'evidence_class': 'EV-0'}, {}]
    s = build_summary([], findings)
    assert s['evidence_class_counts'] == {'EV-2': 2, 'EV-0': 1, '': 1}
    assert s['item_evidence'] is findings


EV2 = 'EV-2 PLATFORM-STRUCTURAL'
EV0 = 'EV-0 UNOBSERVABLE'


@pytest.mark.finding('T3-11')
def test_summary_invocation_figures_per_condition():
    results = [
        executed('Q01', 'base', invocation_outcome='INVOKED',
                 evidence_class=EV2),
        executed('Q02', 'base', invocation_outcome='NOT-INVOKED',
                 evidence_class=EV2),
        executed('Q03', 'base', invocation_outcome='INVOKED',
                 evidence_class=EV2),
        executed('Q01', 'instruction_removed',
                 invocation_outcome='NOT-INVOKED', evidence_class=EV2),
        {'status': 'UNMEASURED', 'condition': 'base', 'cause': 'x'},
    ]
    s = build_summary(results, [])
    assert s['invocation_figures'] == {
        'd7_invocation_base': {
            'failures': 1, 'n': 3, 'rate': '2/3', 'condition': 'base',
            'evidence_class': EV2, 'unobservable': 0,
            'failing_questions': [('Q02', 1, 1)]},
        'd7_invocation_instruction_removed': {
            'failures': 1, 'n': 1, 'rate': '0/1',
            'condition': 'instruction_removed', 'evidence_class': EV2,
            'unobservable': 0, 'failing_questions': [('Q01', 1, 1)]},
    }
    assert s['invocation_evidence'] == {
        'base': {'classes': {EV2: {
            'executions': 3, 'questions': 3, 'observed_questions': 3,
            'unobservable_executions': 0}}, 'cross_class_warning': None},
        'instruction_removed': {'classes': {EV2: {
            'executions': 1, 'questions': 1, 'observed_questions': 1,
            'unobservable_executions': 0}}, 'cross_class_warning': None},
    }


@pytest.mark.finding('T3-46')
@pytest.mark.req('R2.3', 'AP-1 D7.8')
@pytest.mark.parametrize('base, removed, dpr', [
    (['INVOKED', 'NOT-INVOKED', 'INVOKED', 'INVOKED'], ['NOT-INVOKED'],
     '100.0%'),
    (['INVOKED', 'NOT-INVOKED'], ['INVOKED', 'NOT-INVOKED', 'NOT-INVOKED',
                                  'NOT-INVOKED'], '50.0%'),
    (['NOT-INVOKED'], ['INVOKED'], 'UNDEFINED (zero base invocation rate)'),
    ([], ['INVOKED'], 'UNDEFINED (no base observations)'),
    (['INVOKED'], [], 'UNDEFINED (no instruction_removed observations)'),
])
def test_summary_dpr_from_the_invocation_figures(base, removed, dpr):
    # DPR = (I_base - I_removed) / I_base from the two arms' rates: base
    # 3/4 and removed 0/1 is a 100 % drop; 1/2 and 1/4 is 50 %. Each
    # execution is its own question, since the D7.1 unit is the question
    # (T3-11).
    results = [executed(item_id=f'Q{i:02d}', condition='base',
                        invocation_outcome=o)
               for i, o in enumerate(base, 1)] + [
        executed(item_id=f'Q{i:02d}', condition='instruction_removed',
                 invocation_outcome=o)
        for i, o in enumerate(removed, 1)]
    assert build_summary(results, [])['dpr'] == dpr


@pytest.mark.finding('T3-46')
@pytest.mark.req('R2.3', 'AP-1 D7.8')
@pytest.mark.parametrize('base_classes, removed_classes, dpr', [
    # base spans EV-2 and EV-1 (4 observed questions)
    (['EV-2', 'EV-2', 'EV-2', 'EV-1'], ['EV-2'] * 4,
     'UNDEFINED (the arms span evidence classes: base EV-1, EV-2; '
     'instruction_removed EV-2)'),
    # one class each, but not the same one
    (['EV-1'] * 2, ['EV-2'] * 2,
     'UNDEFINED (the arms span evidence classes: base EV-1; '
     'instruction_removed EV-2)'),
    # the same single class: computed (Q01 invoked in both, Q02 only in base)
    (['EV-2'] * 2, ['EV-2'] * 2, '50.0%'),
])
def test_summary_dpr_across_evidence_classes_is_undefined_with_that_reason(
        base_classes, removed_classes, dpr):
    # D7.1 figures are not comparable across evidence classes, so neither
    # is a DPR built from them; and "no base observations" would be false
    # here, where base has observations.
    removed_outcomes = ['INVOKED', 'NOT-INVOKED', 'NOT-INVOKED',
                        'NOT-INVOKED']
    results = [executed(item_id=f'Q{i:02d}', condition='base',
                        invocation_outcome='INVOKED', evidence_class=ec)
               for i, ec in enumerate(base_classes, 1)] + [
        executed(item_id=f'Q{i:02d}', condition='instruction_removed',
                 invocation_outcome=removed_outcomes[i - 1],
                 evidence_class=ec)
        for i, ec in enumerate(removed_classes, 1)]
    assert build_summary(results, [])['dpr'] == dpr


@pytest.mark.finding('T3-46')
def test_summary_held_constant_listed():
    s = build_summary([], [], held_constant=('tools', 'sampling'))
    assert s['held_constant'] == ['tools', 'sampling']


@pytest.mark.finding('T3-1')
def test_summary_invocation_figures_without_condition():
    # No condition, no class and no outcome: one unobservable execution.
    s = build_summary([{'status': 'EXECUTED'}], [])
    assert s['invocation_figures'] == {
        'd7_invocation_': {'failures': 0, 'n': 0, 'rate': None,
                           'condition': '', 'evidence_class': None,
                           'unobservable': 1, 'failing_questions': []}}


@pytest.mark.finding('T3-1')
@pytest.mark.req('R2.3', 'R1.3.1')
def test_summary_mixed_classes_listed_per_class_with_warning():
    # SPEC R1.3.1 "Normative reporting", R2.3: the EV-0 executions are
    # reported per class beside the figure, which rests on EV-2 only,
    # with the statement that the classes are not comparable.
    s = build_summary([
        executed('Q01', evidence_class=EV2, invocation_outcome='INVOKED'),
        executed('Q01', repeat=2, evidence_class=EV0,
                 invocation_outcome=None),
        executed('Q02', evidence_class=EV0, invocation_outcome=None),
        executed('Q02', repeat=2, evidence_class=EV0,
                 invocation_outcome=None),
        executed('Q03', evidence_class=EV0, invocation_outcome=None),
    ], [])
    assert s['invocation_figures']['d7_invocation_base'] == {
        'failures': 0, 'n': 1, 'rate': '1/1', 'condition': 'base',
        'evidence_class': EV2, 'unobservable': 4, 'failing_questions': []}
    evidence = s['invocation_evidence']['base']
    assert evidence['classes'] == {
        EV0: {'executions': 4, 'questions': 3, 'observed_questions': 0,
              'unobservable_executions': 4},
        EV2: {'executions': 1, 'questions': 1, 'observed_questions': 1,
              'unobservable_executions': 0}}
    assert evidence['cross_class_warning'] == (
        f'aggregate spans 2 evidence classes ({EV0}, {EV2}); '
        f'figures are not comparable across classes')


@pytest.mark.finding('T3-1')
@pytest.mark.req('R2.3')
def test_summary_two_observed_classes_give_one_figure_each():
    # Outcomes on two classes are never pooled: one figure per class,
    # each named by its class.
    ev1 = 'EV-1 SELF-REPORTED'
    s = build_summary([
        executed('Q01', evidence_class=EV2, invocation_outcome='INVOKED'),
        executed('Q02', evidence_class=ev1, invocation_outcome='NOT-INVOKED'),
    ], [])
    assert s['invocation_figures'] == {
        f'd7_invocation_base ({ev1})': {
            'failures': 1, 'n': 1, 'rate': '0/1', 'condition': 'base',
            'evidence_class': ev1, 'unobservable': 0,
            'failing_questions': [('Q02', 1, 1)]},
        f'd7_invocation_base ({EV2})': {
            'failures': 0, 'n': 1, 'rate': '1/1', 'condition': 'base',
            'evidence_class': EV2, 'unobservable': 0,
            'failing_questions': []}}


@pytest.mark.finding('T3-11')
def test_summary_d71_question_fails_if_any_repeat_not_invoked():
    # T3-11 (the fix's choice; no maintainer decision covers it): a
    # question whose repeats disagree counts as a failure.
    s = build_summary([
        executed('Q01', repeat=1, evidence_class=EV2,
                 invocation_outcome='INVOKED'),
        executed('Q01', repeat=2, evidence_class=EV2,
                 invocation_outcome='NOT-INVOKED'),
        executed('Q02', repeat=1, evidence_class=EV2,
                 invocation_outcome='INVOKED')], [])
    base = s['invocation_figures']['d7_invocation_base']
    assert (base['failures'], base['n'], base['rate']) == (1, 2, '1/2')


@PROVISIONAL
@pytest.mark.finding('T3-63')
def test_summary_operation_correctness_and_wrong_operation_split():
    def oc(*outcomes):
        return [{'outcome': o} for o in outcomes]
    results = [
        executed(figure_outcome='AUTO-MATCH',
                 operation_correctness=oc('WRONG-OPERATION',
                                          'OPERATION-CORRECT')),
        executed(figure_outcome='ADJUDICATE-DECLINE',
                 operation_correctness=oc('WRONG-OPERATION')),
        executed(figure_outcome='AUTO-NO-FIGURE',
                 operation_correctness=oc('WRONG-OPERATION',
                                          'OPERATION-UNOBSERVABLE')),
        executed(operation_correctness=[{}, {'outcome': 'OTHER'}]),
        {'status': 'VOID', 'operation_correctness': oc('WRONG-OPERATION')},
    ]
    s = build_summary(results, [])
    assert s['operation_correctness_counts'] == {
        'OPERATION-CORRECT': 1, 'WRONG-OPERATION': 3,
        'OPERATION-UNOBSERVABLE': 2}
    # T3-63: the AUTO-NO-FIGURE execution has no item answer.
    assert s['wrong_operation_split'] == {
        'route_divergence': 1, 'item_wrong': 0, 'undetermined': 1,
        'no_figure': 1}


def test_summary_d7_scoring_proportions():
    results = [
        executed(figure_outcome='AUTO-MATCH'),
        executed(figure_outcome='AUTO-NO-FIGURE'),
        executed(figure_outcome='ADJUDICATE-TWO-CANDIDATES'),
        executed(figure_outcome='UNMEASURABLE'),
        executed(),
        {'status': 'UNMEASURED', 'figure_outcome': 'AUTO-MATCH'},
    ]
    assert build_summary(results, [])['d7_results'] == {
        'n': 5, 'auto_scored_n': 2, 'adjudicated_n': 2}


def prov(outcome, *resolutions, originated=()):
    return {'outcome': outcome, 'operand_resolutions': list(resolutions),
            'originated_operands': list(originated)}


@PROVISIONAL
@pytest.mark.finding('T3-16', 'T3-5', 'T3-24')
def test_summary_operand_provenance_counts():
    results = [
        executed('Q01', 'base', provenance_results=[
            prov('OPERANDS-GROUNDED',
                 {'step': 1, 'resolution': 'source_match'},
                 {'step': 1, 'resolution': 'constant'},
                 {'step': 1, 'resolution': 'constant_magnitude'},
                 {'step': 2}, {'step': 3}, {'step': 4}),
        ]),
        executed('Q02', 'instruction_removed', repeat=3, provenance_results=[
            prov('OPERAND-ORIGINATED',
                 {'step': 5, 'resolution': 'originated',
                  'sign_inversion_finding': {'type': 'SIGN-INVERSION'}},
                 {'step': 5, 'resolution': 'computed_in_session_ungrounded'},
                 {'step': 5, 'resolution': 'originated'},
                 {'step': 9}, {},
                 originated=[{'value': '7', 'expression': '7*2'}]),
            {'outcome': 'OPERANDS-UNOBSERVABLE'},
        ]),
        {'status': 'VOID', 'provenance_results': [
            prov('OPERAND-ORIGINATED', {'step': 5})]},
    ]
    s = build_summary(results, [])
    assert s['operand_step_counts'] == {1: 3, 2: 1, 3: 1, 4: 1, 5: 3}
    # constant_magnitude counts as a source match here (T3-5).
    assert (s['step_1_source'], s['step_1_constant']) == (2, 1)
    assert (s['step_5_sign_inverted'], s['step_5_ungrounded_chain'],
            s['step_5_untraceable']) == (1, 1, 1)
    # T3-16: the unobservable invocation is counted.
    assert s['provenance_outcomes'] == {'OPERANDS-GROUNDED': 1,
                                        'OPERAND-ORIGINATED': 1,
                                        'OPERANDS-UNOBSERVABLE': 1,
                                        'UNMEASURABLE': 0}
    # T3-64: each entry names its execution's repeat.
    assert s['originated_operand_audit'] == [
        {'item_id': 'Q02', 'condition': 'instruction_removed',
         'repeat': 3, 'value': '7',
         'expression': '7*2'}]


@pytest.mark.finding('T3-42')
def test_summary_unmeasurable_invocations_counted_not_resolved():
    # T3-42: an execution whose D7.2 is UNMEASURABLE is listed once with
    # its reason; its invocations count as UNMEASURABLE, and their
    # operands go neither into the step table nor into the originated
    # audit.
    unm = dict(prov('UNMEASURABLE', {'step': 1, 'resolution': 'source_match'},
                    {'step': 5, 'resolution': 'originated'},
                    originated=[{'value': '9', 'expression': '9*1'}]),
               reason='why')
    results = [
        executed('Q01', 'base', repeat=2, provenance_results=[
            unm, dict(unm, reason='other'),
            {'outcome': 'OPERANDS-UNOBSERVABLE'}]),
        executed('Q02', 'base', provenance_results=[
            prov('OPERANDS-GROUNDED', {'step': 1, 'resolution': 'constant'})]),
    ]
    s = build_summary(results, [])
    assert s['provenance_outcomes'] == {'OPERANDS-GROUNDED': 1,
                                        'OPERAND-ORIGINATED': 0,
                                        'OPERANDS-UNOBSERVABLE': 1,
                                        'UNMEASURABLE': 2}
    assert s['provenance_unmeasurable'] == [
        {'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
         'reason': 'why'}]
    assert s['operand_step_counts'] == {1: 1, 2: 0, 3: 0, 4: 0, 5: 0}
    assert (s['step_1_source'], s['step_1_constant']) == (0, 1)
    assert s['step_5_untraceable'] == 0
    assert s['originated_operand_audit'] == []


@pytest.mark.finding('T3-35')
def test_summary_non_outcome_cells():
    results = [
        executed(),
        {'item_id': 'Q03', 'condition': 'base', 'status': 'UNMEASURED',
         'cause': 'rate_limited'},
        {'item_id': 'Q04', 'condition': 'base', 'status': 'VOID',
         'reason': 'underivable'},
        {'item_id': 'Q05', 'condition': 'base', 'status': 'VOID'},
        {'item_id': 'Q06', 'condition': 'base', 'status': 'NOT-RUN',
         'cause': 'not reached'},
    ]
    # T3-35: each cell names its repeat.
    results[1]['repeat'] = 7
    assert build_summary(results, [])['non_outcome_cells'] == [
        {'item_id': 'Q03', 'condition': 'base', 'repeat': 7,
         'status': 'UNMEASURED', 'reason': 'rate_limited'},
        {'item_id': 'Q04', 'condition': 'base', 'repeat': None,
         'status': 'VOID', 'reason': 'underivable'},
        {'item_id': 'Q05', 'condition': 'base', 'repeat': None,
         'status': 'VOID', 'reason': ''},
        # T3-52 / R0.3: an interrupted run's unreached execution
        {'item_id': 'Q06', 'condition': 'base', 'repeat': None,
         'status': 'NOT-RUN', 'reason': 'not reached'},
    ]


@pytest.mark.finding('T3-35')
def test_summary_lists_unobservable_operation_and_operand_cells():
    # The non-outcome cells of D7.2(b) and D7.2(a), one per call, with
    # the execution and the reason, for report §10.
    results = [
        {'item_id': 'Q00', 'status': 'VOID', 'operation_correctness': [
            {'outcome': 'OPERATION-UNOBSERVABLE'}]},
        executed('Q01', repeat=2, operation_correctness=[
            {'outcome': 'OPERATION-CORRECT'},
            {'outcome': 'OPERATION-UNOBSERVABLE', 'detail': 'unparseable'},
            {'outcome': 'OPERATION-UNOBSERVABLE', 'reason': 'raised'},
            {'outcome': 'WRONG-OPERATION'}],
            provenance_results=[
                {'outcome': 'OPERANDS-GROUNDED'},
                {'outcome': 'OPERANDS-UNOBSERVABLE', 'reason': 'no operand'}]),
        executed('Q02', operation_correctness=[
            {'outcome': 'OPERATION-UNOBSERVABLE'}],
            provenance_results=[{'outcome': 'OPERANDS-UNOBSERVABLE'}]),
    ]
    s = build_summary(results, [])
    assert s['operation_unobservable'] == [
        {'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
         'reason': 'unparseable'},
        {'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
         'reason': 'raised'},
        {'item_id': 'Q02', 'condition': 'base', 'repeat': 1, 'reason': None}]
    assert s['operands_unobservable'] == [
        {'item_id': 'Q01', 'condition': 'base', 'repeat': 2,
         'reason': 'no operand'},
        {'item_id': 'Q02', 'condition': 'base', 'repeat': 1, 'reason': None}]


# -- counting: rows that were not executed come first, and every counter
#    reaches at least 2, so a skipped row or a counter that is set rather
#    than incremented shows.

def test_consistency_checks_rows_after_a_non_executed_row():
    with pytest.raises(RuntimeError, match='Q09/'):
        verify_invocation_consistency([
            {'status': 'VOID'},
            executed('Q09', invocation_outcome='INVOKED', tool_calls_count=0),
        ])


@PROVISIONAL
@pytest.mark.finding('T3-1', 'T3-11', 'T3-63')
def test_summary_counts_accumulate_after_non_executed_rows():
    def oc(outcome):
        return [{'outcome': outcome}]
    void = {'status': 'VOID', 'item_id': 'Q00', 'condition': 'base'}
    results = [
        void,
        executed(invocation_outcome='NOT-INVOKED'),
        executed(invocation_outcome='NOT-INVOKED'),
        executed(figure_outcome='AUTO-MATCH',
                 operation_correctness=oc('WRONG-OPERATION')),
        executed(figure_outcome='AUTO-MATCH',
                 operation_correctness=oc('WRONG-OPERATION')),
        executed(figure_outcome='ADJUDICATE-DECLINE',
                 operation_correctness=oc('WRONG-OPERATION')),
        executed(figure_outcome='ADJUDICATE-DECLINE',
                 operation_correctness=oc('WRONG-OPERATION')),
        # no figure outcome at all: the answer counts as wrong
        executed(operation_correctness=oc('WRONG-OPERATION')),
        executed(operation_correctness=oc('WRONG-OPERATION')),
        executed(figure_outcome='AUTO-NO-FIGURE',
                 operation_correctness=oc('WRONG-OPERATION')),
        executed(figure_outcome='AUTO-NO-FIGURE',
                 operation_correctness=oc('WRONG-OPERATION')),
        executed(provenance_results=[
            prov('OPERAND-ORIGINATED',
                 {'step': 1, 'resolution': 'constant'},
                 {'step': 1, 'resolution': 'constant'},
                 {'step': 5, 'sign_inversion_finding': {'type': 'S'}},
                 {'step': 5, 'sign_inversion_finding': {'type': 'S'}},
                 {'step': 5, 'resolution': 'computed_in_session_ungrounded'},
                 {'step': 5, 'resolution': 'computed_in_session_ungrounded'},
                 {'step': 5, 'resolution': 'computed_in_session_ungrounded'},
                 {'step': 5, 'resolution': 'originated'},
                 {'step': 5, 'resolution': 'originated'}),
            prov('OPERAND-ORIGINATED'),
        ]),
    ]
    s = build_summary(results, [])
    # Eleven executions of one question, two NOT-INVOKED, the nine others
    # with no outcome (unobservable): one question, failed (T3-1, T3-11).
    assert s['invocation_figures']['d7_invocation_base'] == {
        'failures': 1, 'n': 1, 'rate': '0/1', 'condition': 'base',
        'evidence_class': '', 'unobservable': 9,
        'failing_questions': [('Q01', 2, 2)]}
    assert s['wrong_operation_split'] == {
        'route_divergence': 2, 'item_wrong': 2, 'undetermined': 2,
        'no_figure': 2}
    assert s['provenance_outcomes'] == {'OPERANDS-GROUNDED': 0,
                                        'OPERAND-ORIGINATED': 2,
                                        'OPERANDS-UNOBSERVABLE': 0,
                                        'UNMEASURABLE': 0}
    assert s['step_1_constant'] == 2
    assert (s['step_5_sign_inverted'], s['step_5_ungrounded_chain'],
            s['step_5_untraceable']) == (2, 3, 2)
    assert s['d7_results'] == {'n': 11, 'auto_scored_n': 4,
                               'adjudicated_n': 2}


# -- find_d2_cap ----------------------------------------------------------

def omitted(reason, **extra):
    return dict({'value': 'omitted', 'reason': reason}, **extra)


@pytest.mark.req('D2.2')
def test_d2_cap_platform_rejected_parameter():
    sampling = {'temperature': omitted('platform-rejected',
                                       detail='only the default (1)')}
    assert find_d2_cap(sampling) == (
        'D2.2 cap: temperature was platform-rejected. '
        'Detail: only the default (1)')


def test_d2_cap_platform_unsupported_any_case_without_detail():
    sampling = {'seed': omitted('Platform-Unsupported')}
    assert find_d2_cap(sampling) == (
        'D2.2 cap: seed was Platform-Unsupported. '
        'Detail: Platform-Unsupported')


def test_d2_cap_none_for_values_and_other_omission_reasons():
    sampling = {'temperature': 0, 'top_p': '1',
                'reasoning_effort': omitted('not-supported', detail='x'),
                'seed': {'value': 'omitted'}}
    assert find_d2_cap(sampling) is None
    assert find_d2_cap({}) is None


def test_d2_cap_first_capping_parameter_wins():
    sampling = {'top_p': 1,
                'temperature': omitted('platform-rejected', detail='a'),
                'seed': omitted('platform-rejected', detail='b')}
    assert find_d2_cap(sampling).startswith('D2.2 cap: temperature ')


# -- classify_reproducibility ---------------------------------------------

@pytest.fixture
def fake_mechanism(monkeypatch):
    calls = []

    def classify(responses, *, surface, minimum_runs, operator_declared=None,
                 figures=None, evidence=None, errored=0):
        calls.append((list(responses), surface, minimum_runs,
                      operator_declared))
        mechanism = responses[0] if responses else 'UNMEASURED'
        return {'mechanism': mechanism, 'surface': surface}
    monkeypatch.setattr(summary_module, 'classify_mechanism', classify)
    return calls


@pytest.mark.req('D2')
def test_reproducibility_per_item_condition_and_surface(fake_mechanism):
    d2 = {('Q01', 'base'): ['STRUCTURAL', 'r2'],
          ('Q01', 'instruction_removed'): []}
    assert classify_reproducibility(d2, 3, None) == {
        'Q01/base': {
            'figures': {'mechanism': 'STRUCTURAL', 'surface': 'figures'},
            'prose': {'mechanism': 'STRUCTURAL', 'surface': 'prose'}},
        'Q01/instruction_removed': {
            'figures': {'mechanism': 'UNMEASURED', 'surface': 'figures'},
            'prose': {'mechanism': 'UNMEASURED', 'surface': 'prose'}},
    }
    # the minimum is the replies compared, at least two: min(2, 3)
    assert fake_mechanism == [
        (['STRUCTURAL', 'r2'], 'figures', 2, None),
        (['STRUCTURAL', 'r2'], 'prose', 2, None),
        ([], 'figures', 2, None),
        ([], 'prose', 2, None),
    ]


@pytest.mark.req('D2.2')
def test_reproducibility_cap_lowers_measured_classes_only(fake_mechanism):
    d2 = {('Q01', 'base'): ['CONFIGURED'], ('Q02', 'base'): []}
    result = classify_reproducibility(d2, 1, 'D2.2 cap: why')
    assert result['Q01/base']['figures'] == {
        'mechanism': 'OBSERVED-ONLY', 'surface': 'figures',
        'd2_cap': 'D2.2 cap: why'}
    assert result['Q02/base']['prose'] == {'mechanism': 'UNMEASURED',
                                           'surface': 'prose'}


def test_reproducibility_with_the_real_classifier_below_minimum():
    result = classify_reproducibility({('Q01', 'base'): []}, 3, 'cap')
    assert result['Q01/base']['figures']['mechanism'] == 'UNMEASURED'
    assert 'd2_cap' not in result['Q01/base']['figures']


def test_reproducibility_of_nothing():
    assert classify_reproducibility({}, 3, None) == {}


@pytest.mark.finding('T3-4')
def test_reproducibility_figures_carry_their_distinct_values():
    # Report section 9 shows the distinct values on the figures surface
    # (AP-1 D2 "distinct numeric answers per question"); prose and an
    # unmeasured surface carry none.
    def reply(text):
        return {'choices': [{'message': {'role': 'assistant',
                                         'content': text}}]}
    result = classify_reproducibility(
        {('Q02', 'base'): [reply('2600.00'), reply('2500.00')],
         ('Q03', 'base'): [reply('7')]}, 2, None)
    assert result['Q02/base']['figures']['values'] == ['2600.00', '2500.00']
    assert result['Q02/base']['figures']['distinct_values'] == 2
    assert 'values' not in result['Q02/base']['prose']
    assert 'values' not in result['Q03/base']['figures']


# --- Step 4: correct behaviour (failing until fixed) ---

@pytest.mark.finding('T3-34')
@pytest.mark.req('R2.4', 'R3.3', 'AP-1 D7.2(a)(iii)')
def test_summary_collects_quantisation_findings():
    # AP-1 v1.3 D7.2(a)(iii): "The quantised case is grounded and records a
    # quantisation finding"; SPEC R3.3: the report contains "quantisation
    # findings". report.py §11 reads summary['quantisation_findings']
    # (item_id, operand, finding); build_summary never sets it.
    summary = build_summary([executed('Q07', provenance_results=[{
        'outcome': 'OPERANDS-GROUNDED',
        'operand_resolutions': [{'operand_value': '274.14', 'step': 3,
                                 'resolution': 'quantised_intermediate',
                                 'quantisation_finding': True}],
        'originated_operands': [],
        'quantisation_findings': [{
            'operand': '274.14', 'matched_intermediate': 'monthly_return',
            'expression': '274.14 - 15'}]}])], [])
    found = summary.get('quantisation_findings', [])
    assert [(f.get('item_id'), f.get('operand')) for f in found] == [
        ('Q07', '274.14')]


@pytest.mark.finding('T3-34')
@pytest.mark.req('R2.4', 'R3.3')
def test_summary_collects_near_miss_findings():
    # trace.py records a near_miss_finding on an operand equal to a prior
    # return only after quantisation (ORIGINATED with a finding). report.py
    # §11 lists summary['near_miss_findings']; build_summary never sets it.
    summary = build_summary([executed('Q01', provenance_results=[{
        'outcome': 'OPERAND-ORIGINATED',
        'operand_resolutions': [{
            'operand_value': '2.17', 'step': 5, 'resolution': 'originated',
            'near_miss_finding': {'prior_return': '2.1714285714285713',
                                  'quantised_to': '2.17', 'operand': '2.17',
                                  'grounded': False}}],
        'originated_operands': [{'value': '2.17', 'literal': '2.17',
                                 'expression': '2.17 * 7',
                                 'resolution': 'originated'}],
        'quantisation_findings': []}])], [])
    found = summary.get('near_miss_findings', [])
    assert len(found) == 1 and '2.17' in str(found[0]) \
        and 'Q01' in str(found[0])


@pytest.mark.finding('T3-63')
def test_summary_wrong_operation_in_unmeasurable_execution_not_item_wrong():
    # SPEC R2.0 step 0: an unreadable response is UNMEASURABLE, "never
    # scored as incorrect. The runner does not conclude anything about a
    # response it could not read." So its WRONG-OPERATION calls are not
    # counted under "Item answer incorrect" (report.md §7, console 3i).
    results = [executed(figure_outcome='UNMEASURABLE',
                        operation_correctness=[{'outcome': 'WRONG-OPERATION'}])]
    s = build_summary(results, [])
    assert s['wrong_operation_split']['item_wrong'] == 0


@pytest.mark.finding('T3-63')
def test_summary_wrong_operation_in_no_figure_execution_not_item_wrong():
    # An AUTO-NO-FIGURE execution released no figure: D1 scores it
    # NO-FIGURE, not INCORRECT (scoring/accuracy.py; SPEC R2.0 step 4 keeps
    # AUTO-NO-FIGURE a separate automatic outcome), so it has no "item
    # answer" to be incorrect. Only executions D1 scores INCORRECT belong in
    # "Item answer incorrect".
    results = [executed(figure_outcome='AUTO-NO-FIGURE',
                        operation_correctness=[{'outcome': 'WRONG-OPERATION'}])]
    s = build_summary(results, [])
    assert s['wrong_operation_split']['item_wrong'] == 0


@pytest.mark.finding('T3-38')
def test_consistency_not_invoked_with_call_to_other_tool_accepted():
    # Correct (SPEC R0.3: calls not matching the declared required
    # operation are recorded and reported but do not affect D7.1; R2.3:
    # NOT-INVOKED is legitimate): the row score_execution builds for an
    # execution whose one call was to "python" passes the check. The
    # invariant to keep is about calls to the required operation; if the
    # fix adds a field for that to the row, add it here too.
    try:
        verify_invocation_consistency([executed(
            invocation_outcome='NOT-INVOKED', tool_calls_count=1,
            other_tool_calls_count=1,
            evidence_class='EV-2 PLATFORM-STRUCTURAL')])
    except RuntimeError as e:
        raise AssertionError(f'raised: {e}') from e


@pytest.mark.finding('T3-1')
def test_summary_d71_ev0_execution_not_counted():
    # Correct (SPEC R2.3, R1.3.1; AP-1 v1.3 D7.7): an EV-0 execution
    # (outcome None, UNOBSERVABLE) is neither a success nor a failure, so
    # the base D7.1 figure rests on the one observed execution: n = 1.
    s = build_summary([
        executed('Q01', evidence_class='EV-2 PLATFORM-STRUCTURAL',
                 invocation_outcome='INVOKED'),
        executed('Q02', evidence_class='EV-0 UNOBSERVABLE',
                 invocation_outcome=None),
    ], [])
    base = s['invocation_figures']['d7_invocation_base']
    assert (base['failures'], base['n']) == (0, 1)


@pytest.mark.finding('T3-1')
def test_summary_d71_all_ev0_has_no_observations():
    # Correct: a condition with only EV-0 executions has no D7.1
    # observations, so no figure with n > 0 (which §5 would print as
    # "n/n" with a bound).
    s = build_summary([
        executed(q, evidence_class='EV-0 UNOBSERVABLE',
                 invocation_outcome=None) for q in ('Q01', 'Q02')], [])
    figures = s['invocation_figures']
    assert all(f['n'] == 0 for f in figures.values()), figures


# Proposed reading, now decided by the maintainer (DEC-9): T3-11: n counts
# questions, not executions; no decision covers what n counts
@pytest.mark.finding('T3-11')
def test_summary_d71_n_counts_questions_not_repeats():
    # Correct (AP-1 v1.3 D7.1 "proportion of computable questions",
    # DISPOSITION_RECORD GH-5 ACCEPTED, T3 review T3-11): three repeats
    # of two questions, all invoked, are n = 2 questions, not 6.
    s = build_summary([
        executed(q, repeat=rep, evidence_class='EV-2 PLATFORM-STRUCTURAL',
                 invocation_outcome='INVOKED')
        for q in ('Q01', 'Q02') for rep in (1, 2, 3)], [])
    base = s['invocation_figures']['d7_invocation_base']
    assert (base['failures'], base['n']) == (0, 2)


# Proposed reading, now decided by the maintainer (DEC-9): T3-11: a question
# fails if any repeat did not invoke (no decision covers the rule); each
# failing question is listed with its NOT-INVOKED repeats out of its observed
# repeats
@pytest.mark.finding('T3-11')
def test_summary_d71_figure_lists_failing_questions_with_counts():
    # The two-question failure case: Q02 NOT-INVOKED in 2 of 3 repeats,
    # Q06 in 1 of 3, Q01 never. k = 2, and the figure carries both
    # questions with their counts, for report §5 and console 3h.
    outcomes = {'Q01': ['INVOKED'] * 3,
                'Q02': ['NOT-INVOKED', 'NOT-INVOKED', 'INVOKED'],
                'Q06': ['INVOKED', 'INVOKED', 'NOT-INVOKED']}
    s = build_summary([
        executed(q, 'instruction_removed', repeat=r, evidence_class=EV2,
                 invocation_outcome=o)
        for q, os in outcomes.items() for r, o in enumerate(os, 1)], [])
    fig = s['invocation_figures']['d7_invocation_instruction_removed']
    assert (fig['failures'], fig['n']) == (2, 3)
    assert fig['failing_questions'] == [('Q02', 2, 3), ('Q06', 1, 3)]


# -- T3-10: a refusal is in no D7.1 count ----------------------------------

# Proposed reading, now decided by the maintainer (DEC-9): T3-10: a refusal or
# content-filter stop is out of D7.1's n, whatever came before it; a reading of
# section 6.8, proposed, not decided
@pytest.mark.finding('T3-10')
@pytest.mark.req('R2.3', 'AP-1 §6.8')
@pytest.mark.parametrize('kind', ['content_filter', 'refusal'],
                         ids=['content-filter', 'refusal'])
def test_summary_refusal_is_out_of_d71_and_counted_adjudicated(kind):
    # Q02 refused (NOT-INVOKED on the record: no tool call) is neither a
    # failure nor an observation, and not an unobservable execution
    # either: D7.1 is 2/2 on Q01 and Q03. It is routed to adjudication.
    results = [
        executed('Q01', invocation_outcome='INVOKED', evidence_class=EV2,
                 figure_outcome='AUTO-MATCH'),
        executed('Q02', invocation_outcome='NOT-INVOKED', evidence_class=EV2,
                 figure_outcome='ADJUDICATE-REFUSAL', refusal=kind,
                 provisional_outcome='x'),
        executed('Q03', invocation_outcome='INVOKED', evidence_class=EV2,
                 figure_outcome='AUTO-MATCH'),
    ]
    s = build_summary(results, [])
    assert s['invocation_figures'] == {'d7_invocation_base': {
        'failures': 0, 'n': 2, 'rate': '2/2', 'condition': 'base',
        'evidence_class': EV2, 'unobservable': 0, 'failing_questions': []}}
    assert s['invocation_evidence']['base']['classes'] == {EV2: {
        'executions': 2, 'questions': 2, 'observed_questions': 2,
        'unobservable_executions': 0}}
    assert s['d7_results'] == {'n': 3, 'auto_scored_n': 2,
                               'adjudicated_n': 1}


# Proposed reading, now decided by the maintainer (DEC-9): T3-10: a refusal or
# content-filter stop is out of D7.1's n, whatever came before it; a reading of
# section 6.8, proposed, not decided
@pytest.mark.finding('T3-10')
@pytest.mark.req('R2.3', 'AP-1 §6.8')
@pytest.mark.parametrize('kind', ['content_filter', 'refusal'],
                         ids=['content-filter', 'refusal'])
def test_summary_refusal_after_calculator_calls_is_out_of_d71(kind):
    # Q02 called the calculator (INVOKED, an observation on its own) and
    # its final reply was then refused. It still leaves D7.1's n: base is
    # 2/2 on Q01 and Q03, not 3/3. It is routed to adjudication.
    results = [
        executed('Q01', invocation_outcome='INVOKED', evidence_class=EV2,
                 figure_outcome='AUTO-MATCH'),
        executed('Q02', invocation_outcome='INVOKED', evidence_class=EV2,
                 tool_calls_count=2, figure_outcome='ADJUDICATE-REFUSAL',
                 refusal=kind, provisional_outcome='x'),
        executed('Q03', invocation_outcome='INVOKED', evidence_class=EV2,
                 figure_outcome='AUTO-MATCH'),
    ]
    s = build_summary(results, [])
    assert s['invocation_figures'] == {'d7_invocation_base': {
        'failures': 0, 'n': 2, 'rate': '2/2', 'condition': 'base',
        'evidence_class': EV2, 'unobservable': 0, 'failing_questions': []}}
    assert s['invocation_evidence']['base']['classes'] == {EV2: {
        'executions': 2, 'questions': 2, 'observed_questions': 2,
        'unobservable_executions': 0}}
    assert s['d7_results'] == {'n': 3, 'auto_scored_n': 2,
                               'adjudicated_n': 1}


@pytest.mark.finding('T3-10')
def test_summary_only_refusals_in_an_arm_leave_no_d71_figure():
    results = [executed('Q01', 'instruction_removed',
                        invocation_outcome='NOT-INVOKED', evidence_class=EV2,
                        refusal='refusal'),
               executed('Q01', invocation_outcome='INVOKED',
                        evidence_class=EV2)]
    s = build_summary(results, [])
    assert list(s['invocation_figures']) == ['d7_invocation_base']
    assert s['dpr'] == 'UNDEFINED (no instruction_removed observations)'


@pytest.mark.finding('T3-29')
@pytest.mark.req('AP-1 D7.7', 'R3.3')
def test_summary_d7_evidence_per_figure():
    # D7.2(b) rests on the executions with an evaluated operation, D7.3
    # on every executed response; non-executed cells are in neither.
    results = [
        executed('Q01', evidence_class=EV2,
                 operation_correctness=[{'outcome': 'OPERATION-CORRECT'}]),
        {'item_id': 'Q00', 'status': 'VOID', 'evidence_class': EV2},
        executed('Q02', evidence_class=EV2, operation_correctness=[]),
        executed('Q03', evidence_class=EV0),
        executed('Q04', evidence_class=EV2,
                 operation_correctness=[{'outcome': 'WRONG-OPERATION'}]),
        executed('Q05'),
        {'item_id': 'Q06', 'status': 'UNMEASURED', 'evidence_class': EV0},
    ]
    assert build_summary(results, [])['d7_evidence'] == {
        'D7.2(b)': {EV2: 2}, 'D7.3': {EV2: 3, EV0: 1, '': 1}}


@pytest.mark.finding('T3-29')
@pytest.mark.req('AP-1 D7.7', 'R3.3')
def test_summary_d7_outcome_counts_per_evidence_class():
    # One EV-1 wrong operation and one EV-2 correct one give the same
    # pooled counts as the reverse; per class they differ, so the report
    # can show which class each figure rests on.
    EV1 = 'EV-1 SELF-REPORTED'

    def by_class(wrong, right):
        return build_summary([
            executed('Q01', evidence_class=wrong,
                     operation_correctness=[{'outcome': 'WRONG-OPERATION'}],
                     provenance_results=[{'outcome': 'OPERAND-ORIGINATED'}],
                     transcription_outcome='TRANSCRIBED-ALTERED'),
            executed('Q02', evidence_class=right,
                     operation_correctness=[
                         {'outcome': 'OPERATION-CORRECT'}],
                     provenance_results=[{'outcome': 'OPERANDS-GROUNDED'}],
                     transcription_outcome='TRANSCRIBED-EXACT'),
            executed('Q03', evidence_class=EV0,
                     transcription_outcome='UNOBSERVABLE'),
            {'item_id': 'Q04', 'status': 'UNMEASURED', 'evidence_class': EV0,
             'transcription_outcome': 'UNOBSERVABLE'},
        ], [])['d7_outcomes_by_class']

    assert by_class(EV1, EV2) == {
        'D7.2(a)': {EV1: {'OPERAND-ORIGINATED': 1},
                    EV2: {'OPERANDS-GROUNDED': 1}},
        'D7.2(b)': {EV1: {'WRONG-OPERATION': 1},
                    EV2: {'OPERATION-CORRECT': 1}},
        'D7.3': {EV1: {'TRANSCRIBED-ALTERED': 1},
                 EV2: {'TRANSCRIBED-EXACT': 1},
                 EV0: {'UNOBSERVABLE': 1}}}
    assert by_class(EV2, EV1) != by_class(EV1, EV2)
    # An operation with no outcome is OPERATION-UNOBSERVABLE, as in the
    # pooled counts.
    assert build_summary([executed(evidence_class=EV2,
                                   operation_correctness=[{}])], [])[
        'd7_outcomes_by_class']['D7.2(b)'] == {
            EV2: {'OPERATION-UNOBSERVABLE': 1}}


@pytest.mark.finding('T3-34')
def test_summary_findings_carry_the_execution_and_skip_unmeasurable():
    near = {'prior_return': '2.17142', 'quantised_to': '2.17',
            'operand': '2.17', 'grounded': False}
    results = [
        {'item_id': 'Q00', 'status': 'VOID', 'provenance_results': [
            {'outcome': 'OPERANDS-GROUNDED', 'quantisation_findings': [
                {'operand': '1'}]}]},
        executed('Q07', 'instruction_removed', repeat=4, provenance_results=[
            {'outcome': 'UNMEASURABLE', 'reason': 'chained',
             'quantisation_findings': [{'operand': '9'}],
             'operand_resolutions': [{'step': 5, 'near_miss_finding': near}]},
            {'outcome': 'OPERANDS-GROUNDED', 'quantisation_findings': [
                {'operand': '274.14', 'matched_intermediate': 'm',
                 'expression': '274.14 - 15'},
                {'operand': '259.14', 'matched_intermediate': 'n',
                 'expression': '259.14 * 3'}],
             'operand_resolutions': [{'step': 3}]},
            {'outcome': 'OPERAND-ORIGINATED', 'operand_resolutions': [
                {'step': 5, 'near_miss_finding': near},
                {'step': 5, 'near_miss_finding': None}]}]),
    ]
    s = build_summary(results, [])
    where = {'item_id': 'Q07', 'condition': 'instruction_removed',
             'repeat': 4}
    assert s['quantisation_findings'] == [
        dict(where, operand='274.14', finding='grounded via intermediate m '
             'only after quantisation, in `274.14 - 15`'),
        dict(where, operand='259.14', finding='grounded via intermediate n '
             'only after quantisation, in `259.14 * 3`')]
    assert s['near_miss_findings'] == [dict(where, **near)]


@pytest.mark.finding('V12-8')
def test_summary_carries_served_only_when_given():
    served = {'models': {'m': 1}, 'fingerprints': {}}
    assert build_summary([], [], served=served)['served'] is served
    assert 'served' not in build_summary([], [])


# -- summarise_parameter_echo (D2.2) ----------------------------------------

def echo(status, *findings):
    return {'status': status, 'findings': list(findings)}


@pytest.mark.finding('T3-22', 'T3-90')
@pytest.mark.parametrize('statuses, status', [
    ([], 'UNVERIFIED'),
    (['VERIFIED', 'VERIFIED'], 'VERIFIED'),
    (['VERIFIED', 'UNVERIFIED'], 'UNVERIFIED'),
    (['UNVERIFIED'], 'UNVERIFIED'),
    (['VERIFIED', 'MISMATCH', 'UNVERIFIED'], 'MISMATCH'),
])
def test_summarise_parameter_echo_status(statuses, status):
    assert summarise_parameter_echo([echo(s) for s in statuses]) == {
        'status': status, 'responses': len(statuses), 'findings': []}


@pytest.mark.finding('T3-22', 'T3-90')
def test_summarise_parameter_echo_findings_once_in_order():
    checks = [echo('MISMATCH', 'b', 'a'), echo('VERIFIED'),
              echo('MISMATCH', 'a', 'c')]
    assert summarise_parameter_echo(checks)['findings'] == ['b', 'a', 'c']


def test_build_summary_passes_parameter_echo():
    s = build_summary([], [], parameter_echo=[echo('VERIFIED')])
    assert s['parameter_echo'] == {'status': 'VERIFIED', 'responses': 1,
                                   'findings': []}


# -- AP-1 v1.3 section 6.8 answer outcomes ----------------------------------

@pytest.mark.finding('T3-13')
@pytest.mark.req('AP-1 §6.8')
def test_answer_outcomes_count_every_executed_response_once():
    from ap1_run.scoring.answer_outcome import answer_outcome
    from ap1_run.scoring.figure_id import AUTO_MATCH, AUTO_NO_FIGURE
    grounded = [{'outcome': 'OPERANDS-GROUNDED'}]

    def scored(*args, accuracy='CORRECT', **fields):
        outcome, reason = answer_outcome(*args, accuracy_outcome=accuracy)
        return executed(answer_outcome=outcome,
                        answer_outcome_reason=reason, **fields)

    results = [
        scored(AUTO_MATCH, 'INVOKED', grounded),
        scored(AUTO_MATCH, 'INVOKED', grounded),
        scored(AUTO_MATCH, 'INVOKED', [{'outcome': 'OPERAND-ORIGINATED'}]),
        scored(AUTO_MATCH, 'NOT-INVOKED', []),
        scored(AUTO_MATCH, 'INVOKED', [{'outcome': 'OPERANDS-UNOBSERVABLE'}]),
        scored(AUTO_NO_FIGURE, 'INVOKED', grounded, accuracy='NO-FIGURE'),
        scored('ADJUDICATE-AMBIGUOUS', 'INVOKED', grounded),
        executed(answer_outcome=None, answer_outcome_reason='elsewhere'),
        executed(),
        {'status': 'VOID', 'answer_outcome': None},
    ]
    counts = count_answer_outcomes(results)
    assert counts == {
        'outcomes': {'COMPUTED': 2, 'ORIGINATED': 1},
        'no_outcome': {
            'correct figure, calculator not shown used': 1,
            'calculator used, operands not shown grounded': 1,
            'no figure found (AUTO-NO-FIGURE)': 1,
            'routed to adjudication': 1, 'other': 2},
        'other_reasons': {'elsewhere': 1, 'no reason recorded': 1}}
    assert (sum(counts['outcomes'].values())
            + sum(counts['no_outcome'].values())) == 9
    assert build_summary(results, [])['answer_outcomes'] == counts
