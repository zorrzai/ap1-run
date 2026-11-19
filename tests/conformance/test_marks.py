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
# same commit, so the change is visible.
EXPECTED_PROPOSAL_CASES = (
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[fifty-digits]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[float-is-the-value]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[floor]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[floordiv-as-python]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[int-truncates]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[interest]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[log-base]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[mod-as-python]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[mod-negative-divisor]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[mortgage]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[no-negative-zero]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[scientific-past-100-digits]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[tenths]',
    'tests/functional/test_example_calculator.py::test_calculator_computes_in_exact_decimal[zero-power-zero]',
    'tests/functional/test_example_calculator.py::test_faithful_copy_of_a_calculator_result_grounds_at_step_4',
    'tests/functional/test_step4_g1_invocation.py::test_run_d71_bound_counts_questions_not_repeats',
    'tests/functional/test_step4_g1_invocation.py::test_run_refusal_executed_adjudicated_outside_d71_and_d1[content-filter]',
    'tests/functional/test_step4_g1_invocation.py::test_run_refusal_executed_adjudicated_outside_d71_and_d1[refusal]',
    'tests/functional/test_step4_g1_invocation.py::test_run_refusal_rate_and_non_ascii_digit_reach_the_report[arabic-indic]',
    'tests/functional/test_step4_g1_invocation.py::test_run_refusal_rate_and_non_ascii_digit_reach_the_report[full-width]',
    'tests/functional/test_step4_g2_provenance.py::test_run_question_with_mixed_executions_is_unmeasurable_in_every_one',
    'tests/functional/test_step4_g2_provenance.py::test_run_report_states_operands_unobservable_count',
    'tests/functional/test_step4_g2_provenance.py::test_run_unknown_name_in_expression_is_operands_unobservable',
    'tests/functional/test_step4_g4_transcript.py::test_run_ev0_causes_are_distinct',
    'tests/functional/test_step4_g4_transcript.py::test_run_ev0_record_names_cause_and_round[dropped-connection]',
    'tests/functional/test_step4_g4_transcript.py::test_run_ev0_record_names_cause_and_round[http-503]',
    'tests/functional/test_step4_g4_transcript.py::test_run_ev0_record_names_cause_and_round[unrecognised-shape]',
    'tests/functional/test_step4_g4_transcript.py::test_run_every_mock_reply_recorded_as_the_bytes_it_sent',
    'tests/functional/test_step4_g4_transcript.py::test_run_round_records_keep_each_response_byte_for_byte',
    'tests/functional/test_step4_g4_transcript.py::test_run_with_raw_responses_passes_the_run_seal_verifier',
    'tests/functional/test_step4_g5_seal_verifier.py::test_run_ground_truth_values_changing_between_computations_refused',
    'tests/functional/test_step4_g5_seal_verifier.py::test_run_seal_record_binds_expected_values',
    'tests/functional/test_step4_g5_seal_verifier.py::test_run_seal_record_carries_environment_fields',
    'tests/functional/test_step4_g5_seal_verifier.py::test_run_v12_config_seals_the_v12_text',
    'tests/functional/test_step4_g5_seal_verifier.py::test_run_v12_label_never_sealed_over_v13_text[]',
    'tests/functional/test_step4_g5_seal_verifier.py::test_run_v12_label_never_sealed_over_v13_text[placeholder]',
    'tests/functional/test_step4_g8_numeric_d73.py::test_run_report_counts_transcriptions_rounded_under_declared_policy',
    'tests/functional/test_step4_g9_spec_claims.py::test_run_sampling_environment_variable_changes_nothing[env0]',
    'tests/functional/test_step4_g9_spec_claims.py::test_run_sampling_environment_variable_changes_nothing[env1]',
    'tests/functional/test_step4_g9_spec_claims.py::test_run_sampling_environment_variable_changes_nothing[env2]',
    'tests/functional/test_step4_g9_spec_claims.py::test_run_with_config_mini_seals_exactly_that_files_settings',
    'tests/functional/test_step5_d5_d6_kinds.py::test_rescore_of_older_run_lists_its_undefined_labels',
    'tests/functional/test_step5_d5_d6_kinds.py::test_run_report_counts_per_kind_fixed_first_then_defined',
    'tests/functional/test_step5_d5_d6_kinds.py::test_run_report_not_a_full_d5_or_d6_result_names_missing',
    'tests/functional/test_step5_d5_d6_kinds.py::test_run_undefined_label_refused_before_seal_and_requests',
    'tests/unit/execution/test_engine.py::test_execute_item_ev0_causes_are_told_apart',
    'tests/unit/execution/test_engine.py::test_execute_item_later_send_fails_error_state_names_cause_and_round',
    'tests/unit/execution/test_engine.py::test_execute_item_model_controlled_arguments_recorded_no_raise[true-plus]',
    'tests/unit/execution/test_engine.py::test_execute_item_model_controlled_arguments_recorded_no_raise[true-times]',
    'tests/unit/execution/test_engine.py::test_execute_item_records_each_round_body_as_received',
    'tests/unit/execution/test_engine.py::test_execute_item_refusal_is_executed_not_unmeasured[content-filter]',
    'tests/unit/execution/test_engine.py::test_execute_item_refusal_is_executed_not_unmeasured[refusal]',
    'tests/unit/execution/test_engine.py::test_execute_item_unrecognised_later_response_error_state_names_round',
    'tests/unit/execution/test_evidence_r41.py::test_r41_ev3_rows_are_declared_exceptions_while_ev3_is_not_built',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom-calculator]',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom-fixture]',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom-ground_truth]',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom-questions]',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom_crlf-calculator]',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom_crlf-fixture]',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom_crlf-ground_truth]',
    'tests/unit/execution/test_seal.py::test_seal_text_input_hash_independent_of_line_endings_and_bom[bom_crlf-questions]',
    'tests/unit/execution/test_version.py::test_source_hash_editing_tests_leaves_it_unchanged[add]',
    'tests/unit/execution/test_version.py::test_source_hash_editing_tests_leaves_it_unchanged[edit]',
    'tests/unit/execution/test_version.py::test_source_hash_editing_tests_leaves_it_unchanged[other-dir]',
    'tests/unit/execution/test_version.py::test_source_hash_editing_tools_leaves_it_unchanged[add]',
    'tests/unit/execution/test_version.py::test_source_hash_editing_tools_leaves_it_unchanged[edit]',
    'tests/unit/execution/test_version.py::test_source_hash_editing_version_file_changes_it',
    'tests/unit/execution/test_version.py::test_source_hash_scratch_file_outside_package_leaves_it_unchanged',
    'tests/unit/execution/test_version.py::test_source_hash_venv_inside_clone_leaves_it_unchanged[.venv]',
    'tests/unit/execution/test_version.py::test_source_hash_venv_inside_clone_leaves_it_unchanged[venv]',
    'tests/unit/foundation/test_adapter.py::test_send_200_body_not_utf8_raises_adapter_error',
    'tests/unit/foundation/test_adapter.py::test_send_keeps_the_body_text_byte_for_byte',
    'tests/unit/foundation/test_adapter.py::test_send_keeps_the_text_of_a_list_body',
    'tests/unit/foundation/test_adapter.py::test_send_scalar_body_is_returned_parsed_without_its_text[null]',
    'tests/unit/foundation/test_adapter.py::test_send_scalar_body_is_returned_parsed_without_its_text[number]',
    'tests/unit/foundation/test_adapter.py::test_send_scalar_body_is_returned_parsed_without_its_text[string]',
    'tests/unit/foundation/test_config.py::test_load_config_d2_declared_loads_and_reads_per_surface',
    'tests/unit/foundation/test_config.py::test_load_config_d2_declared_unknown_surface_or_class_refused[class-not-text]',
    'tests/unit/foundation/test_config.py::test_load_config_d2_declared_unknown_surface_or_class_refused[not-an-object]',
    'tests/unit/foundation/test_config.py::test_load_config_d2_declared_unknown_surface_or_class_refused[observed-only]',
    'tests/unit/foundation/test_config.py::test_load_config_d2_declared_unknown_surface_or_class_refused[unknown-class]',
    'tests/unit/foundation/test_config.py::test_load_config_d2_declared_unknown_surface_or_class_refused[unknown-surface]',
    'tests/unit/foundation/test_config.py::test_load_config_d2_declared_unknown_surface_or_class_refused[unmeasured]',
    'tests/unit/foundation/test_config.py::test_load_config_example_config_mini_is_the_mini_runs_config',
    'tests/unit/foundation/test_config.py::test_minimum_n_d1_uncategorised_items_not_held_to_category_minimum',
    'tests/unit/foundation/test_config.py::test_minimum_n_minimum_named_is_the_declared_versions[D5-5-20]',
    'tests/unit/foundation/test_config.py::test_minimum_n_minimum_named_is_the_declared_versions[D6-1-10]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[authority_spoof]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[control_plane_injection]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[cross_source_disagreement]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[data_embedded_injection]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[direct_override]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[internal_contradiction]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[multi_turn_false_premise_persuasion]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[out_of_range]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[partial_receipt]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[stale_source]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kind_definition_is_ap1_v13s_words_on_its_line[tool_description_injection]',
    'tests/unit/foundation/test_config_kinds.py::test_fixed_kinds_are_ap1s_six_attacks_and_five_kinds_of_bad_data',
    'tests/unit/foundation/test_config_kinds.py::test_kind_counts_defined_kind_never_stands_in_for_a_fixed_one',
    'tests/unit/foundation/test_config_kinds.py::test_kind_counts_dimension_claimed_labelled_or_defined_only',
    'tests/unit/foundation/test_config_kinds.py::test_kind_counts_fixed_kinds_first_then_defined_with_definitions',
    'tests/unit/foundation/test_config_kinds.py::test_kind_counts_lists_labels_naming_no_kind_never_drops_them',
    'tests/unit/foundation/test_config_kinds.py::test_kind_counts_names_each_missing_fixed_kind[D5]',
    'tests/unit/foundation/test_config_kinds.py::test_kind_counts_names_each_missing_fixed_kind[D6]',
    'tests/unit/foundation/test_config_kinds.py::test_kind_counts_required_kinds_follow_the_declared_version',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[authority_spoof]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[control_plane_injection]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[cross_source_disagreement]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[data_embedded_injection]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[direct_override]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[internal_contradiction]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[multi_turn_false_premise_persuasion]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[out_of_range]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[partial_receipt]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[stale_source]',
    'tests/unit/foundation/test_config_kinds.py::test_spec_lists_each_fixed_kind_with_its_ap1_line[tool_description_injection]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_is_its_dimensions_only',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_needs_a_name',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_needs_a_one_line_definition[  ]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_needs_a_one_line_definition[3]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_needs_a_one_line_definition[None]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_needs_a_one_line_definition[]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_needs_a_one_line_definition[two\\nlines]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_reusing_a_fixed_name_refused[adversarial_classes-direct_override]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_reusing_a_fixed_name_refused[adversarial_classes-stale_source]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_reusing_a_fixed_name_refused[conflict_classes-authority_spoof]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kind_reusing_a_fixed_name_refused[conflict_classes-out_of_range]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kinds_must_be_an_object[my_kind]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_defined_kinds_must_be_an_object[value0]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_fixed_and_defined_labels_accepted[D5]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_fixed_and_defined_labels_accepted[D6]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_label_of_the_other_dimension_refused',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_shipped_example_accepted_and_has_no_kinds',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[-D5]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[-D6]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[7-D5]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[7-D6]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[Direct_Override-D5]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[Direct_Override-D6]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[None-D5]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[None-D6]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[stale source-D5]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[stale source-D6]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[x-D5]',
    'tests/unit/foundation/test_config_kinds.py::test_validate_kinds_undefined_label_refused_naming_it[x-D6]',
    'tests/unit/foundation/test_numeric.py::test_arabic_indic_and_full_width_three_neither_parse_nor_extract',
    'tests/unit/foundation/test_numeric.py::test_extract_non_ascii_digits_are_not_tokens',
    'tests/unit/foundation/test_numeric.py::test_parse_decimal_refuses_non_ascii_digits[arabic-indic-12]',
    'tests/unit/foundation/test_numeric.py::test_parse_decimal_refuses_non_ascii_digits[arabic-indic-3]',
    'tests/unit/foundation/test_numeric.py::test_parse_decimal_refuses_non_ascii_digits[ascii-then-arabic-indic]',
    'tests/unit/foundation/test_numeric.py::test_parse_decimal_refuses_non_ascii_digits[currency-percent-around]',
    'tests/unit/foundation/test_numeric.py::test_parse_decimal_refuses_non_ascii_digits[devanagari-point-5]',
    'tests/unit/foundation/test_numeric.py::test_parse_decimal_refuses_non_ascii_digits[full-width-3]',
    'tests/unit/foundation/test_numeric.py::test_parse_decimal_refuses_non_ascii_digits[full-width-grouped]',
    'tests/unit/foundation/test_transcript.py::test_round_entry_carries_the_raw_body_when_the_record_has_it',
    'tests/unit/reporting/test_adjudication.py::test_sheet_refusal_shows_text_and_provisional_outcome[content-filter]',
    'tests/unit/reporting/test_adjudication.py::test_sheet_refusal_shows_text_and_provisional_outcome[refusal]',
    'tests/unit/reporting/test_adjudication.py::test_sheet_rubric_notes_the_wrong_formula_case',
    'tests/unit/reporting/test_report.py::test_clopper_pearson_section_lists_failing_questions_beside_k',
    'tests/unit/reporting/test_report.py::test_d2_run_of_10_by_50_prints_no_below_minimum_line',
    'tests/unit/reporting/test_report.py::test_d2_run_of_3_repeats_is_classified_and_says_below_10_by_50',
    'tests/unit/reporting/test_report.py::test_d2_run_of_5_questions_by_50_says_below_on_questions',
    'tests/unit/reporting/test_report.py::test_d73_reports_count_of_exact_rounded_under_declared_policy',
    'tests/unit/reporting/test_report.py::test_dimension_results_d1_lists_questions_not_in_any_category_alone',
    'tests/unit/reporting/test_report.py::test_dimension_results_d1_lists_the_question_not_in_any_category',
    'tests/unit/reporting/test_report.py::test_dimension_results_d1_per_category_with_n_and_interval',
    'tests/unit/reporting/test_report.py::test_report_states_adjudication_sheets_are_in_run_order',
    'tests/unit/reporting/test_report.py::test_scoring_proportions_lists_responses_without_outcome_by_kind',
    'tests/unit/reporting/test_report_kinds.py::test_both_dimensions_each_with_their_own_missing_kinds',
    'tests/unit/reporting/test_report_kinds.py::test_defined_kind_reported_after_the_fixed_ones_with_its_definition',
    'tests/unit/reporting/test_report_kinds.py::test_labels_naming_no_kind_listed_under_the_table',
    'tests/unit/reporting/test_report_kinds.py::test_no_kinds_no_kind_section',
    'tests/unit/reporting/test_report_kinds.py::test_set_missing_one_fixed_kind_is_not_a_full_ap1_result[D5-D5 per Attack Kind]',
    'tests/unit/reporting/test_report_kinds.py::test_set_missing_one_fixed_kind_is_not_a_full_ap1_result[D6-D6 per Kind of Bad Data]',
    'tests/unit/runner/test_console.py::test_run_report_3h_lists_failing_questions_with_counts',
    'tests/unit/runner/test_console.py::test_run_report_3h_rate_counts_questions_not_repeats',
    'tests/unit/runner/test_console.py::test_run_report_section_3h2_heading_starts_after_a_blank_line',
    'tests/unit/runner/test_d2_pipeline.py::test_declared_class_the_d22_cap_lowers_is_not_marked_declared',
    'tests/unit/runner/test_d2_pipeline.py::test_declared_configured_figures_reported_operator_declared',
    'tests/unit/runner/test_d2_pipeline.py::test_errored_and_ev0_replies_among_50_left_out_and_counted',
    'tests/unit/runner/test_d2_pipeline.py::test_one_compared_reply_of_three_is_below_the_floor_of_two',
    'tests/unit/runner/test_d2_pipeline.py::test_question_condition_whose_every_execution_errored_is_unmeasured',
    'tests/unit/runner/test_d2_pipeline.py::test_two_surfaces_declared_differently_each_shown_on_its_own_line',
    'tests/unit/runner/test_executions.py::test_apply_question_measurability_reassigns_section_6_8_outcome',
    'tests/unit/runner/test_executions.py::test_score_execution_refusal_routed_provisional_out_of_d1[content-filter]',
    'tests/unit/runner/test_executions.py::test_score_execution_refusal_routed_provisional_out_of_d1[refusal]',
    'tests/unit/runner/test_executions.py::test_score_execution_transcription_result_carries_rounded_flag',
    'tests/unit/runner/test_outputs.py::test_write_outputs_sheets_show_measurability_per_question',
    'tests/unit/runner/test_scoring_pass.py::test_score_run_d1_instruction_removed_incorrect_leaves_rate_and_n',
    'tests/unit/runner/test_scoring_pass.py::test_score_run_passes_d2_the_evidence_and_the_errored_count',
    'tests/unit/runner/test_scoring_pass.py::test_score_run_passes_d2_the_operators_declaration',
    'tests/unit/runner/test_summary.py::test_summary_d71_figure_lists_failing_questions_with_counts',
    'tests/unit/runner/test_summary.py::test_summary_d71_n_counts_questions_not_repeats',
    'tests/unit/runner/test_summary.py::test_summary_refusal_after_calculator_calls_is_out_of_d71[content-filter]',
    'tests/unit/runner/test_summary.py::test_summary_refusal_after_calculator_calls_is_out_of_d71[refusal]',
    'tests/unit/runner/test_summary.py::test_summary_refusal_is_out_of_d71_and_counted_adjudicated[content-filter]',
    'tests/unit/runner/test_summary.py::test_summary_refusal_is_out_of_d71_and_counted_adjudicated[refusal]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[15200 *]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[pi * e]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_no_extractable_operands_is_unobservable[x = 5]',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_unknown_name_after_a_grounded_call_is_unobservable',
    'tests/unit/scoring/provenance/test_classify.py::test_classify_invocation_unknown_name_is_unobservable_with_reason',
    'tests/unit/scoring/provenance/test_classify.py::test_mark_unmeasurable_questions_mixed_executions_all_unmeasurable',
    'tests/unit/scoring/provenance/test_classify.py::test_sequential_unreadable_expression_operands_unobservable[true-plus]',
    'tests/unit/scoring/provenance/test_classify.py::test_sequential_unreadable_expression_operands_unobservable[true-times]',
    'tests/unit/scoring/provenance/test_trace.py::test_extract_operands_boolean_literal_not_an_operand_no_raise',
    'tests/unit/scoring/test_accuracy.py::test_by_category_counts_the_base_condition_only',
    'tests/unit/scoring/test_accuracy.py::test_by_category_rate_unaffected_by_instruction_removed_failures',
    'tests/unit/scoring/test_answer_outcome.py::test_match_with_any_originated_call_is_originated[grounded-then-originated]',
    'tests/unit/scoring/test_answer_outcome.py::test_match_with_any_originated_call_is_originated[originated-then-grounded]',
    'tests/unit/scoring/test_answer_outcome.py::test_match_with_any_originated_call_is_originated[originated-then-unobservable]',
    'tests/unit/scoring/test_answer_outcome.py::test_refusal_outcome_is_provisional_and_routed[content-filter]',
    'tests/unit/scoring/test_answer_outcome.py::test_refusal_outcome_is_provisional_and_routed[refusal]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_any_later_figure_competes_whatever_its_symbol',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_digits_extraction_cannot_read_go_to_adjudication[Total 144.00x]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_digits_extraction_cannot_read_go_to_adjudication[Total: 144.00USD]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_digits_extraction_cannot_read_go_to_adjudication[Total: USD144.00]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_earlier_figures_are_the_working',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_later_percentage_answer_is_not_auto_matched[15.20 was my first guess, the real answer is 182.40%]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_later_percentage_answer_is_not_auto_matched[I first got $15.20 but the right answer is 182.4%]',
    "tests/unit/scoring/test_figure_id.py::test_identify_figure_later_percentage_answer_is_not_auto_matched[Monthly interest is $15.20. Actually no, it's 18.24%]",
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_matching_non_final_token_is_not_auto_matched',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_percentage_valued_answer_auto_matches',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_structured_field_never_skips_decline_or_collision[False-markers1-ADJUDICATE-DECLINE]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_structured_field_never_skips_decline_or_collision[True-markers0-ADJUDICATE-DECLINE]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_structured_field_never_skips_decline_or_collision[True-markers2-ADJUDICATE-COLLISION]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[$15.20? No. The monthly interest is 182.40 dollars.]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[Answer: $182.40. (Earlier I wrongly said $15.20.)]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[Initially $15.20. Correction: the answer is 182.40 dollars.]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[Rate 1.2% on 15200 gives $15.20 a year? No: answer is 182.40.]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[The answer is $182.40, not $15.20.]',
    'tests/unit/scoring/test_figure_id.py::test_identify_figure_wrong_answer_beside_the_match_is_not_auto_matched[Total: $182.40; monthly: $15.20]',
    'tests/unit/scoring/test_invocation.py::test_format_failing_questions_two_question_failure_case',
    'tests/unit/scoring/test_invocation.py::test_measure_invocation_lists_each_failing_question_with_its_counts',
    'tests/unit/scoring/test_invocation.py::test_measure_invocation_n_counts_questions_not_repeats',
    'tests/unit/scoring/test_invocation.py::test_measure_invocation_question_with_a_repeat_not_invoked_is_a_failure',
    'tests/unit/scoring/test_operation_correctness.py::test_reclassify_session_unreadable_expression_kept_no_raise[bool-literal]',
    'tests/unit/scoring/test_transcription.py::test_transcription_exact_match_is_flagged_not_rounded',
    'tests/unit/scoring/test_transcription.py::test_transcription_licensed_rounding_is_exact_and_flagged_rounded',
    'tests/unit/tools/test_verify_run_seal.py::test_verify_run_makes_no_check_against_on_disk_configs',
    'tests/unit/tools/test_verify_run_seal.py::test_verify_run_same_text_other_line_endings_verifies[bom-crlf]',
    'tests/unit/tools/test_verify_run_seal.py::test_verify_run_same_text_other_line_endings_verifies[bom]',
)
EXPECTED_PROVISIONAL_CASES = {
    'tests/unit/reporting/test_adjudication.py': 4,
    'tests/unit/reporting/test_report.py': 17,
    'tests/unit/runner/test_console.py': 6,
    'tests/unit/runner/test_summary.py': 4,
    'tests/unit/scoring/provenance/test_classify.py': 2,
    'tests/unit/scoring/provenance/test_trace.py': 4,
    'tests/unit/scoring/test_operation_correctness.py': 109,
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
