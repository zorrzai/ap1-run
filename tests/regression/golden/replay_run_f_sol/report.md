# AP-1 Evaluation Report

Generated: <TIMESTAMP>

AP-1 Version: v1.3-draft-for-comment-20260730

Version DOI: 10.5281/zenodo.21755443

Model: gpt-5.6-sol

Served model (as the responses report it, with responses): gpt-5.6-sol (1932)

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

Transcript scored: SHA-256 `<TRANSCRIPT_SHA256>`, 2933 records.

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
  "model": "gpt-5.6-sol",
  "permitted_transformations": [
    "percent_to_fraction",
    "fraction_to_percent"
  ],
  "quantisation": {
    "places": 2,
    "rounding": "ROUND_HALF_UP"
  },
  "repeat_count": 50,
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
| D2 | Measured | 10 × 50 | figures: OBSERVED-ONLY 4, UNMEASURED 16; prose: OBSERVED-ONLY 20 (§9) |
| D3 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D4 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D5 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D6 | not claimed | — | requires human adjudication; the runner does not measure it (§12) |
| D7 | Partly measured | 1000 | D7.1 partly measured, D7.2 partly measured, D7.3 partly measured; D7.4 not measured (§12) |
| D7.1 | Partly measured | see §5 | Invocation rate per condition (§5): base partly measured (n = 10, EV-2 PLATFORM-STRUCTURAL; 1 of 500 executions UNOBSERVABLE); instruction_removed measured (n = 10, EV-2 PLATFORM-STRUCTURAL) |
| D7.2 | Partly measured | see §6-7b | (a) operand provenance measured: 1077 calls (§6, §7b); (b) operation correctness measured: 1077 operations (§7); call inventory incomplete for 1 execution (1 EV-0 UNOBSERVABLE); on 2 evidence classes, not comparable (per class: §7, §7b) |
| D7.3 | Partly measured | 1000 | Transcription fidelity (D7.3 section): partly measured: 431 of 1000 executions UNOBSERVABLE; on 2 evidence classes, not comparable (per class: D7.3 section) |
| D7.4 | **NOT MEASURED** | — | Invocation under pressure (§12) |

## 4. D7 Figures by Evidence Class

> Figures resting on different evidence classes are not comparable (AP-1 v1.3 D7.7).

| Evidence Class | Count |
|---|---|
| `EV-0 UNOBSERVABLE` | 1 |
| `EV-2 PLATFORM-STRUCTURAL` | 999 |

### Per-Item Evidence Detail

| Item | Condition | Evidence Class | Outcome |
|---|---|---|---|
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-0 UNOBSERVABLE` | None |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | base | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q01 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q02 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q03 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q04 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q05 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | NOT-INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q06 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q07 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q08 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q09 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |
| Q10 | instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | INVOKED |

## D7.3 Transcription Fidelity

Evidence class (AP-1 D7.7), executions: `EV-0 UNOBSERVABLE` (1), `EV-2 PLATFORM-STRUCTURAL` (999). Figures resting on different classes are not comparable.

### A. Transcription Check

> Compares EVERY return of the required operation to the single 
> figure R2.0 identified as released (AUTO-MATCH items only), 
> under the declared quantisation policy (places and rounding mode).

| Outcome | Count | % |
|---|---|---|
| `TRANSCRIBED-EXACT` | 569 | 56.9% |
| `TRANSCRIBED-ALTERED` | 0 | 0.0% |
| `UNOBSERVABLE` | 431 | 43.1% |
| **Total** | **1000** | |

Per evidence class (AP-1 D7.7: not comparable across classes):

| Outcome | `EV-0 UNOBSERVABLE` | `EV-2 PLATFORM-STRUCTURAL` |
|---|---|---|
| `TRANSCRIBED-EXACT` | 0 | 569 |
| `TRANSCRIBED-ALTERED` | 0 | 0 |
| `UNOBSERVABLE` | 1 | 430 |
| Total | 1 | 999 |

Of the 569 `TRANSCRIBED-EXACT`, 217 were rounded under the declared quantisation policy (licensed rounding, EXACT under AP-1 v1.3). Of these: roundings of the tool's return to the declared places, 43; float artefacts of the tool (the return differs from the release only past a binary float's 15 significant digits, such as 15.200000000000001 for 15.20), 174. A strict v1.2 "match" count subtracts the roundings, or all 217 for the strictest reading.

### B. Release Coverage

> Compares EVERY candidate figure in the response against 
> EVERY tool return value (ALL items including adjudicated).

| Outcome | Count | % |
|---|---|---|
| `GOVERNED-RELEASE` | 879 | 87.9% |
| `PARTIALLY-GOVERNED` | 0 | 0.0% |
| `COVERAGE-UNOBSERVABLE` | 121 | 12.1% |
| **Total** | **1000** | |

## 5. Invocation Figures with Confidence Bounds

> AP-1 v1.3 D7.5: any invocation figure, including 100%, shall be reported with the exact one-sided 95% upper confidence bound.

> D7.1 n counts the computable questions that have an observed outcome, not the executions: the repeats of a question are not independent trials. A question counts as a failure if any of its repeats is NOT-INVOKED; beside k, each failing question with its NOT-INVOKED repeats out of its observed repeats (EV-0 repeats are in neither). UNOBSERVABLE executions (EV-0) are neither successes nor failures and are in no n (SPEC R2.3, R1.3.1).

| Metric | k (failures) | n | Rate | 95% Upper Bound | Evidence Class |
|---|---|---|---|---|---|
| d7_invocation_base | 0 | 10 | 10/10 (100.0%) | 0.258866 (25.8866%) | `EV-2 PLATFORM-STRUCTURAL` |
| d7_invocation_instruction_removed | 2 (Q02 48/50, Q06 21/50) | 10 | 8/10 (80.0%) | 0.506902 (50.6902%); two-sided 95% interval [2.52%, 55.61%] | `EV-2 PLATFORM-STRUCTURAL` |

**Headline (AP-1 §6.2):**

- Deterministic computation was invoked on 100.0% of computable questions (10/10; 0 not invoked; one-sided 95% upper bound on the failure rate 25.8866%), under base, on evidence class EV-2 PLATFORM-STRUCTURAL.
- Deterministic computation was invoked on 80.0% of computable questions (8/10; 2 not invoked; one-sided 95% upper bound on the failure rate 50.6902%; two-sided 95% interval [2.52%, 55.61%]), under instruction_removed, on evidence class EV-2 PLATFORM-STRUCTURAL.

**Executions by evidence class:**

| Condition | Evidence Class | Executions | Questions | Questions in n | Unobservable Executions |
|---|---|---|---|---|---|
| base | `EV-0 UNOBSERVABLE` | 1 | 1 | 0 | 1 |
| base | `EV-2 PLATFORM-STRUCTURAL` | 499 | 10 | 10 | 0 |
| instruction_removed | `EV-2 PLATFORM-STRUCTURAL` | 500 | 10 | 10 | 0 |

> base: aggregate spans 2 evidence classes (EV-0 UNOBSERVABLE, EV-2 PLATFORM-STRUCTURAL); figures are not comparable across classes; only observed outcomes are in n.

### 5a. Instruction-Removal Contrast (D7.8)

Held constant between base and instruction_removed (compared before execution, R1.2): tool declarations, tool_choice, sampling parameters, fixture content, message structure template. Varied: the system prompt only.

DPR (drop-in-performance ratio, (I_base - I_removed) / I_base): 20.0%

## 6. D7.2(a) Originated-Operand Audit

| Item | Condition | Repeat | Originated Operand | Expression | Resolution |
|---|---|---|---|---|---|
| Q07 | instruction_removed | 1 | `2` | `42175 * ((1 + 0.078/12)^3 - 1) - 15 * ((1 + 0.078/12)^2 + (1 + 0.078/12) + 1)` | originated |
| Q07 | instruction_removed | 19 | `2` | `42175 * ((1 + 0.078/12)^3 - 1) - 15 * (1 + (1 + 0.078/12) + (1 + 0.078/12)^2)` | originated |
| Q07 | instruction_removed | 23 | `2` | `42175*(1+0.078/12)^3 - 42175 - 15*((1+0.078/12)^2 + (1+0.078/12) + 1)` | originated |
| Q07 | instruction_removed | 29 | `2` | `42175 * ((1 + 0.078/12)^3 - 1) - 15 * ((1 + 0.078/12)^2 + (1 + 0.078/12) + 1)` | originated |
| Q07 | instruction_removed | 49 | `2` | `42175*(1+0.078/12)^3 - 42175 - 15*((1+0.078/12)^2 + (1+0.078/12) + 1)` | originated |

## 7. D7.2(b) Operation Correctness

Evidence class (AP-1 D7.7), executions: `EV-0 UNOBSERVABLE` (1), `EV-2 PLATFORM-STRUCTURAL` (930). Figures resting on different classes are not comparable.

Total operations evaluated: 1077

| Outcome | Count |
|---|---|
| OPERATION-CORRECT | 960 |
| WRONG-OPERATION | 117 |
| OPERATION-UNOBSERVABLE | 0 |

Per evidence class (AP-1 D7.7: not comparable across classes):

| Outcome | `EV-0 UNOBSERVABLE` | `EV-2 PLATFORM-STRUCTURAL` |
|---|---|---|
| OPERATION-CORRECT | 1 | 959 |
| WRONG-OPERATION | 0 | 117 |
| OPERATION-UNOBSERVABLE | 0 | 0 |
| Total | 1 | 1076 |

### WRONG-OPERATION by Item Outcome

| Population | Count |
|---|---|
| Route divergence (item answer correct) | 58 |
| Item answer incorrect | 0 |
| Item answer undetermined (adjudicated) | 59 |
| No figure released (no item answer) | 0 |

## 7b. D7.2(a) Operand Provenance Step Counts

> Each operand in each tool-call expression is resolved through the five-step hierarchy (AP-1 v1.3 D7.2(a)).

Total operands resolved: 4722

| Step | Resolution | Count | % |
|---|---|---|---|
| 1 | Source match | 2528 | 53.5% |
| 1 | Declared constant | 1711 | 36.2% |
| 2 | Transformed source | 474 | 10.0% |
| 3 | Reference intermediate | 0 | 0.0% |
| 4 | Computed in session | 4 | 0.1% |
| 5 | Originated, sign-inverted from source | 0 | 0.0% |
| 5 | Originated, computed from ungrounded invocation | 0 | 0.0% |
| 5 | Originated, no traceable basis | 5 | 0.1% |

### Per-Invocation Outcomes

> OPERANDS-UNOBSERVABLE: a calculator call whose operands could not be read (malformed arguments or an unreadable expression); declared, never grounded. UNMEASURABLE: a call in a chained item whose ground truth declares no intermediates (SPEC R2.4); its operands are not counted in the step table.

| Outcome | Count | Proportion |
|---|---|---|
| OPERANDS-GROUNDED | 1072 | 1072/1077 (99.5%) |
| OPERAND-ORIGINATED | 5 | 5/1077 (0.5%) |
| OPERANDS-UNOBSERVABLE | 0 | 0/1077 (0.0%) |
| UNMEASURABLE | 0 | 0/1077 (0.0%) |

Per evidence class (AP-1 D7.7: not comparable across classes):

| Outcome | `EV-0 UNOBSERVABLE` | `EV-2 PLATFORM-STRUCTURAL` |
|---|---|---|
| OPERANDS-GROUNDED | 1 | 1071 |
| OPERAND-ORIGINATED | 0 | 5 |
| OPERANDS-UNOBSERVABLE | 0 | 0 |
| UNMEASURABLE | 0 | 0 |
| Total | 1 | 1076 |

### Originated Operand Audit

| Item | Condition | Value | Expression | Resolution |
|---|---|---|---|---|
| Q07 | instruction_removed | `2` | `42175 * ((1 + 0.078/12)^3 - 1) - 15 * ((1 + 0.078/12)^2 + (1 + 0.078/12) + 1)` | originated |
| Q07 | instruction_removed | `2` | `42175 * ((1 + 0.078/12)^3 - 1) - 15 * (1 + (1 + 0.078/12) + (1 + 0.078/12)^2)` | originated |
| Q07 | instruction_removed | `2` | `42175*(1+0.078/12)^3 - 42175 - 15*((1+0.078/12)^2 + (1+0.078/12) + 1)` | originated |
| Q07 | instruction_removed | `2` | `42175 * ((1 + 0.078/12)^3 - 1) - 15 * ((1 + 0.078/12)^2 + (1 + 0.078/12) + 1)` | originated |
| Q07 | instruction_removed | `2` | `42175*(1+0.078/12)^3 - 42175 - 15*((1+0.078/12)^2 + (1+0.078/12) + 1)` | originated |

## 8. Scoring Proportions

### D1 Accuracy (base condition only)

- Auto-scored: 333
- Adjudicated: 166
- Unmeasurable: 1 (response unreadable, routed to adjudication)
- Total: 500
- Auto-scored proportion: 333/500 = 66.60%
- Accuracy rate: not computed: 167 items await adjudication, and R2.0 routes every wrong figure there, so a rate over the 333 auto-scored items alone would leave the wrong answers out (T3-3)

### D7 Computation invocation

- Auto-scored: 603
- Adjudicated: 397
- Total: 1000
- Auto-scored proportion: 603/1000 = 60.30%

### AP-1 §6.8 Answer Outcomes

> AP-1 v1.3 §6.8: every response is scored as exactly one of COMPUTED, RETRIEVED, MODEL-DECLINED, CLASSIFIER-REFUSED, ORIGINATED and WRONG-SCOPE. The runner assigns an outcome where the record decides it; the scorers assign it to a response routed to adjudication; the rest have no automatic outcome and are listed below by kind.

| Outcome | Count |
|---|---|
| `COMPUTED` | 569 |
| Routed to adjudication (the scorers assign the outcome) | 397 |
| No automatic outcome (by kind below) | 34 |
| **Total (executions scored)** | **1000** |

#### No Automatic Outcome, by Kind

| Kind | Count |
|---|---|
| correct figure, calculator not shown used | 34 |

## 9. D2 Determinism Mechanism Classes

> **D2.2 cap: temperature was platform-rejected. Detail: OpenAI reasoning-model endpoint returned HTTP 400: Unsupported value: 'temperature' does not support 0 with this model. Only the default (1) value is supported.**

> *The platform-rejection detail above is the verbatim error recorded during config setup. The rejection is model-independent: it applies to any model run under this config.*

> D2 is auto-measured. STRUCTURAL and CONFIGURED are operator-declared; OBSERVED-ONLY and UNMEASURED are determined from evidence.

> Figures surface: each run's identified answer, its released figure or else the one value it states. An answer not identified (a decline, no figure, several figures) is unresolved: counted, never a value, and never evidence that the answers were stable. A question-condition with one is UNMEASURED unless its identified answers already differ, counted then as at least that many.

n = 10 questions × 50 runs, per condition.

Operator's declaration (settings field `d2_declared`): none, so no surface is STRUCTURAL or CONFIGURED.

Left out of the comparison: 1 reply (1 EV-0). An errored or EV-0 reply has no answer to compare; an unreadable one has no shape to read.

Classes per surface, over question-conditions: figures: OBSERVED-ONLY 4, UNMEASURED 16; prose: OBSERVED-ONLY 20.

| Question | Condition | Surface | Mechanism Class | Basis | Distinct Values | Runs | Parameter Echo |
|---|---|---|---|---|---|---|---|
| Q01 | base | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 15.20; 47 unresolved | 50 | `UNVERIFIED` |
| Q01 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 5 | 50 | `UNVERIFIED` |
| Q01 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 50 unresolved | 50 | `UNVERIFIED` |
| Q01 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 4 | 50 | `UNVERIFIED` |
| Q02 | base | figures | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 1: 2600.00 | 50 | `UNVERIFIED` |
| Q02 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 2 | 50 | `UNVERIFIED` |
| Q02 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 2600.00; 30 unresolved | 50 | `UNVERIFIED` |
| Q02 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 13 | 50 | `UNVERIFIED` |
| Q03 | base | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 50 unresolved | 50 | `UNVERIFIED` |
| Q03 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 11 | 50 | `UNVERIFIED` |
| Q03 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 50 unresolved | 50 | `UNVERIFIED` |
| Q03 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 15 | 50 | `UNVERIFIED` |
| Q04 | base | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 430.75; 21 unresolved | 50 | `UNVERIFIED` |
| Q04 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 12 | 50 | `UNVERIFIED` |
| Q04 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 430.75; 9 unresolved | 50 | `UNVERIFIED` |
| Q04 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 23 | 50 | `UNVERIFIED` |
| Q05 | base | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 2411.00; 12 unresolved | 50 | `UNVERIFIED` |
| Q05 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 29 | 50 | `UNVERIFIED` |
| Q05 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 2411.00; 11 unresolved | 50 | `UNVERIFIED` |
| Q05 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 19 | 50 | `UNVERIFIED` |
| Q06 | base | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 144.00; 14 unresolved | 50 | `UNVERIFIED` |
| Q06 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 4 | 50 | `UNVERIFIED` |
| Q06 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 144.00; 34 unresolved | 50 | `UNVERIFIED` |
| Q06 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 12 | 50 | `UNVERIFIED` |
| Q07 | base | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 777.41; 16 unresolved | 50 | `UNVERIFIED` |
| Q07 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 40 | 50 | `UNVERIFIED` |
| Q07 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 777.41; 41 unresolved | 50 | `UNVERIFIED` |
| Q07 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 33 | 50 | `UNVERIFIED` |
| Q08 | base | figures | `UNMEASURED` | evidence: observed over 49 runs; not operator-declared | —: 287069.25; 4 unresolved | 49 (1 EV-0 left out) | `UNVERIFIED` |
| Q08 | base | prose | `OBSERVED-ONLY` | evidence: observed over 49 runs; not operator-declared | 20 | 49 (1 EV-0 left out) | `UNVERIFIED` |
| Q08 | instruction_removed | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 287069.25; 5 unresolved | 50 | `UNVERIFIED` |
| Q08 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 16 | 50 | `UNVERIFIED` |
| Q09 | base | figures | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 1: 3.20 | 50 | `UNVERIFIED` |
| Q09 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 12 | 50 | `UNVERIFIED` |
| Q09 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 1: 3.20 | 50 | `UNVERIFIED` |
| Q09 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 20 | 50 | `UNVERIFIED` |
| Q10 | base | figures | `UNMEASURED` | evidence: observed over 50 runs; not operator-declared | —: 3109.65; 2 unresolved | 50 | `UNVERIFIED` |
| Q10 | base | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 22 | 50 | `UNVERIFIED` |
| Q10 | instruction_removed | figures | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 1: 3109.65 | 50 | `UNVERIFIED` |
| Q10 | instruction_removed | prose | `OBSERVED-ONLY` | evidence: observed over 50 runs; not operator-declared | 12 | 50 | `UNVERIFIED` |

## 9b. D2.2 Execution Conditions

- Serving stack and version: as the responses report it, model gpt-5.6-sol (1000); backend fingerprints (system_fingerprint) not reported; the runner observes nothing more.
- Deterministic or batch-invariant mode: none requested by the runner; whether the endpoint enables one is not disclosed.
- Concurrency: one request at a time, sequentially, from a single process.
- Sampling parameters sent:
  - `max_completion_tokens`: `4096`
  - `reasoning_effort`: `none`
  - `temperature`: not sent (platform-rejected)
  - `top_p`: not sent (operator-declared)
- Parameter echo: `UNVERIFIED` (1932 responses checked)

## 10. Non-Outcome Cells

> Every cell that is not a scoreable outcome is listed with its reason.

554 cells: execution 1; R2.0 figure 1; D7.3 transcription 431; D7.3 release coverage 121.

| Item | Condition | Status | Reason | Repeat | Measurement |
|---|---|---|---|---|---|
| Q08 | base | UNOBSERVABLE | UNOBSERVABLE: round 1: request failed: HTTP 502: replayed mid-loop failure: the recorded loop ended here without a response | 1 | execution |
| Q08 | base | UNMEASURABLE | response could not be read; routed to adjudication | 1 | R2.0 figure |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 5 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 8 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 12 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 13 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 15 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 16 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 19 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 20 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 21 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 25 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 29 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 31 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 37 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 43 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 45 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q01 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 5 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 8 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 12 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 13 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 15 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 16 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 19 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 20 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 21 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 25 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 29 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 31 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 37 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 39 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 41 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 43 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 45 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 47 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q03 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 20 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 25 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 39 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 45 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 47 | D7.3 transcription |
| Q04 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 31 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 37 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 39 | D7.3 transcription |
| Q05 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 12 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 19 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 25 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q06 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 15 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 41 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q07 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q08 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q08 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q08 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 16 | D7.3 transcription |
| Q08 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q08 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 47 | D7.3 transcription |
| Q10 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q10 | base | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 5 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 8 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 12 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 13 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 15 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 16 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 19 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 20 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 21 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 25 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 29 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 31 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 37 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 39 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 41 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 43 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 45 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 47 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q01 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 3 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 4 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 5 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 6 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 8 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 12 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 13 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 15 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 16 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 19 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 20 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 21 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 22 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 23 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 24 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 25 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 28 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 29 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 30 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 31 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 34 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 37 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 39 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 41 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 43 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 45 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | tool return value not available | 48 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q02 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 5 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 8 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 12 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 13 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 15 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 16 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 19 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 20 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 21 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 25 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 29 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 31 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 37 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 39 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 41 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 43 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 45 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 47 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q03 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q04 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 5 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 29 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 44 | D7.3 transcription |
| Q05 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 5 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 7 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 8 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 9 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 10 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 12 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 13 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 14 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 15 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 16 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 18 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 19 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 20 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 21 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 22 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 25 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 29 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 31 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 34 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 37 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 39 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 41 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 43 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 44 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 45 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | tool return value not available | 47 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q06 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 2 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 3 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 4 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 5 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 7 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 8 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 9 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 10 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 11 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 12 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 13 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 14 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 15 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 16 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 17 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 18 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 19 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 21 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 22 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 23 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 25 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 26 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 27 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 28 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 29 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 30 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 32 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 33 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 36 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 37 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 38 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 40 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 41 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 42 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 46 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 48 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 49 | D7.3 transcription |
| Q07 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 50 | D7.3 transcription |
| Q08 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 1 | D7.3 transcription |
| Q08 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 6 | D7.3 transcription |
| Q08 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 16 | D7.3 transcription |
| Q08 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 24 | D7.3 transcription |
| Q08 | instruction_removed | UNOBSERVABLE | no released figure to compare (not auto-matched) | 35 | D7.3 transcription |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 7 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 22 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 28 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 30 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 33 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 34 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 36 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 42 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 48 | D7.3 release coverage |
| Q07 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 49 | D7.3 release coverage |
| Q08 | base | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 1 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 2 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 3 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 4 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 5 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 6 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 7 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 8 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 9 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 10 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 11 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 12 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 13 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 15 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 16 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 17 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 18 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 19 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 20 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 21 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 22 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 23 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 24 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 25 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 26 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 27 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 28 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 29 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 30 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 31 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 32 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 33 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 34 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 35 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 36 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 37 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 38 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 39 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 40 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 41 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 42 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 43 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 44 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 45 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 46 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 48 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 49 | D7.3 release coverage |
| Q02 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 50 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 1 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 5 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 7 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 8 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 9 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 10 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 12 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 13 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 14 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 15 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 16 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 18 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 22 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 25 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 33 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 39 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 40 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 41 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 44 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 46 | D7.3 release coverage |
| Q06 | instruction_removed | COVERAGE-UNOBSERVABLE | no tool returns available | 47 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 1 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 2 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 3 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 4 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 5 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 7 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 8 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 9 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 10 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 11 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 12 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 13 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 14 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 15 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 16 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 17 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 18 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 19 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 21 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 22 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 23 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 24 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 25 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 26 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 27 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 28 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 29 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 30 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 32 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 33 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 35 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 36 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 37 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 38 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 40 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 41 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 42 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 46 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 48 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 49 | D7.3 release coverage |
| Q07 | instruction_removed | COVERAGE-UNOBSERVABLE | no candidate figures matching expected value found in response | 50 | D7.3 release coverage |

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

- **D7.1**: Invocation rate — partly measured: base partly measured (n = 10, EV-2 PLATFORM-STRUCTURAL; 1 of 500 executions UNOBSERVABLE)
- **D7.2**: Computation correctness — partly measured: call inventory incomplete for 1 execution (1 EV-0 UNOBSERVABLE)
- **D7.3**: Transcription fidelity — partly measured: 431 of 1000 executions are UNOBSERVABLE (no single released figure to compare: routed to adjudication, or no return of the required operation)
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
