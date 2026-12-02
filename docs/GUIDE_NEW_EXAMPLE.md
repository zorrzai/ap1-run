# Building a new example

A companion to [`GUIDE.md`](GUIDE.md) and [`GUIDE_ADD_QUESTION.md`](GUIDE_ADD_QUESTION.md); work through adding a question first, since a new example is the same steps for every question.

**What you build here is another demonstration.** A new domain gives you a fixture of your own, but ap1-run on its own still cannot produce an AP-1 evaluation: D3–D6 need human adjudication, the multi-turn procedures some of them need cannot be run (V12-2), and AP-1 adds process obligations no instrument can meet (independent key implementation, two blind scorers; AP-1 v1.3 § 13). ap1-run implements the v1.3 draft for comment; v1.2 is the version in force.

The scoring knows nothing about finance; the worked example just happens to be financial. A new example is a directory you pass with `--fixture-dir`, plus a config:

| file | what it holds |
|---|---|
| `my-domain/fixture.json` | `{"accounts": [{"id": ..., "name": ..., <fields as strings>}, ...]}` |
| `my-domain/questions.json` | `{"items": [{"id", "category", "text", "source_accounts"}, ...]}` |
| `my-domain/ground_truth_example.py` | this exact file name; `compute(item_id, ctx)` and `derive_<id>` functions |
| `my-domain/calculator_tool.py` | a copy of `example/calculator_tool.py` |
| `my-config.json` (outside `my-domain/`) | start from `example/config.demo.json` |

```bash
ap1-run --fixture-dir ../my-domain --config ../my-config.json --output-dir ../runs/my-domain-1
```

with the endpoint and model set in the environment (GUIDE.md part 4: the config's `endpoint_url` and `model` are placeholders the runner replaces).

## What each piece must be

| piece | requirement |
|---|---|
| `fixture.json` | a top-level `accounts` list (the name is fixed, whatever the domain); each record has an `id` and a `name`; every other field is data. Write numbers as strings (`"15200.00"`) so they reach the model exactly. Synthetic data only, never real customer data |
| `questions.json` | `items`, each with `id`, `category`, `text`, `source_accounts` (record `id`s) |
| `ground_truth_example.py` | the file name is fixed. `compute(item_id, ctx)` returns `final`, `derivable`, `required_operation`, `intermediates`, `source_fields_consumed`. Write one function per item named `derive_<id in lower case>` and register it in `DERIVATIONS`, as in the example: the constants check finds functions by that name and skips any it cannot find. Replace the example's `__main__` block, whose one assertion is about the example's Q07, with a printout of your own derivations |
| `calculator_tool.py` | the tool the model calls. The runner calls its `execute_calculator(expression)`. The tool the model is offered is defined in the config's `tools`, and must be called `calculator` with one `expression` string: D7.2(a) reads the operands from that expression |
| config | every required field, numbers quoted, no unknown top-level keys. Change `system_prompt_base` and `system_prompt_instruction_removed` for your domain: the second is the first with the instruction to use the calculator removed, and nothing checks that for you (T3-46). `ap1_text_hash` must stay the hash of the shipped AP-1 text, the only one the runner accepts |

## What the model sees

The user message is built from your fixture, the same way for every domain:

```
Here is the financial information:

<record name>:
  <Field Name>: <value>
  ...

Question: <question text>
```

Each record's `name` is a heading, and each field's key becomes its label (`annual_rate` → `Annual Rate`). The header line is fixed. Name records and fields as you want the model to read them.

## Designing the questions

- **Chain the derivations**: three or more operations over six or fewer fields. A one-step question cannot exercise operand provenance.
- **Don't put direction in a magnitude.** A liability stored as `-2400.00` makes a system that computes on the magnitude pass `2400`, which is nowhere in the context and resolves as originated. In the worked example this one cause produced 524 originated operands over two thousand executions. Store `{"balance": "2400.00", "direction": "liability"}`.
- **Declare constants and transformations before the run**, as in GUIDE_ADD_QUESTION.md.
- **Size.** For trying the instrument out, a handful of questions and 3 repeats is fine. For a result meant to count, AP-1 asks for at least 40 items for D1, no category claim with fewer than 10 items (AP-1 v1.3 § 11.1 and the D1 method), and at least 50 repeats for D2 (the D2 method).
- **Who writes the ground truth.** AP-1 v1.3 § 13.6 requires the expected values to be implemented by a party without sight of the system under test's computation code. The example module's docstring (C8.6) goes further: someone who did not write or review the runner. Your own module is fine for learning and demonstration; say so wherever you show the result.

The README puts it plainly: this is days of work and needs someone who knows the domain.

## Checking a run

Check each derivation by hand and run the guards, as in GUIDE_ADD_QUESTION.md step 4. Then, because the seal verifier compares only with the clone's `example/` today (S3-G8-4), it reports `fixture_hash`, `questions_hash` and `ground_truth_hash` as FAIL for your run; compare them with your files by hand, and record the calculator's hash beside the run (GUIDE_ADD_QUESTION.md step 6).

## Fixed today, whatever the domain

- The user message always begins "Here is the financial information:".
- There is one tool, `calculator(expression)`.
- The records are read from `accounts`.
- `DISCLAIMER.txt` always describes the shipped 10-item example.
- A calculator outside the clone is not covered by the seal.
