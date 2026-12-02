# Adding a question to the worked example

A companion to [`GUIDE.md`](GUIDE.md); read its parts 1–4 first. This guide adds an eleventh question to the worked example, checks it with no model, runs it and checks the seal. The commands are for bash or zsh (on Windows, Git Bash or WSL).

The example is ten personal-finance questions over five synthetic accounts (`savings`, `checking`, `credit_card`, `mortgage`, `investment`). The new question: *"What is the combined monthly interest on the credit card and the mortgage?"*

## 1. Work on a copy outside the clone

Editing `example/` in place changes the runner's source hash (the ground-truth module is a `.py` file in the clone), so your runs no longer match any release. Copy the whole directory instead, **including `calculator_tool.py`**: the runner loads the calculator from the fixture directory, and if it is missing every tool call fails with an error that goes to the model, not to your console.

```bash
cp -R example ../my-example       # from the clone root
```

A calculator outside the clone is not covered by the seal (its hash is in no seal field), so you will record its hash yourself in step 6.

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

- Name the function `derive_` plus the item id in lower case (`derive_q11`). The constants check finds functions by that name and silently skips any it cannot find.
- Compute from `ctx`, reading fields as `ctx["account"]["field"]`; never write an answer or an intermediate as a number.
- Every number you do write must be a genuine constant of the problem (months in a year, the percent base), written `D("...")`, and must appear as a `{"constant": "..."}` input. Each declared constant widens what counts as grounded, so keep to the ones the problem needs.
- List every intermediate, with typed inputs, and every source field you read.

## 4. Check it, with no model

**By hand.** Work the answer out yourself from `fixture.json`: credit card 2400.00 × 18 / 100 / 12 = 36.00, mortgage 287500.00 × 4.2 / 100 / 12 = 1006.25, total **1042.25**. Then run the module, which prints each derivation:

```bash
python ../my-example/ground_truth_example.py
```

and check that Q11's printed value is 1042.25. The `ALL PASS` at the end comes from the module's one built-in assertion, about Q07's rounding; it does not check your question.

**The ground-truth guards.** These three checks are in the seal code, but a live run does not call them yet (T3-7), so run them by hand, from the clone root:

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

All three should print `PASS`. They catch the plain mistakes: replace `total = cc_int + m_int` with `total = D("1042.25")` and the perturbation check reports `constant-returning module detected` and the constants check reports `undeclared numeric literals. Q11: D("1042.25")`.

They are partial checks. They do not catch a wrong formula (`cc_int - m_int` passes all three: that is what the hand calculation is for). They do not see a literal written other than `D("...")`, such as `Decimal("4")` or a bare `4` (S3-G3-1), or a read other than `ctx[a][f]`, such as `.get()` (T3-8). Keep to the example's style and they mean what they say.

## 5. Run it

With the endpoint variables from GUIDE.md part 4 set:

```bash
ap1-run --fixture-dir ../my-example --config example/config.demo.json --output-dir ../runs/q11
```

The console says `Running 11 items x 2 conditions x 3 repeats`, and Q11's lines appear among the others. `DISCLAIMER.txt` still says "the fixture is the shipped example (10 items)": its text is fixed, not read from your inputs.

## 6. Check the seal

Today `tools/verify_run_seal.py` compares a run only with the clone's `example/`, so for a run made with `--fixture-dir` it reports `questions_hash` and `ground_truth_hash` as FAIL, with a note about erratum E3 that does not apply to your run (S3-G8-4). Until that is fixed, compare those hashes in `report.md` § 1 with your files by hand, and record the calculator's hash beside the run, since no seal field covers it:

```bash
shasum -a 256 ../my-example/questions.json ../my-example/ground_truth_example.py \
              ../my-example/fixture.json ../my-example/calculator_tool.py
# Linux: sha256sum ...   Windows: certutil -hashfile FILE SHA256
```

The first three must equal `questions_hash`, `ground_truth_hash` and `fixture_hash` in § 1.

## Decide before you run

Tolerance (`answer_tolerance`, inclusive), quantisation, permitted transformations and declared constants all change what counts as correct or grounded. Fix them **before** the first run and never adjust them after seeing a result. Check too that your new answer is not within tolerance of a likely wrong answer: `example/README.md`, § "Tolerance and Round-Once Discrimination", shows a rounding defect on Q07 that the shipped tolerance cannot see.

## When something goes wrong

| you see | cause | fix |
|---|---|---|
| `json.decoder.JSONDecodeError` traceback | a missing or extra comma in `questions.json` | check the commas around the new item |
| `ContextError: source_account ... not found in fixture` | `source_accounts` names an id not in `fixture.json` | use the account's `id` |
| `ValueError: no derivation registered for 'Q11'` | the function is not in `DERIVATIONS`, or sits below `__main__` | step 3 |
| `NameError: name 'DERIVATIONS' is not defined` | the registration line is above the table | step 3 |
| tool results `{"error": "No module named 'calculator_tool'"}` in `smoke_run.jsonl` | `calculator_tool.py` not in the fixture directory | copy it there |
| `verify_run_seal.py` fails `questions_hash`, `ground_truth_hash` (and `fixture_hash` if you changed it) | the run used `--fixture-dir` (S3-G8-4) | compare by hand (step 6) |

For anything else, see GUIDE.md part 5.
