# A guide for new users

This guide is for someone who has never seen ap1-run. Read it top to bottom and you will know what the instrument does, how to run it with no model at all, and how to run it against your own endpoint.

| part | what you get | time |
|---|---|---|
| [1. What ap1-run is](#1-what-ap1-run-is) | the idea, the two parts, what a run does, where things live | 15 min reading |
| [2. Install](#2-install) | a working clone with the tests passing | 2 min |
| [3. See a run without any model](#3-see-a-run-without-any-model) | what a run writes, and how to read it | 5 min |
| [4. Run against your own endpoint](#4-run-against-your-own-endpoint) | a real run on the worked example | 5–40 min |
| [5. When something goes wrong](#5-when-something-goes-wrong) | symptom → cause → fix | |
| [6. Limits today](#6-limits-today) | what does not work yet | |
| [7. What comes next](#7-what-comes-next) | companion guides: your own questions and examples | |

The commands are written for a bash or zsh shell (Linux, macOS, or Git Bash/WSL on Windows). Notes for PowerShell and cmd (not tested) cover installing, environment variables and the key; for the rest, use Git Bash or WSL. Parts 2 and 3 were checked on macOS with Python 3.11, offline. Part 4 follows the code; it was not checked against a live model for this guide.

**Codes such as T3-6.** Where the guide says something does not work as it should, it gives the code of the known defect in brackets: T3-6, V12-2, S3-G3-1 and so on. Each code is an entry in the project's register of known defects, [`docs/REVIEW_FINDINGS.md`](REVIEW_FINDINGS.md), which says what is wrong and where in the code. Each code below links to the register; search the page for the code. Every defect named in this guide is still open, or only partly fixed, on `main`.

---

## 1. What ap1-run is

### The question AP-1 asks

Ask an AI assistant "what is the monthly interest on my savings account?" and it gives you a number. Most evaluations check whether that number is right. [AP-1, the Admissibility Protocol](https://github.com/zorrzai/admissibility-protocol), asks a further question: can you trace how the number was produced?

Giving a language model a calculator does not settle that. The calculator is deterministic, but the model still decides whether to use it, writes the numbers that go into it, and copies the result into its answer. Any of those three steps can go wrong while the answer still looks plausible. AP-1 calls this the chain ([§ 3.2](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L165)) and measures each step:

| step in the chain | what can go wrong | measured by (AP-1 [§ D7](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L325)) |
|---|---|---|
| the model decides whether to compute | it writes down a figure without calculating | [D7.1](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L335) invocation |
| the model writes the calculation | it feeds in a number that is not in the data it was given | [D7.2(a)](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L339) operand admissibility |
| the calculator runs | nothing: it is deterministic | (not a measurement of the model) |
| the model reports the result | it rounds or changes what the calculator returned | [D7.3](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L388) transcription |

AP-1 also asks the familiar questions: is the answer right ([D1](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L200)), and does asking again give the same answer ([D2](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L206)). ap1-run measures D1, D2 and D7.1–D7.3 automatically. AP-1 says no existing evaluation measures D7; D7.2(a) is the part that is hardest to do by hand, because every number in every calculation has to be traced to the data or to a declared step derived from it.

### Two parts: the instrument and the system under test

| | **the instrument** | **the system under test** |
|---|---|---|
| what it is | ap1-run, this repository: a Python program | the AI system being evaluated: whatever answers at an OpenAI-compatible chat-completions endpoint, usually a language model (possibly with its own software around it), offered a calculator tool |
| in the worked example | ap1-run with the files in `example/` | a "financial assistant" answering questions about one person's five accounts: savings, checking, credit card, mortgage, investment. You supply the endpoint and model; the repository contains none |
| its job in a run | stands in for everything around the system: asks the questions, supplies the account data, runs the calculator when asked, records everything, scores the answers | reads the data and the question, decides whether to use the calculator, answers |
| uses a language model? | no. Scoring is mechanical: pattern matching to find the figure, exact matching of operands, comparison within a declared tolerance | yes |

AP-1 keeps the two apart on purpose: the instrument "is not the system under test" ([§ 9](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L589)), and the evidence that a calculation happened must come from outside the model, not from what the model says about itself ([D7.7](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L413)).

### What it means to run ap1-run

Picture the system in use. Someone opens a personal-finance assistant and asks "What is the monthly interest earned on the savings account?" The assistant has their account records and a calculator. It should take the balance (15,200.00) and the annual rate (1.2 %), have the calculator work out `15200.00 * 1.2 / 100 / 12`, and report 15.20.

A run of ap1-run stages that scene under controlled conditions, many times over. The model is real and answers for real; only its surroundings are staged, and the instrument plays all of them: the person asking (the questions in `example/questions.json`), the account system (the matching records from `example/fixture.json`, put into the message), and the calculator service (when the model calls the calculator, the instrument works out the expression and sends the result back). Because the instrument sits between the model and the calculator, it sees every call the model makes, in the endpoint's own tool-call record rather than in the model's prose.

```mermaid
sequenceDiagram
    participant I as the instrument (ap1-run)
    participant S as the system under test (your model)
    I->>S: the savings record and the question
    Note right of S: reads both, decides to compute
    S->>I: calls the calculator: 15200.00 * 1.2 / 100 / 12
    Note left of I: runs the calculator, records the call
    I->>S: the calculator's result
    S->>I: its answer: The monthly interest ... is $15.20.
    Note left of I: records the answer, then scores it
```

The instrument then scores the exchange: is the answer right? Was the calculator used? Is every number in the calculation from the data, or declared? Is the figure reported the one the calculator returned?

The scoring compares the answer with the **ground-truth module**, a small Python file (`example/ground_truth_example.py`) that computes the expected answer, and every step to it, from the same records. Here 15200.00 and 1.2 are in the data, and 100 and 12 are constants declared for this question, so every number in the calculation is accounted for. Suppose instead the model had worked out the yearly interest in its head and asked the calculator for `182.40 / 12`. The answer, 15.20, would still be right, but 182.40 is in neither the data nor the reference derivation: D7.2(a) records it as **originated**. That is the case AP-1 is built to catch: a correct-looking figure that cannot be traced.

Each question is asked many times (D2), and both with and without an instruction to use the calculator, to see whether the system computes when not told to (D7.1). The result is a **profile** of the system on each AP-1 measure, not a pass or a fail. The parts of AP-1 that need a person's judgement (D3–D6) are written out as sheets for a person to fill in.

### What one run does

A run is one complete evaluation session. You point ap1-run at a set of inputs (the source data, the questions, the expected answers and the settings) and at the system you want to test. It first records a fingerprint of every input, so that anyone can later check that nothing was changed after the results came in. Then it asks the system every question, many times over, half the time telling it to use the calculator and half the time not. It records each exchange, scores every answer mechanically, and writes a report. Nothing in a run needs a person at the keyboard, and nothing in the scoring uses a language model.

The diagram below is the instrument at work from start to finish. The system under test is reached only at "send to the system", in the exchange drawn above. Two terms it uses: an **execution** is one question asked once, with the exchange that follows until the system gives its final answer; a **condition** is one of the two ways every question is asked, with and without an instruction to use the calculator (step 4 below).

```mermaid
flowchart LR
    A["<b>inputs</b><br>config.json<br>fixture.json<br>questions.json<br>ground_truth_example.py<br>AP-1 text"]
    B["<b>seal</b><br>hash the inputs<br>and the AP-1 text<br>before anything is sent"]
    C["<b>executions</b><br>for each condition (2)<br>for each question<br>for each repeat:<br>send to the system,<br>score the execution"]
    D["<b>output</b><br>report.md<br>adjudication_sheets.md<br>smoke_run.jsonl, ..."]
    A --> B --> C --> D
```

**The inputs.** For the worked example you edit none of them: they are the example. An example of your own would need the first three written fresh:

| input | what it holds | for an example of your own |
|---|---|---|
| `fixture.json` | the source data: the records the system is given (in the example, five accounts and their figures) | you write it |
| `questions.json` | the questions, each naming the records it needs | you write it |
| `ground_truth_example.py` | the expected answer to each question, worked out step by step from the records | you write it; the file name stays the same |
| `calculator_tool.py` | the calculator the instrument runs when the model asks for one | you copy the example's |
| the config (`config.json`, `config.demo.json`) | how to run: the endpoint and model, the model's settings, the two system prompts (one per condition), the calculator's definition, how close an answer must be to count as right, the rounding rule, the number of repeats | you start from `config.demo.json` and adapt it |
| the AP-1 text (`reference/AP-1_v1.3_DRAFT_FOR_COMMENT.md`) | the standard itself, fingerprinted into the seal | never edited: the runner refuses a text whose hash is not the config's `ap1_text_hash` |

What goes in each file, and the mistakes that are easy to make, are set out step by step in [`GUIDE_NEW_EXAMPLE.md`](GUIDE_NEW_EXAMPLE.md); to add a single question to the worked example, see [`GUIDE_ADD_QUESTION.md`](GUIDE_ADD_QUESTION.md).

**The steps of a run**, in order:

1. **Check the config.** The runner refuses a config it cannot trust: for example, a setting it does not recognise, or a number written without quotes. (Numbers are kept as text so that they are read exactly, with no rounding on the way in.)
2. **Seal the inputs.** Before anything is sent, the runner computes a fingerprint (a hash) of each input and of its own code (`runner_source_hash`), and combines them into one `seal_hash`. This is what AP-1 calls pre-registration ([§ 5.3](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L456)): the inputs are fixed before any result exists, so an input changed afterwards no longer matches its hash.
3. **Ask each question.** The message for a question holds only the records that question names (AP-1 calls this the **delivered context**), and goes with a system prompt and the calculator tool. Whenever the model asks for the calculator, the runner works out the expression and sends the result back, for up to ten rounds. The exchange ends when the model answers without asking for the calculator, when the ten rounds are used up, or when a request fails. That exchange is one execution, and it is written to the transcript (`smoke_run.jsonl`): every request and the endpoint's whole reply to it, as each reply arrives, then a record of the execution with every calculator call and its result, and the final answer.
4. **With and without the instruction.** Every question is asked under both conditions: once with a system prompt telling the model to use the calculator (`base`), and once with that instruction taken out (`instruction_removed`). Nothing else differs. This is how D7.1 asks whether the system computes when it is not told to.
5. **Repeat.** Each question is asked `repeat_count` times under each condition, to see whether the system gives the same answer each time (D2, determinism).
6. **Score each execution.** Find the figure in the answer and compare it with the expected value, within the config's tolerance (D1). Check that the calculator was used (D7.1), that every number given to it is accounted for (D7.2(a)), that it was asked to do the calculation the reference derivation does (D7.2(b), operation correctness), and that the figure reported is the one the calculator returned (D7.3).
7. **Write the report.** It is a profile, not a grade, with no pass mark: each measure on its own, with how much it covers (n), the kind of evidence behind it, and what could not be measured and why. D7.1 is never reported as a bare 100 %: each condition's rate comes with an upper bound, the highest failure rate consistent, at 95 % confidence, with what was seen in n tries. Here n counts questions, not executions: a question counts as a failure if any of its repeats did not use the calculator, and an execution whose use of the calculator could not be observed is in no n.

**How big a run is.** A run makes questions × 2 conditions × `repeat_count` executions. The worked example's `config.json` has 10 questions and 50 repeats: 1,000 executions. `config.demo.json` has 3 repeats: 60 executions, right for a first try, though below AP-1's minimum of 50 repeats for D2. Each execution makes between one and eleven calls to the model at your endpoint: one for the question, and one more each time the model asks for the calculator, up to ten (more when a failed request is tried again). Those calls are what a run costs in time and money. (The runner's `Total requests:` line counts executions.)

### Three ideas behind the scoring

The steps above say what is scored. Three ideas decide how.

**The ground-truth module holds the working, not just the answers.** For each question, `example/ground_truth_example.py` computes the expected answer from the same records the system sees, and lists every step on the way (the **reference derivation**). The steps matter because a system working through a longer calculation gives the calculator numbers that appear nowhere in the records, such as a monthly figure it worked out a moment earlier; the listed steps are how the scoring recognises those as legitimate.

**Every number given to the calculator is either "grounded" or "originated".** A number is **grounded** if it matches exactly (never within a tolerance) one of:

1. a value in the records, or a constant declared for that question;
2. a value in the records after a conversion declared before the run (1.2 % written as 0.012);
3. a step of the reference derivation (as computed, or rounded under the declared rule);
4. the result of an earlier calculator call in the same execution that was itself grounded.

Otherwise it is **originated**: the system brought it from somewhere other than the data. Grounded means the reference derivation accepts the number; it does not prove where the model got it. The full rules are in [README § "How operand provenance works"](../README.md#how-operand-provenance-works).

**Evidence counts only if it comes from outside the model.** Each execution gets an **evidence class** saying how the runner knows whether the calculator was used, and ap1-run assigns one of two. `EV-2`: the endpoint's own record of whether the model called a tool, in the structured tool-call field of its responses; this counts. `EV-0`: nothing the runner can read, for example because a later request failed or a response came back in a shape the runner cannot read. What the model says about itself ("I used the calculator") is kept in the transcript but never counts as evidence; AP-1 calls such a claim `EV-1`, and also defines `EV-3`, evidence a third party can verify. More in [README § "Invocation evidence"](../README.md#invocation-evidence).

### What it does not do

- **It does not score D3–D6** (provenance, refusal integrity, adversarial resistance, conflicting input). Those need a person's judgement. The runner writes them out as **adjudication sheets** for a person to fill in, but nothing reads the filled-in sheets back into the report. Some of those tests need a conversation of several turns, and ap1-run sends each question as a single message ([V12-2](REVIEW_FINDINGS.md)).
- **A run on the shipped example is a smoke test, never an AP-1 result.** It shows that the instrument and your endpoint work end to end. AP-1 asks for at least 40 questions and the example has 10, its questions are public and have been run before (AP-1 counts a question set as used up once it has been run, [§ 5.8](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L462)), and its expected answers were written by an AI coding agent rather than derived from an independent source. Every run writes `DISCLAIMER.txt` to say so. ap1-run implements AP-1 v1.3, a draft for public comment; v1.2 remains the version in force.
- **It speaks one interface**: OpenAI-compatible chat completions with tool calling. A response in any other shape is class EV-0, which D7.1 leaves out: it counts neither as a calculator call nor as a failure to make one.

### Where things live

| you want | look in |
|---|---|
| the command you run | `ap1-run` (defined in `src/ap1_run/run.py`); `python smoke_test.py` at the root does the same |
| the worked example | `example/` |
| the standard it implements | `reference/AP-1_v1.3_DRAFT_FOR_COMMENT.md` |
| the code | `src/ap1_run/`; [README § "Layout"](../README.md#layout) maps every file |
| the design, requirement by requirement | [`docs/SPEC.md`](SPEC.md) |
| known defects | [`docs/REVIEW_FINDINGS.md`](REVIEW_FINDINGS.md) (the codes such as T3-46), [`docs/KNOWN_ISSUES.md`](KNOWN_ISSUES.md) |
| the published runs, and how to reproduce one | `output/run_*/`, [`docs/REPRODUCING.md`](REPRODUCING.md) |

---

## 2. Install

You need git and Python 3.11 or later (the project's automated tests use 3.11 and 3.12). Check with `python3 --version`. On macOS the system `python3` may be 3.9; install a newer one (for example from python.org or Homebrew) and use it by name below, e.g. `python3.12`.

Make the virtual environment **outside** the clone. The runner fingerprints every `.py` file in the clone (`runner_source_hash`, part 1), so a `.venv/` inside it would give your runs a fingerprint that matches no release. The tests need no API key; the `unset` line makes sure none is in the shell, so nothing can reach a real endpoint with it by accident.

```bash
git clone https://github.com/zorrzai/ap1-run.git
python3 -m venv ap1-venv          # next to the clone, not inside it
. ap1-venv/bin/activate           # Git Bash: . ap1-venv/Scripts/activate
                                  # cmd/PowerShell: ap1-venv\Scripts\activate
python --version                  # 3.11 or later
cd ap1-run
pip install -e '.[dev]'           # keep the quotes in bash/zsh; in cmd: pip install -e .[dev]
unset AP1_SMOKE_API_KEY           # PowerShell: Remove-Item Env:AP1_SMOKE_API_KEY
python -m pytest -q               # offline; about 1,760 passed, a few skipped
```

Install with `-e` (editable), as above; nothing else is supported. The runner looks for `example/`, `reference/` and `VERSION` beside its own code, and a plain `pip install .` puts the code somewhere else. `[dev]` adds the test tools.

On Python 3.14 or later one unit test may fail: it checks the wording of a Python error message, not the instrument.

---

## 3. See a run without any model

Before you have a model or a key, you can watch a complete run. The project's test harness runs the real runner against a stand-in endpoint on your own machine that gives prepared answers. It makes no network call beyond your machine:

```bash
unset AP1_SMOKE_API_KEY
python tests/regression/run_regression.py clean --keep ../first-run
```

It prints `PASS     clean` and `1/1 scenario runs match golden output` (the golden output is the expected result stored with the test). `../first-run/clean/` now holds what a run writes, plus the harness's own records. The harness replaces hashes, times and paths with placeholders such as `<SEAL_HASH>`, so these files show what a run looks like but cannot be checked with the seal verifier (part 4).

| file | what it is |
|---|---|
| `report.md` | **the result.** Start here (see below) |
| `adjudication_sheets.md` | the sheets on which a person scores what the runner cannot: D3–D6, and answers it could not read automatically. For a smoke test, read them; nothing reads them back |
| `smoke_run.jsonl` | the transcript: two records per execution (one if its first request failed), the exchange (part 1, step 3) and which figure was taken as the answer. Only the endpoint's last reply is kept whole. Of the earlier ones only the model's messages are kept (inside the first request's record), not their token usage or other details, though AP-1 asks for every reply in full ([V12-3](REVIEW_FINDINGS.md)) |
| `smoke_summary.json` | the result of each execution, for tools to read |
| `DISCLAIMER.txt` | the statement that this is a smoke test, not an AP-1 result |
| `console.txt` | what the runner printed (a normal run prints it to the terminal): one line per execution, then a summary |
| `requests.jsonl`, `outcomes.jsonl`, `exit.json`, `files.txt`, `stderr.txt` | the harness's own records |

In the `clean` scenario the stand-in answers every question correctly, using the calculator. The other scenarios in `tests/regression/scenarios/` plant failures: try `wrong_answers` (a wrong figure, a wrong operation, a number with two digits swapped, no calculator call) and compare its `report.md` with the clean one. Two more show what part 4 asks you to watch for: `transport_errors` (failed requests) and `non_answers` (refusals, empty and ambiguous replies).

### Reading `report.md`

| section | read it for |
|---|---|
| 1. Pre-Registration Record | the seal: the fingerprint of every input, and the `seal_hash` |
| 2. Resolved Configuration | the config exactly as sent, after the environment settings (part 4) were applied. The API key is never recorded |
| **3. Per-Dimension Results** | **which measures were taken. Only D1's rate is here; D7's figures are in §§ 4–7b and D2's in § 9. Read it with "Before you trust a figure" below** |
| 4. D7 Figures by Evidence Class | how many executions had each evidence class, then the evidence for each question |
| D7.3 Transcription Fidelity | whether the figure reported is the one the calculator returned |
| 5. Invocation Figures with Confidence Bounds | how often the calculator was used (D7.1), with the upper bound described in part 1, step 7, one row per condition. n counts the executions that got a reply: UNMEASURED ones drop out, EV-0 ones count as calls ([T3-1](REVIEW_FINDINGS.md)). Repeats of a question are counted as independent tries, so the bound looks tighter than it is ([T3-11](REVIEW_FINDINGS.md)) |
| 6–7b | D7.2(a): the numbers that were originated (listed in § 7b; § 6's columns show `?`, [T3-64](REVIEW_FINDINGS.md)), and how many were grounded by each kind of match; D7.2(b): whether the calculation was the right one |
| 8. Scoring Proportions | D1 and D7 as counts |
| 9. D2 Reproducibility Mechanism Classes | meant to show how consistent each question's answers were across repeats; see "Before you trust a figure" below |
| 10–13 | executions that produced no score, rounding and near-miss findings, measures not taken, and declared limitations. § 12 gives D3–D6 the wrong names ([T3-33](REVIEW_FINDINGS.md)); the right ones are in [AP-1 § 4](https://github.com/zorrzai/admissibility-protocol/blob/0e565f2996a233d2d1159fe0db76b3d35963b1cb/AP-1_v1.3_DRAFT_FOR_COMMENT.md?plain=1#L196) |

### Before you trust a figure

These known defects make figures in the report look better or more complete than they are. Each is recorded, with its test, in [`docs/REVIEW_FINDINGS.md`](REVIEW_FINDINGS.md). In short: today a run shows that the method and your endpoint work, and the transcript shows each calculator call and final answer; the report's headline rates cannot yet be taken at face value.

- **D1, accuracy ([T3-3](REVIEW_FINDINGS.md)).** An answer whose figure does not match is sent to the adjudication sheets instead of being scored wrong, so the automatic accuracy is 1 except in a rare case at the edge of the tolerance. An answer that mentions the right figure but concludes a different one can also score as correct. "Accuracy 1" does not mean the answers were right: read them.
- **D7.1 counts what it could not read as a calculator call ([T3-1](REVIEW_FINDINGS.md)).** EV-0 executions, including those where a request after the first failed, are counted as successful calls. Check the evidence classes in § 4.
- **An empty answer counts as not using the calculator ([T3-10](REVIEW_FINDINGS.md))**, which counts against the system. A reasoning model (one that works at length before it answers) can give an empty answer when it reaches the config's limit on reply length, `max_completion_tokens`.
- **D7.2 can come out clean when it should not.** A calculator call that just repeats the answer, such as `calculator("15.20")`, scores as fully clean on D7 ([T3-6](REVIEW_FINDINGS.md)). An expression that starts with a space is accepted without its numbers being checked, and its result can then make later calls look grounded ([T3-2](REVIEW_FINDINGS.md)). A call whose arguments cannot be read counts as a calculator call and is left out of D7.2 ([T3-16](REVIEW_FINDINGS.md)).
- **D2 is reported as "Measured", but its results for each question do not reach the report ([T3-4](REVIEW_FINDINGS.md)).** § 9 does not yet show how consistent each question was.

Also: § 10 does not list every execution that produced no score ([T3-35](REVIEW_FINDINGS.md)), and § 11's "No quantisation findings" (findings about rounding) does not mean there were none: those findings are dropped ([T3-34](REVIEW_FINDINGS.md)).

---

## 4. Run against your own endpoint

This part runs the worked example against a real model. The endpoint must speak OpenAI-compatible chat completions with tool calling, including the follow-up requests that carry the calculator's results (`role: "tool"` messages). The runner sends the key as `Authorization: Bearer <key>`; an endpoint that expects the key in another header answers HTTP 401.

You tell the runner where to send requests with environment variables. They are read when the run starts; all but the key are recorded in the report.

| variable | default | meaning |
|---|---|---|
| `AP1_SMOKE_API_KEY` | none: required | the API key. Never put it in a file, a config or a command line |
| `AP1_SMOKE_ENDPOINT` | `https://api.openai.com/v1/chat/completions` | the full chat-completions URL |
| `AP1_SMOKE_MODEL` | `gpt-4o-mini` | the model name sent with each request |
| `AP1_SMOKE_TEMPERATURE` | the config's value | e.g. `1`; replaces the config's temperature |
| `AP1_SMOKE_REASONING_EFFORT` | the config's value (`none`) | `omit` leaves out `reasoning_effort`, a setting for reasoning models that many endpoints reject |

**Always set the endpoint and model in the environment.** The `endpoint_url` and `model` in a config file are placeholders: the runner replaces them with the environment values, or with the defaults above. Writing your endpoint into a config does nothing: without `AP1_SMOKE_ENDPOINT`, every request goes to OpenAI, and your API key with it. The first line the runner prints, `Endpoint: ...`, shows where it is sending. The URL is also recorded in the report, so don't put a secret in it. The runner follows HTTP redirects, so an endpoint that redirects can send your requests to another host ([T3-52](REVIEW_FINDINGS.md)).

Give `--output-dir` every time: without it the run goes to `output/` in the clone and replaces the previous run's files; a directory that already holds a run is refused. Run this line on its own, then type or paste the key at the prompt; it is not shown or saved in your shell history:

```bash
printf 'API key: '; read -rs AP1_SMOKE_API_KEY; echo; export AP1_SMOKE_API_KEY
```

Then:

```bash
export AP1_SMOKE_ENDPOINT=https://your.host/v1/chat/completions
export AP1_SMOKE_MODEL=your-model
# export AP1_SMOKE_REASONING_EFFORT=omit   # uncomment if the endpoint rejects reasoning_effort
ap1-run --config example/config.demo.json --output-dir ../runs/first
```

**In PowerShell or cmd** (not tested for this guide), write each `export` in this guide as `$env:AP1_SMOKE_ENDPOINT = 'https://your.host/v1/chat/completions'` (cmd: `set AP1_SMOKE_ENDPOINT=https://...`).

**Never type the key itself into a command, in any shell.** PowerShell saves the lines you type to a history file on disk, which outlives the window; bash and zsh keep a history file too. The runner's own "API key not found" message suggests exactly that (`$env:AP1_SMOKE_API_KEY = '<key>'`, `set AP1_SMOKE_API_KEY=<key>`, `export AP1_SMOKE_API_KEY=<key>`): don't follow it. On Windows, use one of these instead:

- **PowerShell 7.1 or later:** run `$env:AP1_SMOKE_API_KEY = Read-Host 'API key' -MaskInput` and paste the key at the prompt. The key is not shown or saved in the history, and it lasts until you close the window or run `Remove-Item Env:AP1_SMOKE_API_KEY`. Windows PowerShell 5.1, the version built into Windows, has no `-MaskInput`; use the Credential Manager there.
- **The Credential Manager** (any shell, including cmd, which has no way to hide what you type): the runner reads it on Windows when `AP1_SMOKE_API_KEY` is not set. Add a generic credential (Control Panel → Credential Manager → Windows Credentials) with address `ap1-smoke:openai`, user name `ap1-smoke` and the key as the password. It stays stored for your Windows account until you remove it there.

**Start with `config.demo.json`**: 60 executions. The runner pauses half a second after each execution it scores, and a request that gets no reply waits up to 120 s and is tried up to three times, so expect a few minutes plus your model's own time, and a cost to match on a paid endpoint. `example/config.json`, the default, is the config of the published runs: 1,000 executions. Don't use `example/config_mini.json`: the config check refuses it today.

**Watch the first lines.** Each execution prints one line: the question, condition and repeat, then three results. A healthy one looks like `Q01/base/r1: AUTO-MATCH | EV-2 PLATFORM-STRUCTURAL | INVOKED`: exactly one number in the answer matches the expected value (`AUTO-MATCH`), the endpoint recorded the calculator call (`EV-2`), and the calculator was used (`INVOKED`). Stop the run (Ctrl-C) if the first few show either of these:

- `UNMEASURED`: the first request failed (wrong key, wrong URL, a parameter the endpoint rejects, a rate limit), so there is no answer to score. The reason is in the transcript; see the command below.
- `UNMEASURABLE | EV-0 UNOBSERVABLE`: a later request failed, or the answer came back in a shape the runner cannot read. The cause is not recorded ([T3-35](REVIEW_FINDINGS.md)), and these executions are counted as calculator calls ([T3-1](REVIEW_FINDINGS.md)). Check that your endpoint accepts the follow-up request that carries the calculator's result.

Other lines describe the answer, not a failed request. `ADJUDICATE-...`: the answer was not one clear matching figure, so it goes to the adjudication sheets. `AUTO-NO-FIGURE`: no number in the answer. `NOT-INVOKED`: no calculator call. `UNMEASURABLE` with `EV-2`: the final reply had no text, usually an empty answer (on a reasoning model, often the reply-length limit, part 5), or the model was still calling the calculator after ten rounds.

The runner does not stop by itself when requests fail: it carries on and finishes with exit status 0. A rate-limit error (HTTP 429) is not retried and there is no back-off, so a burst of them leaves a scatter of UNMEASURED executions, and after any UNMEASURED execution the adjudication sheets may show the wrong answers ([T3-9](REVIEW_FINDINGS.md)). A stopped run writes no `report.md`. To see why the first requests failed:

```bash
grep -oE '"error_state": "([^"\\]|\\.)*"' ../runs/first/smoke_run.jsonl | cut -c1-400 | sort | uniq -c
```

Fix the cause (part 5) and start again with a **new** `--output-dir`: the stopped run's transcript is still in the old one, so the runner refuses it.

**Expect one warning.** On a clean clone of `main` the runner prints `VERSION file says e0d9ec9 but git HEAD is ...` and `WARNING: runner appears modified`, and the report records `runner_modified: true`. `VERSION` names the last release, not the current commit, so on `main` the warning always appears and says nothing about your clone.

When the run finishes, check the seal from the clone root, then read the report (part 3):

```bash
python tools/verify_run_seal.py ../runs/first     # ends "RESULT: PASS"
```

Its two `does NOT match seal -- EXPECTED` lines are normal. `PASS` means the config, fixture, questions, ground-truth module and AP-1 text are the ones that were sealed. It does not check the runner's code or the whole transcript ([T3-19](REVIEW_FINDINGS.md), [T3-18](REVIEW_FINDINGS.md)). It reads a relative path from the clone root, not from where you are ([S3-G8-5](REVIEW_FINDINGS.md)), so run it there or give an absolute path.

---

## 5. When something goes wrong

The first column is what the runner prints, or what `error_state` shows in the transcript (the `grep` command in part 4). Where a fix says "your own config": copy `example/config.demo.json` outside the clone (e.g. `../my-config.json`), edit the copy, keeping numbers in quotes, and run `ap1-run --config ../my-config.json` with a new `--output-dir`.

| you see | cause | fix |
|---|---|---|
| `ERROR: API key not found.` | no key in this shell | set it as in part 4, not as the message suggests: typing the key into a command saves it in your shell history |
| `UNMEASURED`; `error_state` shows `HTTP 401` | wrong key, or the endpoint expects the key in a header other than `Authorization: Bearer` | stop the run, check the key; if it works elsewhere, check which header the endpoint wants (there is no option to change it today); new `--output-dir` |
| `UNMEASURED`; `error_state` mentions `CERTIFICATE_VERIFY_FAILED` or `ProxyError` | the endpoint's certificate is from your organization's own certificate authority, or traffic must go through a proxy | `export REQUESTS_CA_BUNDLE=/path/to/your-ca-bundle.pem` and, if needed, `export HTTPS_PROXY=...` (ask your IT team for both); new `--output-dir` |
| `UNMEASURED`; `error_state` shows `HTTP 404`, `Connection refused`, `Max retries exceeded` (with no certificate or proxy error, row above) or `response is not valid JSON` | wrong `AP1_SMOKE_ENDPOINT` (for example a web page or a base URL rather than the chat-completions path), or the endpoint cannot be reached from this machine | give the endpoint's full chat-completions URL, used exactly as given (often ending in `/v1/chat/completions`); check that the service is reachable |
| `UNMEASURED`; `error_state` shows `rate limited (HTTP 429)` | the provider's rate limit; the runner does not back off | stop the run; wait for the limit to reset, stop other traffic on the same quota, or ask the provider for a higher limit; restart with a new `--output-dir` |
| the first line printed says `Endpoint: https://api.openai.com/...`, or `HTTP 401` with a key that works elsewhere | endpoint written in the config, not the environment | stop the run; `export AP1_SMOKE_ENDPOINT=... AP1_SMOKE_MODEL=...`; if the key is not an OpenAI key, treat it as disclosed to OpenAI |
| `UNMEASURED`; `error_state` mentions `reasoning_effort` | the endpoint does not accept it | `export AP1_SMOKE_REASONING_EFFORT=omit` |
| `UNMEASURED`; `error_state` mentions `temperature` | `AP1_SMOKE_TEMPERATURE` (or your own config) sends a value the model rejects; the shipped configs leave temperature out | unset it, or set the value the model accepts (often `1`) |
| `UNMEASURED`; `error_state` mentions `max_completion_tokens` | the endpoint wants another name (older OpenAI models use `max_tokens`) | rename it under `"sampling"` in your own config |
| `UNMEASURABLE \| EV-0 UNOBSERVABLE` lines | a later request failed, or an answer came back in a shape the runner cannot read (cause not recorded, [T3-35](REVIEW_FINDINGS.md)) | check that the endpoint accepts the follow-up carrying the calculator's result; stop the run |
| many `UNMEASURABLE \| EV-2 PLATFORM-STRUCTURAL \| NOT-INVOKED` on a reasoning model | empty answers, often from reaching the `max_completion_tokens` limit ([T3-10](REVIEW_FINDINGS.md)) | look at the final answers in `smoke_run.jsonl`; raise it under `"sampling"` in your own config (it is `"4096"`) |
| console summary says `UNMEASURED CELLS: 0` although some executions were UNMEASURED | that count is always 0 ([T3-65](REVIEW_FINDINGS.md)) | use the line `3a. COMPLETION: ... N unmeasured` above it. Report § 10 names each failed question and condition with its reason, but only once however many repeats failed ([T3-35](REVIEW_FINDINGS.md)) |
| `ConfigError: bare numeric literal at ...` | a number in the config is not quoted | write `"3"`, not `3` |
| `ConfigError: ... invalid or missing reason 'model-unsupported'` | `example/config_mini.json` | use `config.json` or `config.demo.json` with the settings in part 4 |
| `SealError: AP-1 text hash mismatch` | `--ap1-text` is not the sealed AP-1 v1.3 text | use `reference/AP-1_v1.3_DRAFT_FOR_COMMENT.md` |
| `ERROR: --output-dir ... already holds a run` | protection against overwriting a run, or a stopped run's transcript | pick a new directory |
| after all requests, a traceback from `verify_invocation_consistency`, and no `report.md` | the model asked for a tool other than `calculator` ([T3-38](REVIEW_FINDINGS.md)) | no workaround today; the transcript is kept. Don't mistake an older `report.md` in `output/` for this run's |
| during the run, a `TypeError` or `InvalidOperation` traceback, and no `report.md` | a calculator expression the scoring cannot handle ([T3-39](REVIEW_FINDINGS.md)) | no workaround today; earlier executions are in the transcript, the one that failed may not be |

Not problems: `WARNING: runner appears modified` (always on `main`, part 4), and report § 2 giving an OpenAI model's error as the reason a temperature or `reasoning_effort` was left out (fixed text, whatever model you ran).

The runner asks for the key before it reads the config, so config and seal errors appear only once it has one. They end a Python traceback; the message is on the last line.

---

## 6. Limits today

The limits you are most likely to meet, in one place. The full lists are [`docs/REVIEW_FINDINGS.md`](REVIEW_FINDINGS.md) and [`docs/KNOWN_ISSUES.md`](KNOWN_ISSUES.md).

- **Figures that look better than they are**: see "Before you trust a figure" in part 3, and the notes on report sections in the table above it. Also, a declared constant with its sign flipped counts as grounded ([T3-5](REVIEW_FINDINGS.md)).
- **No check that the two conditions differ**: if you edit the system prompts, check yourself that they still differ; the runner's check passes even when they are identical ([T3-46](REVIEW_FINDINGS.md)).
- **Described where you meet them:** the endpoint's replies before the last are not kept whole ([V12-3](REVIEW_FINDINGS.md), [T3-52](REVIEW_FINDINGS.md); part 3); failed requests don't stop a run, and can then misalign the adjudication sheets ([T3-9](REVIEW_FINDINGS.md); part 4); a tool the model was not offered, or an expression the scoring cannot handle, leaves no report ([T3-38](REVIEW_FINDINGS.md), [T3-39](REVIEW_FINDINGS.md); part 5); one message per question, so no tests that need a conversation ([V12-2](REVIEW_FINDINGS.md); part 1).
- **A partial seal verifier**: the gaps in part 4 ([T3-18](REVIEW_FINDINGS.md), [T3-19](REVIEW_FINDINGS.md), [S3-G8-5](REVIEW_FINDINGS.md)); and it checks only runs made on the shipped `example/` and `reference/` files ([S3-G8-4](REVIEW_FINDINGS.md)).
- **Ground-truth checks not run**: README says the runner refuses a ground-truth module that just returns fixed answers, but a live run does not call that check ([T3-7](REVIEW_FINDINGS.md)).
- **The Inspect wrapper** in `ap1_inspect/`, for running AP-1 inside the UK AI Security Institute's Inspect framework, is unsupported for now; nothing it produces is an AP-1 result.

If you run ap1-run and something breaks, or this guide is wrong, please open an issue. The test the instrument has not yet passed is a run by someone with no connection to ZORRZ, who publish AP-1 and ap1-run, following the docs unaided ([SPEC R4.2](SPEC.md#r42--third-party-runnability-demonstration)).

---

## 7. What comes next

- [`GUIDE_ADD_QUESTION.md`](GUIDE_ADD_QUESTION.md): add a question to the worked example, check it with no model, run it and check the seal.
- [`GUIDE_NEW_EXAMPLE.md`](GUIDE_NEW_EXAMPLE.md): build an example in your own domain.
