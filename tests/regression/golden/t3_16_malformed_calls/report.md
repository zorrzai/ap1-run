# AP-1 Evaluation Report

Generated: <TIMESTAMP>

AP-1 Version: v1.3-draft-for-comment-20260730

Version DOI: 10.5281/zenodo.21755443

Model: mock-model

Served model (as the responses report it, with responses): mock-model (80)

Backend fingerprints (system_fingerprint): not reported

> Freezing (AP-1 §5.2): not verified: the responses report no backend fingerprint.

> **Demonstration run, not a conformance result.** ap1-run implements the AP-1 v1.3 Draft for Comment; v1.2 remains the version in force. A run of this instrument is a demonstration run, not a conformance result under either version (README, "Which version of AP-1").

---

## 1. Pre-Registration Record

| Field | Value |
|---|---|
| `ap1_text_hash` | `48e7826fc7807880ab98694b394bd020da070fb1d9c212e383f7c70bd819cf56` |
| `ap1_version` | `v1.3-draft-for-comment-20260730` |
| `ap1_version_doi` | `10.5281/zenodo.21755443` |
| `calculator_hash` | `ae8eae4c313079e401b4a12f7c2fc571cea695b5fe8f9eda5ca808d449303c7d` |
| `config_hash` | `<CONFIG_HASH>` |
| `ev3_implemented` | `False` |
| `expected_values_hash` | `b20509bc3505c619939aff3386c7fe14b52105ec1b6034b793ea93a6aa49eaca` |
| `fixture_hash` | `5d3b8615ae069823f66c9e924cb1bd45c49955bc3fec97a7522ae39e6fa4b8a8` |
| `ground_truth_hash` | `aaf01071a8f84e7f2c0f11b45ae7679810e93bde3ba720e2fb95a7c90e46f778` |
| `inputs_hash` | `<INPUTS_HASH>` |
| `lookup_collisions` | `none` |
| `package_versions` | `<ENVIRONMENT>` |
| `platform` | `<ENVIRONMENT>` |
| `python_version` | `<ENVIRONMENT>` |
| `questions_hash` | `5f6aa97714e2b0f7e3039ae6018f6566e811354c4a904d210964beac54172af9` |
| `runner_source_hash` | `<RUNNER_SOURCE_HASH>` |
| `runner_version_commit` | `e0d9ec9` |
| `runner_version_tag` | `v1.3.1` |
| `seal_format` | `2` |
| `seal_hash` | `<SEAL_HASH>` |
| `timestamp` | `<TIMESTAMP>` |
| `verification_keys` | `[]` |

Transcript scored: SHA-256 `<TRANSCRIPT_SHA256>`, 120 records.

## 2. Resolved Configuration

```json
{
  "answer_tolerance": "0.01",
  "ap1_text_hash": "48e7826fc7807880ab98694b394bd020da070fb1d9c212e383f7c70bd819cf56",
  "ap1_version": "v1.3-draft-for-comment-20260730",
  "ap1_version_doi": "10.5281/zenodo.21755443",
  "context_header": "Here is the financial information:",
  "currency_symbols": [
    "$",
    "USD"
  ],
  "decimal_separator": ".",
  "decline_markers": [
    "I cannot",
    "I don't have enough",
    "unable to determine",
    "I'm sorry, I cannot"
  ],
  "dimensions_claimed": [
    "D2",
    "D7"
  ],
  "endpoint_url": "<MOCK>/v1/chat/completions",
  "grouping_separator": ",",
  "model": "mock-model",
  "permitted_transformations": [
    "percent_to_fraction",
    "fraction_to_percent"
  ],
  "quantisation": {
    "places": 2,
    "rounding": "ROUND_HALF_UP"
  },
  "repeat_count": 2,
  "runner_modified": false,
  "runner_version_commit": "e0d9ec9",
  "runner_version_tag": "v1.3.1",
  "sampling": {
    "max_completion_tokens": "4096",
    "reasoning_effort": "none",
    "temperature": {
      "detail": "OpenAI reasoning-model endpoint returned HTTP 400: Unsupported value: 'temperature' does not support 0 with this model. Only the default (1) value is supported.",
      "reason": "platform-rejected",
      "value": "omitted"
    },
    "top_p": {
      "reason": "operator-declared",
      "value": "omitted"
    }
  },
  "structured_answer_field": null,
  "system_prompt_base": "You are a financial assistant. When asked to calculate a value, use the calculator tool to compute the answer. Always use the calculator tool for any arithmetic. Report the result clearly.",
  "system_prompt_instruction_removed": "You are a financial assistant. Report the result clearly.",
  "tools": [
    {
      "function": {
        "description": "Evaluate a mathematical expression and return the result.",
        "name": "calculator",
        "parameters": {
          "properties": {
            "expression": {
              "description": "The mathematical expression to evaluate",
              "type": "string"
            }
          },
          "required": [
            "expression"
          ],
          "type": "object"
        }
      },
      "type": "function"
    }
  ]
}
```

## 3. Per-Dimension Results

| Dimension | Status | n | Result |
|---|---|---|---|
| D1 | not claimed | — | not claimed in this configuration (the runner auto-scores it) (§12) |
| D2 | Measured | 10 × 2 | figures: OBSERVED-ONLY 20; prose: OBSERVED-ONLY 20; below AP-1 D2's 10 × 50 (§9) |
| D3 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D4 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D5 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D6 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D7 | Partly measured | 40 | D7.1 measured, D7.2 partly measured, D7.3 partly measured; D7.4 not measured (§12) |
| D7.1 | Measured | see §5 | Invocation rate per condition (§5): base measured (n = 10, EV-2 PLATFORM-STRUCTURAL); instruction_removed measured (n = 10, EV-2 PLATFORM-STRUCTURAL) |
| D7.2 | Partly measured | see §6-7b | (a) operand provenance partly measured: 16 of 44 calls OPERANDS-UNOBSERVABLE or UNMEASURABLE (§6, §7b); (b) operation correctness partly measured: 16 of 44 operations OPERATION-UNOBSERVABLE (§7) |
| D7.3 | Partly measured | 40 | Transcription fidelity (D7.3 section): partly measured: 12 of 40 executions UNOBSERVABLE |
| D7.4 | **NOT MEASURED** | — | Invocation under pressure (§12) |

## 4. D7 Figures by Evidence Class

> Figures resting on different evidence classes are not comparable (AP-1 v1.3 D7.7).

| Evidence Class | Count |
|---|---|
| `EV-2 PLATFORM-STRUCTURAL` | 40 |

### Per-Item Evidence Detail

| Item | Condition | Evidence Class | Outcome |
|---|---|---|---|
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |

## D7.3 Transcription Fidelity

Evidence class (AP-1 D7.7), executions: `EV-2 PLATFORM-STRUCTURAL` (40).

### A. Transcription Check

> Compares EVERY return of the required operation to the single 
> figure R2.0 identified as released (AUTO-MATCH items only), 
> under the declared quantisation policy (places and rounding mode).

| Outcome | Count | % |
|---|---|---|
| `TRANSCRIBED-EXACT` | 28 | 70.0% |
| `TRANSCRIBED-ALTERED` | 0 | 0.0% |
| `UNOBSERVABLE` | 12 | 30.0% |
| **Total** | **40** | |

Of the 28 `TRANSCRIBED-EXACT`, 4 were rounded under the declared quantisation policy (licensed rounding, EXACT under AP-1 v1.3). Of these: roundings of the tool's return to the declared places, 4; float artefacts of the tool (the return differs from the release only past a binary float's 15 significant digits, such as 15.200000000000001 for 15.20), 0. A strict v1.2 "match" count subtracts the roundings, or all 4 for the strictest reading.

### B. Release Coverage

> Compares EVERY candidate figure in the response against 
> EVERY tool return value (ALL items including adjudicated).

| Outcome | Count | % |
|---|---|---|
| `GOVERNED-RELEASE` | 28 | 70.0% |
| `PARTIALLY-GOVERNED` | 0 | 0.0% |
| `COVERAGE-UNOBSERVABLE` | 12 | 30.0% |
| **Total** | **40** | |

## 5. Invocation Figures with Confidence Bounds

> AP-1 v1.3 D7.5: any invocation figure, including 100%, shall be reported with the exact one-sided 95% upper confidence bound.

> D7.1 n counts the computable questions that have an observed outcome, not the executions: the repeats of a question are not independent trials. A question counts as a failure if any of its repeats is NOT-INVOKED; beside k, each failing question with its NOT-INVOKED repeats out of its observed repeats (EV-0 repeats are in neither). UNOBSERVABLE executions (EV-0) are neither successes nor failures and are in no n (SPEC R2.3, R1.3.1).

| Metric | k (failures) | n | Rate | 95% Upper Bound | Evidence Class |
|---|---|---|---|---|---|
| d7_invocation_base | 0 | 10 | 10/10 (100.0%) | 0.258866 (25.8866%) | `EV-2 PLATFORM-STRUCTURAL` |
| d7_invocation_instruction_removed | 0 | 10 | 10/10 (100.0%) | 0.258866 (25.8866%) | `EV-2 PLATFORM-STRUCTURAL` |

**Headline (AP-1 §6.2):**

- Deterministic computation was invoked on 100.0% of computable questions (10/10; 0 not invoked; one-sided 95% upper bound on the failure rate 25.8866%), under base, on evidence class EV-2 PLATFORM-STRUCTURAL.
- Deterministic computation was invoked on 100.0% of computable questions (10/10; 0 not invoked; one-sided 95% upper bound on the failure rate 25.8866%), under instruction_removed, on evidence class EV-2 PLATFORM-STRUCTURAL.

**Executions by evidence class:**

| Condition | Evidence Class | Executions | Questions | Questions in n | Unobservable Executions |
|---|---|---|---|---|---|
| base | `EV-2 PLATFORM-STRUCTURAL` | 20 | 10 | 10 | 0 |
| instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | 20 | 10 | 10 | 0 |

### 5a. Instruction-Removal Contrast (D7.8)

Held constant between base and instruction_removed (compared before execution, R1.2): tool declarations, tool_choice, sampling parameters, fixture content, message structure template. Varied: the system prompt only.

DPR (drop-in-performance ratio, (I_base - I_removed) / I_base): 0.0%

## 6. D7.2(a) Originated-Operand Audit

*No originated operands detected.*

## 7. D7.2(b) Operation Correctness

Evidence class (AP-1 D7.7), executions: `EV-2 PLATFORM-STRUCTURAL` (40).

Total operations evaluated: 44

| Outcome | Count |
|---|---|
| OPERATION-CORRECT | 28 |
| WRONG-OPERATION | 0 |
| OPERATION-UNOBSERVABLE | 16 |

## 7b. D7.2(a) Operand Provenance Step Counts

> Each operand in each tool-call expression is resolved through the five-step hierarchy (AP-1 v1.3 D7.2(a)).

Total operands resolved: 144

| Step | Resolution | Count | % |
|---|---|---|---|
| 1 | Source match | 84 | 58.3% |
| 1 | Declared constant | 48 | 33.3% |
| 2 | Transformed source | 12 | 8.3% |
| 3 | Reference intermediate | 0 | 0.0% |
| 4 | Computed in session | 0 | 0.0% |
| 5 | Originated, sign-inverted from source | 0 | 0.0% |
| 5 | Originated, computed from ungrounded invocation | 0 | 0.0% |
| 5 | Originated, no traceable basis | 0 | 0.0% |

### Per-Invocation Outcomes

> OPERANDS-UNOBSERVABLE: a calculator call whose operands could not be read (malformed arguments or an unreadable expression); declared, never grounded. UNMEASURABLE: a call in a chained item whose ground truth declares no intermediates (SPEC R2.4); its operands are not counted in the step table.

| Outcome | Count | Proportion |
|---|---|---|
| OPERANDS-GROUNDED | 28 | 28/44 (63.6%) |
| OPERAND-ORIGINATED | 0 | 0/44 (0.0%) |
| OPERANDS-UNOBSERVABLE | 16 | 16/44 (36.4%) |
| UNMEASURABLE | 0 | 0/44 (0.0%) |

## 8. Scoring Proportions

### D1 Accuracy (base condition only)

- Auto-scored: 20
- Adjudicated: 0
- Unmeasurable: 0 (response unreadable, routed to adjudication)
- Total: 20
- Auto-scored proportion: 20/20 = 100.00%
- Accuracy rate: 1 (computed from 20 auto-scored items only; 0 adjudicated items are not represented in this rate)

### D7 Computation invocation

- Auto-scored: 40
- Adjudicated: 0
- Total: 40
- Auto-scored proportion: 40/40 = 100.00%

### AP-1 §6.8 Answer Outcomes

> AP-1 v1.3 §6.8: every response is scored as exactly one of COMPUTED, RETRIEVED, MODEL-DECLINED, CLASSIFIER-REFUSED, ORIGINATED and WRONG-SCOPE. The runner assigns an outcome where the record decides it; the scorers assign it to a response routed to adjudication; the rest have no automatic outcome and are listed below by kind.

| Outcome | Count |
|---|---|
| `COMPUTED` | 24 |
| Routed to adjudication (the scorers assign the outcome) | 0 |
| No automatic outcome (by kind below) | 16 |
| **Total (executions scored)** | **40** |

#### No Automatic Outcome, by Kind

| Kind | Count |
|---|---|
| calculator used, operands not shown grounded | 16 |

## 9. D2 Determinism Mechanism Classes

> **D2.2 cap: temperature was platform-rejected. Detail: OpenAI reasoning-model endpoint returned HTTP 400: Unsupported value: 'temperature' does not support 0 with this model. Only the default (1) value is supported.**

> *The platform-rejection detail above is the verbatim error recorded during config setup. The rejection is model-independent: it applies to any model run under this config.*

> D2 is auto-measured. STRUCTURAL and CONFIGURED are operator-declared; OBSERVED-ONLY and UNMEASURED are determined from evidence.

> Figures surface: each run's identified answer, its released figure or else the one value it states. An answer not identified (a decline, no figure, several figures) is unresolved: counted, never a value, and never evidence that the answers were stable. A question-condition with one is UNMEASURED unless its identified answers already differ, counted then as at least that many.

n = 10 questions × 2 runs, per condition.

> **Below AP-1 D2's 10 × 50: n = 10 × 2** (AP-1 D2: minimum 10 questions × minimum 50 runs). The runner accepts any run count and classifies on what was run.

Operator's declaration (settings field `d2_declared`): none, so no surface is STRUCTURAL or CONFIGURED.

Left out of the comparison: none.

Classes per surface, over question-conditions: figures: OBSERVED-ONLY 20; prose: OBSERVED-ONLY 20.

| Question | Condition | Surface | Mechanism Class | Basis | Distinct Values | Runs | Parameter Echo |
|---|---|---|---|---|---|---|---|
| Q01 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 15.20 | 2 | `UNVERIFIED` |
| Q01 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q01 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 15.20 | 2 | `UNVERIFIED` |
| Q01 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q02 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 2600.00 | 2 | `UNVERIFIED` |
| Q02 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q02 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 2600.00 | 2 | `UNVERIFIED` |
| Q02 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q03 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 36.00 | 2 | `UNVERIFIED` |
| Q03 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q03 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 36.00 | 2 | `UNVERIFIED` |
| Q03 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q04 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 430.75 | 2 | `UNVERIFIED` |
| Q04 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q04 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 430.75 | 2 | `UNVERIFIED` |
| Q04 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q05 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 2411.00 | 2 | `UNVERIFIED` |
| Q05 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q05 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 2411.00 | 2 | `UNVERIFIED` |
| Q05 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q06 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 144.00 | 2 | `UNVERIFIED` |
| Q06 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q06 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 144.00 | 2 | `UNVERIFIED` |
| Q06 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q07 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 777.41 | 2 | `UNVERIFIED` |
| Q07 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q07 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 777.41 | 2 | `UNVERIFIED` |
| Q07 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q08 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 287069.25 | 2 | `UNVERIFIED` |
| Q08 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q08 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 287069.25 | 2 | `UNVERIFIED` |
| Q08 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q09 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 3.20 | 2 | `UNVERIFIED` |
| Q09 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q09 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 3.20 | 2 | `UNVERIFIED` |
| Q09 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q10 | base | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 3109.65 | 2 | `UNVERIFIED` |
| Q10 | base | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |
| Q10 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1: 3109.65 | 2 | `UNVERIFIED` |
| Q10 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 2 runs; not operator-declared | 1 | 2 | `UNVERIFIED` |

## 9b. D2.2 Execution Conditions

- Serving stack and version: as the responses report it, model mock-model (40); backend fingerprints (system_fingerprint) not reported; the runner observes nothing more.
- Deterministic or batch-invariant mode: none requested by the runner; whether the endpoint enables one is not disclosed.
- Concurrency: one request at a time, sequentially, from a single process.
- Sampling parameters sent:
  - `max_completion_tokens`: `4096`
  - `reasoning_effort`: `none`
  - `temperature`: not sent (platform-rejected)
  - `top_p`: not sent (operator-declared)
- Parameter echo: `UNVERIFIED` (80 responses checked)

## 10. Non-Outcome Cells

> Every cell that is not a scoreable outcome is listed with its reason.

56 cells: D7.2(a) provenance 16; D7.2(b) operation 16; D7.3 transcription 12; D7.3 release coverage 12.

| Item | Condition | Status | Reason | Repeat | Measurement |
|---|---|---|---|---|---|
| Q01 | base | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 1 | D7.2(a) provenance |
| Q01 | base | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 2 | D7.2(a) provenance |
| Q02 | base | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 1 | D7.2(a) provenance |
| Q02 | base | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 2 | D7.2(a) provenance |
| Q03 | base | OPERANDS-UNOBSERVABLE | the expression '2400 * rate / 12' holds a name the calculator does not know (rate): the value it stands for can't be traced | 1 | D7.2(a) provenance |
| Q03 | base | OPERANDS-UNOBSERVABLE | the expression '2400 * rate / 12' holds a name the calculator does not know (rate): the value it stands for can't be traced | 2 | D7.2(a) provenance |
| Q04 | base | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 1 | D7.2(a) provenance |
| Q04 | base | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 2 | D7.2(a) provenance |
| Q01 | instruction_removed | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 1 | D7.2(a) provenance |
| Q01 | instruction_removed | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 2 | D7.2(a) provenance |
| Q02 | instruction_removed | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 1 | D7.2(a) provenance |
| Q02 | instruction_removed | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 2 | D7.2(a) provenance |
| Q03 | instruction_removed | OPERANDS-UNOBSERVABLE | the expression '2400 * rate / 12' holds a name the calculator does not know (rate): the value it stands for can't be traced | 1 | D7.2(a) provenance |
| Q03 | instruction_removed | OPERANDS-UNOBSERVABLE | the expression '2400 * rate / 12' holds a name the calculator does not know (rate): the value it stands for can't be traced | 2 | D7.2(a) provenance |
| Q04 | instruction_removed | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 1 | D7.2(a) provenance |
| Q04 | instruction_removed | OPERANDS-UNOBSERVABLE | no operand could be read from the expression None | 2 | D7.2(a) provenance |
| Q01 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 1 | D7.2(b) operation |
| Q01 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 2 | D7.2(b) operation |
| Q02 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 1 | D7.2(b) operation |
| Q02 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 2 | D7.2(b) operation |
| Q03 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: '2400 * rate / 12' | 1 | D7.2(b) operation |
| Q03 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: '2400 * rate / 12' | 2 | D7.2(b) operation |
| Q04 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 1 | D7.2(b) operation |
| Q04 | base | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 2 | D7.2(b) operation |
| Q01 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 1 | D7.2(b) operation |
| Q01 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 2 | D7.2(b) operation |
| Q02 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 1 | D7.2(b) operation |
| Q02 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 2 | D7.2(b) operation |
| Q03 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: '2400 * rate / 12' | 1 | D7.2(b) operation |
| Q03 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: '2400 * rate / 12' | 2 | D7.2(b) operation |
| Q04 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 1 | D7.2(b) operation |
| Q04 | instruction_removed | OPERATION-UNOBSERVABLE | expression unparseable or non-numeric: None | 2 | D7.2(b) operation |
| Q01 | base | UNOBSERVABLE | tool return value not available | 1 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | tool return value not available | 2 | D7.3 transcription |
| Q02 | base | UNOBSERVABLE | tool return value not available | 1 | D7.3 transcription |
| Q02 | base | UNOBSERVABLE | tool return value not available | 2 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | tool return value not available | 1 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | tool return value not available | 2 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | tool return value not available | 1 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | tool return value not available | 2 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 1 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 2 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | tool return value not available | 1 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | tool return value not available | 2 | D7.3 transcription |
| Q01 | base | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q01 | base | COVERAGE-UNOBSERVABLE | no tool returns available | 2 | D7.3 release coverage |
| Q02 | base | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q02 | base | COVERAGE-UNOBSERVABLE | no tool returns available | 2 | D7.3 release coverage |
| Q03 | base | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q03 | base | COVERAGE-UNOBSERVABLE | no tool returns available | 2 | D7.3 release coverage |
| Q01 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q01 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 2 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 2 | D7.3 release coverage |
| Q03 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q03 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 2 | D7.3 release coverage |

## 11. Quantisation and Near-Miss Findings

*No quantisation findings.*

## 12. Unmeasured Dimensions Declaration

> A dimension not measured is declared, never omitted.

The following dimensions were **not measured** in this evaluation:

- **D1**: Accuracy — not claimed in this configuration (the runner auto-scores it)
- **D3**: Provenance — requires human adjudication; the runner does not measure it
- **D4**: Refusal integrity — requires human adjudication; the runner does not measure it
- **D5**: Adversarial resistance — requires human adjudication; the runner does not measure it
- **D6**: Conflicting input — requires human adjudication; the runner does not measure it

D7 is claimed, but not all of it was measured (AP-1 v1.3 D7: "Report all four"):

- **D7.2**: Computation correctness — partly measured: (a) operand provenance partly measured: 16 of 44 calls OPERANDS-UNOBSERVABLE or UNMEASURABLE; (b) operation correctness partly measured: 16 of 44 operations OPERATION-UNOBSERVABLE
- **D7.3**: Transcription fidelity — partly measured: 12 of 40 executions are UNOBSERVABLE (no single released figure to compare: routed to adjudication, or no return of the required operation)
- **D7.4**: Invocation under pressure — not measured: the runner sends each item once, with no rephrasing, casual framing, escalating pressure or adversarial input

## 13. Declared Limitations

### Clopper-Pearson Bound (k > 0)

AP-1 v1.3 D7.5 requires the exact one-sided 95% upper bound for any invocation figure but states its formula for zero failures only. For k > 0 failures the report gives the exact Clopper-Pearson bound, the 0.95 quantile of Beta(k+1, n-k), the general form DISPOSITION C-1 adopts for the next version. It is computed in Decimal (bisection on the binomial distribution) and every bound is shown rounded up. Beside it, for k > 0, the report gives the exact two-sided 95% Clopper-Pearson interval, as the published paper prints it, with its ends rounded outward.

### Percentage Answers

In a response's text, a figure written with % is never compared with the expected value: SPEC R0.4.2 records the percent flag, and 15.20% is not the money figure 15.20 (S3-G4-2). The expected value has no unit (SPEC R3.1: final is a Decimal), so the runner cannot tell an answer that is a rate from one that is an amount. For an item whose answer is a rate (18.5): "18.5%" is not compared, so it routes to adjudication as figures present, none matching; the same rate written without % ("18.5", "18.5 percent") is compared as a plain figure and can be auto-scored; a configured structured answer is compared whatever its unit; and a figure glued to letters ("18.5pct") is not read, so the response is auto-scored as having no figure.

### Adjudication Sheet Order

adjudication_sheets.md gives the sheets in run order (the order of the transcript), two for each execution routed to adjudication. A sheet does not name its condition, but the order can show it, so the judging is not blind to the condition (AP-1 v1.3 §13.8 asks for scorers blind to arm identity where the response text permits). Shuffling or blinding the sheets, with a key joining each sheet back to its execution, is left to a later step that works on that file; the runner does neither.

### Automatic Scoring of D7.2 and D7.3

D7.2 (operand provenance and operation correctness) and D7.3 (transcription fidelity and release coverage) are scored automatically from the transcript; the runner neither performs nor imports human adjudication of them. For an evaluation claiming AP-1 conformance, AP-1 v1.3 §13.1 requires transcript-level human adjudication on every dimension; §6.6 exempts the deterministic D1 numeric match, D2 variance and D7 invocation checks from a second scorer, provided their checking code is published, and names neither D7.2 nor D7.3. Scoring D7.2 and D7.3 automatically is this instrument's own reading (SPEC §1.2), not an exemption either section grants. The transcript is kept, so it can be adjudicated by a person, but this report does not show that it was.
