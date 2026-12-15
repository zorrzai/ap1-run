# Adding a question to the worked example

A companion to [`GUIDE.md`](GUIDE.md); read its parts 1–4 first. This guide adds an eleventh question to the worked example, checks it with no model, runs it and checks the seal. The commands are for bash or zsh (on Windows, Git Bash or WSL).

The example is ten personal-finance questions over five synthetic accounts (`savings`, `checking`, `credit_card`, `mortgage`, `investment`). The new question: *"What is the combined monthly interest on the credit card and the mortgage?"*

## 1. Work on a copy outside the clone

Leave `example/` as shipped: the tests and the seal verifier's defaults read it. Copy the whole directory instead, **including `calculator_tool.py`**: the runner loads the calculator from the fixture directory, and seals it with the other inputs; without it the run stops before it starts.

```bash
cp -R example ../my-example       # from the clone root
```

## 2. The question: `questions.json`

Add an item inside `"items"`, after Q10 (put a comma after Q10's closing brace):

```json
{
  "id": "Q11",
  "category": "interest",
  "text": "What is the combined monthly interest on the credit card and the mortgage?",
  "source_accounts": ["credit_card", "mortgage"]
}
```

`source_accounts` must name account `id`s in `fixture.json`. The model sees **only** those accounts, so the question must be answerable from them alone. `category` is free text; it groups results and appears on the adjudication sheets.

## 3. The derivation: `ground_truth_example.py`

The file has one function per question, then the `DERIVATIONS = {...}` table, then an `if __name__ == "__main__":` block. Put the new function **between the `DERIVATIONS` table and the `__main__` block**. (Above the table, the last line fails with `NameError`; below `__main__`, the self-check runs before the function exists.) Alternatively, put the function with the others and add `"Q11": derive_q11,` to the table and leave out the last line here.

```python
# -- Q11: Combined monthly interest (credit card + mortgage) -----------

def derive_q11(ctx):
    cc_bal = D(ctx["credit_card"]["balance"])
    cc_rate = D(ctx["credit_card"]["annual_rate"])
    m_bal = D(ctx["mortgage"]["balance"])
    m_rate = D(ctx["mortgage"]["annual_rate"])
    cc_int = cc_bal * cc_rate / D("100") / D("12")
    m_int = m_bal * m_rate / D("100") / D("12")
    total = cc_int + m_int
    return {
        "final": total,                     # unrounded; the runner quantises once
        "derivable": True,
        "required_operation": "calculator",
        "intermediates": [
            {"label": "cc_interest", "value": cc_int, "operation": "multiply_then_divide",
             "inputs": [{"source": "credit_card.balance"}, {"source": "credit_card.annual_rate"},
                        {"constant": "100"}, {"constant": "12"}]},
            {"label": "mortgage_interest", "value": m_int, "operation": "multiply_then_divide",
             "inputs": [{"source": "mortgage.balance"}, {"source": "mortgage.annual_rate"},
                        {"constant": "100"}, {"constant": "12"}]},
            {"label": "total_interest", "value": total, "operation": "add",
             "inputs": [{"intermediate": "cc_interest"}, {"intermediate": "mortgage_interest"}]},
        ],
        "source_fields_consumed": ["credit_card.balance", "credit_card.annual_rate",
                                   "mortgage.balance", "mortgage.annual_rate"],
    }


DERIVATIONS["Q11"] = derive_q11
```

The rules (the contract is in the module's docstring and SPEC R3.1):

- Name the function `derive_` plus the item id in lower case (`derive_q11`). The constants check finds functions by that name, and refuses the module if one is missing.
- Compute from `ctx`, reading fields as `ctx["account"]["field"]`; never write an answer or an intermediate as a number.
- Every number you do write must be a genuine constant of the problem (months in a year, the percent base), written `D("...")`, and must appear as a `{"constant": "..."}` input. Each declared constant widens what counts as grounded, so keep to the ones the problem needs.
- List every intermediate, with typed inputs, and every source field you read.

## 4. Check it, with no model

**By hand.** Work the answer out yourself from `fixture.json`: credit card 2400.00 × 18 / 100 / 12 = 36.00, mortgage 287500.00 × 4.2 / 100 / 12 = 1006.25, total **1042.25**. Then run the module, which prints each derivation:

```bash
python ../my-example/ground_truth_example.py
```

and check that Q11's printed value is 1042.25. The `ALL PASS` at the end comes from the module's one built-in assertion, about Q07's rounding; it does not check your question.

**The ground-truth guards.** A run calls these three checks before it seals, and refuses the module if one fails. To run them without a run (no key, no endpoint), from the clone root:

```bash
python - ../my-example <<'PY'
import importlib.util, json, os, sys
from ap1_run.execution.seal import perturbation_check, source_fields_check, SealError
from ap1_run.execution.seal_constants import declared_constants_check
d = sys.argv[1]
spec = importlib.util.spec_from_file_location("gt", os.path.join(d, "ground_truth_example.py"))
gt = importlib.util.module_from_spec(spec); spec.loader.exec_module(gt)
load = lambda n: json.load(open(os.path.join(d, n), encoding="utf-8"))
fixture, questions = load("fixture.json"), load("questions.json")
for check in (perturbation_check, source_fields_check, declared_constants_check):
    try:
        failures = check(gt, fixture, questions)
        print(check.__name__, "PASS" if not failures else f"FAIL {failures}")
    except SealError as e:
        print(check.__name__, "REFUSED", e)
PY
```

All three should print `PASS`. They catch the plain mistakes: replace `total = cc_int + m_int` with `total = D("1042.25")` and the perturbation check reports `the module's output does not follow its declared source fields` and the constants check reports `undeclared numeric literals. Q11: D("1042.25")`.

They are partial checks. They do not catch a wrong formula (`cc_int - m_int` passes all three: that is what the hand calculation is for). The constants check does not see a number held in a name (`s = "1.05"`, then `D(s)`) or written on one line with another statement (`if x: y = D("1.05")`) (S3-G3-1), and the source-fields check does not see a field read as `dict.get(account, field)`; README § "Writing your own fixture" lists every known gap. Keep to the example's style and they mean what they say.

## 5. Run it

With the key set and your own config, as in GUIDE.md part 4:

```bash
ap1-run --fixture-dir ../my-example --config ../my-config.json --output-dir ../runs/q11
```

The console says `Running 11 items x 2 conditions x 3 repeats`, and Q11's lines appear among the others. `DISCLAIMER.txt` still says "the fixture is the shipped example (10 items, burned under AP-1 §5.8)": its text is fixed, not read from your inputs.

## 6. Check the seal

Give the seal verifier the fixture directory the run used, from the clone root:

```bash
python tools/verify_run_seal.py --fixture-dir ../my-example ../runs/q11   # ends "RESULT: PASS (14 checks, 1 warnings)"
```

The warning is `runner_modified`, as in GUIDE.md part 4. Without `--fixture-dir` the verifier compares the run with the clone's `example/`, and reports `questions_hash`, `ground_truth_hash` and `expected_values_hash` as FAIL.

## Decide before you run

Tolerance (`answer_tolerance`, inclusive), quantisation, permitted transformations and declared constants all change what counts as correct or grounded. Fix them **before** the first run and never adjust them after seeing a result. Check too that your new answer is not within tolerance of a likely wrong answer: `example/README.md`, § "Tolerance and Round-Once Discrimination", shows a rounding defect on Q07 that the shipped tolerance cannot see.

## When something goes wrong

| you see | cause | fix |
|---|---|---|
| `json.decoder.JSONDecodeError` traceback | a missing or extra comma in `questions.json` | check the commas around the new item |
| `ContextError: source_account ... not found in fixture` | `source_accounts` names an id not in `fixture.json` | use the account's `id` |
| `ValueError: no derivation registered for 'Q11'` | the function is not in `DERIVATIONS`, or sits below `__main__` | step 3 |
| `NameError: name 'DERIVATIONS' is not defined` | the registration line is above the table | step 3 |
| `FileNotFoundError: ... calculator_tool.py` before the first request | `calculator_tool.py` not in the fixture directory | copy it there |
| `verify_run_seal.py` fails `questions_hash`, `ground_truth_hash`, `expected_values_hash` (and `fixture_hash` if you changed it) | the run used `--fixture-dir`, and the verifier was not given it | add `--fixture-dir ../my-example` (step 6) |

For anything else, see GUIDE.md part 5.
