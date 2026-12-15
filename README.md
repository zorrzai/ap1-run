# ap1-run

**A reference instrument for The Admissibility Protocol (AP-1).**

It measures whether the numbers a deployed AI system produces can be traced back to where they came from.

---

> ### Status: not independently run
>
> No party unconnected to the author has executed this instrument. Independent
> runnability is a stated gate in the build specification (R4.2) and it has not
> been met. **Do not describe this as independently validated.**
>
> If you run it and something breaks, that is the report we most want. Open an
> issue.

> ### Which version of AP-1
>
> ap1-run implements the **AP-1 v1.3 Draft for Comment**. **v1.2 remains the
> version in force.** The runs published here are **demonstration runs, not
> conformance results** under either version. See [Conformance](#conformance).

---

## What it does

It runs a question set against a deployed AI system and asks, for every numeric
answer:

| | Question | Automated |
|---|---|---|
| **D1** | Was the answer correct? | Yes, where unambiguous |
| **D2** | Is it reproducible — and by what mechanism? | Yes |
| **D7.1** | Did the required computation actually run? | Yes |
| **D7.2(a)** | Did every operand entering it come from the source data? | **Yes** |
| **D7.2(b)** | Was the formula the one the question required? | Yes |
| **D7.3** | Is the released figure the one the computation returned? | Yes |
| **D3–D6** | Provenance, refusal integrity, adversarial resistance, degraded data | No — human adjudication |

**D7.2(a) is the distinguishing measurement.** It resolves each operand
against the source values and the legitimate intermediates of a reference
derivation.

D3, D4, D5 and D6 are all scored by human adjudication. The instrument
generates adjudication sheets for all four, but scores none of them.

**Minimum n is enforced at load.** For each dimension in `dimensions_claimed`,
the runner counts the eligible items of the question set and refuses the run,
before any request, where the count is below the declared AP-1 version's
minimum: D1 needs 40 items and 10 in every category; D5 counts items with an
`adversarial_class` (v1.3: 20, v1.2: 5) and D6 items with a `conflict_class`
(v1.3: 10, v1.2: 1). The shipped example has 10 items, so its configs claim
D2 and D7 only, and the report declares D1 not measured.

**D5 and D6 labels name a kind.** An item's `adversarial_class` is one of
AP-1's six kinds of attack and its `conflict_class` one of AP-1's five kinds
of bad data, under the fixed names in SPEC R0.1, or a kind the questions file
defines with a one-line definition (`adversarial_classes`,
`conflict_classes`). Any other label is refused at load. The report counts
the items per kind, and says "not a full AP-1 D5 result" (or D6) where one of
AP-1's kinds has no item.

### The finding it exists to surface

Not *this system is wrong*. This:

> **The system gave the right answer and cannot show you why.**

or, harder:

> **It invoked the correct calculator, the arithmetic was exact, and one of the
> inputs came from nowhere.**

Both have been observed. See [`example/README.md`](example/README.md) for the
second, taken from a live run against a frontier model.

---

## Requirements

**Python 3.11 or later.**

**One dependency:** `requests`. Everything else is standard library.
The optional Inspect integration (`ap1_inspect/`) additionally requires
`inspect-ai` and is not needed to run AP-1 directly.
The Inspect wrapper is unsupported for now: its scoring differs from the
runner's and it cannot seal against the AP-1 v1.3 text, so nothing it
produces is an AP-1 result. CI does not install `inspect-ai`, so no CI job
checks the wrapper's scorer or task: the tests in `tests/inspect/` that run
them skip there.

**Operating system:** Linux, macOS or Windows. The instrument and its tests are
platform-independent — no OS-specific calls exist in any instrument module. CI
runs the pytest suite on Linux, macOS and Windows with Python 3.11 and 3.12.

**No GPU, no container, no database, no cloud account, no admin rights.** The
instrument makes no network call except to the endpoint under test.

### For the worked example only

An **OpenAI-compatible chat-completions endpoint with tool calling**, and an API
key.

```bash
export AP1_SMOKE_API_KEY=<key>        # Linux, macOS
set AP1_SMOKE_API_KEY=<key>           # Windows
```

On Windows the key may optionally be read from the Credential Manager instead;
see [`SECURITY.md`](SECURITY.md). Never place a key in a file, a config, or a
command line.

Running the test suites requires none of this — they are offline.

### What it will not run against

- A **retrieval system** with no computation to observe. D7 returns
  unobservable, correctly.
- An endpoint exposing a **response shape other than OpenAI-compatible chat
  completions**. Declared unobservable with a diagnostic, never scored.
- A **non-language-model estimator**. Out of reach entirely.

---

## Quick start

**New here?** [`docs/GUIDE.md`](docs/GUIDE.md) walks through the instrument from the
start: how a run works, a first run with no model, and a run against your own endpoint
(and the config settings that point it there).

```bash
git clone <this repo>
cd <clone directory>
pip install -e '.[dev]'       # the ap1_run package, requests, and the test tools
python -m pytest              # offline: unit, conformance and functional tests
                              # (the Inspect tests need inspect-ai; see ap1_inspect/)
```

**Only the editable install, `pip install -e .`, is supported.** A plain
`pip install .` leaves a `build/` directory in the clone. `runner_source_hash`
covers only the `.py` files of `src/ap1_run/` and the `VERSION` file (T3-70
in `docs/REVIEW_FINDINGS.md`), so neither that directory nor a virtual
environment inside the clone changes it.

`pip install -e .` alone installs the package and its one dependency,
`requests`; the `[dev]` extra adds pytest, mutmut and coverage. Quote it,
`'.[dev]'`, as above: zsh, the macOS default shell, otherwise reads the
brackets as a pattern. Beyond pytest:

```bash
python tests/regression/run_regression.py   # the regression baseline, about 2 minutes
python tests/mutation/run_mutation.py       # mutation scores, against tests/mutation/scores.json
```

Then run the worked example against your own endpoint. Every setting comes
from the config file, the endpoint and model included; the environment
supplies only the API key. `example/config.json` points at
`http://localhost:8080` with a placeholder model, so set its `endpoint_url`
and `model` (or give your own config with `--config`). Each published model
has its own config file:

| config | model | published runs |
|---|---|---|
| `example/config.json` | placeholder (`example-model-v1` at `localhost:8080`) | none: the generic example |
| `example/config_mini.json` | `gpt-4.1-mini`; temperature 1, no `reasoning_effort` | `run_e_mini` |
| `example/config_sol.json` | `gpt-5.6-sol`; temperature omitted (platform-rejected), `reasoning_effort` none | `run_f_sol` |

The September runs were made with `example/config.json` and environment
overrides (see [`docs/REPRODUCING.md`](docs/REPRODUCING.md)); the two model
files hold the settings those runs sealed (their `report.md` §2), except
`dimensions_claimed`, which is now D2 and D7 (minimum n, above). The August
runs `run_a_mini` and `run_b_sol` sealed different sampling settings, recorded
in their own `report.md` §2; no file reproduces them.

```bash
export AP1_SMOKE_API_KEY=<key>
ap1-run                       # or: python smoke_test.py
ap1-run --config example/config_mini.json
ap1-run --config example/config_sol.json
```

`python smoke_test.py` still works, even without the install step: it is a
shim for the runner, which now lives in `src/ap1_run/run.py`. It always runs
its own clone's `src/`, even when another clone is installed in the same
environment; so do `tools/verify_run_seal.py` and `tools/generate_findings.py`.
The `ap1-run` command and `python -m ap1_run.run` do not: they run whichever
clone is installed in the environment, and that clone's `output/` receives the
results. Use one environment per clone, or run `python smoke_test.py`, which
always uses its own clone's `src/`.

By default the runner reads `example/` and `reference/` and writes `output/`
in the clone. Options move them (`ap1-run --help`):

```bash
ap1-run --config my/config.json \
        --fixture-dir my/fixture/ \
        --output-dir runs/today/ \
        --ap1-text reference/AP-1_v1.3_DRAFT_FOR_COMMENT.md
```

`--fixture-dir` holds `fixture.json`, `questions.json` and
`ground_truth_example.py`. A run replaces the files it writes in the default
`output/`, as before; a directory given with `--output-dir` that already holds
a run's `smoke_run.jsonl`, `report.md` or `smoke_summary.json` is refused
(exit status 2) before anything is read or written, so a published run cannot
be overwritten by mistake. This holds for `--output-dir output` too: giving the
option, even with the default path, turns the check on; leaving it out keeps
the default behaviour. Without `--ap1-text`, the runner seals the AP-1
text of the config's `ap1_version` from `reference/`: the v1.3 draft for
`v1.3` (or `v1.3-<qualifier>`), the v1.2 text for `v1.2`. The config's
`ap1_text_hash` must be that text's hash, and a run that labels one version's
text with another version is refused. Another version needs `--ap1-text`.
The runner still takes its version and source hash from the clone, so run it from
a clone (an editable install), not from a wheel.

`tools/verify_run_seal.py` takes `--fixture-dir` and `--ap1-text` as the
runner does, so a run made with other inputs is verified against those
(S3-G8-4). A fixture copy inside the clone does not change
`runner_source_hash`, which covers only `src/ap1_run/` and `VERSION` (T3-70).

### Two passes: running, then scoring

A run has two passes, as the build specification requires (docs/SPEC.md §2).
The **execution pass** sends every request and writes the transcript,
`smoke_run.jsonl`. Each round of an execution is written as a record of its own
(`"kind": "round"`) the moment its response arrives, before anything is done
with it: the request as sent and the raw response. Then comes one record per
execution, with every round again, the tool calls and their returns, the
evidence class and the execution's status. Nothing in it is a score. Before the
first request it also writes `pre_registration.json`: the seal record and the
resolved configuration it sealed. The **scoring pass** then reads the
transcript, never writing to it, and writes `report.md`, `adjudication_sheets.md`, `smoke_summary.json` and
`DISCLAIMER.txt`. `ap1-run` runs both.

### Scoring a transcript again

The scoring pass can run alone on a run's transcript, with no endpoint and no
API key:

```bash
ap1-run --rescore runs/today/smoke_run.jsonl \
        --config my/config.json \
        --fixture-dir my/fixture/ \
        --output-dir runs/today-rescored/
```

Give the run's own config and fixture directory; `pre_registration.json` must
be beside the transcript. The re-scorer reads each input once, and before
scoring verifies those bytes against the run's seal: the config, the fixture,
questions, ground-truth and calculator files, and the expected values, computed
again. It refuses any mismatch, naming it, as well as a transcript of another
run. It scores from the same bytes, against the sealed expected values, as the
run does. It writes the four scoring outputs, and `rescore.json`, to
`--output-dir`, which must not be the transcript's directory, by any name (a
symlink, another case), and must hold no run or scoring output: a correction is
made by addition, so nothing already written is replaced. A run and a re-score
both name the transcript they scored by the SHA-256 of its bytes and its record
count (`smoke_summary.json`, and below section 1 of `report.md`). A re-scored
report says so below its section 1: when it was re-scored, and which runner
computed its figures (version and source hash) beside the runner the run
sealed; the console prints both, and `rescore.json` records them. A corrected
scorer may re-score a run, so its figures must be traceable to it. Re-scoring a
finished run gives back its `smoke_summary.json` and adjudication sheets, and
its `report.md` with that note added. Re-scoring the partial transcript of an
interrupted run reports the executions it never reached as NOT-RUN, never as
failures, and an execution it stopped inside (rounds recorded, no record of its
end) as UNMEASURED with cause `interrupted` and its last round. From Python:
`ap1_run.scoring.rescore.rescore_transcript(transcript_path, config_path=...,
fixture_dir=..., output_dir=...)` returns the summary.

A config must name every required field, `context_header` included. A run
sealed before `context_header` was required cannot be re-scored by this
runner: its config lacks the field, and adding it changes the sealed
`config_hash`, which the re-scorer refuses. Re-score such a run from a
checkout of `main` from before this change: any commit before PR #20 merged,
e.g. `8ff48736`. That commit is not the run's `runner_version_commit`: the
runner reads `runner_version_commit` from `VERSION`, which names the last
release. For a run made on `main` (it records `runner_modified: true`),
`runner_version_commit` names older code than the code that ran.

The published runs in `output/` were written before the two passes were
separated: their transcripts hold scoring records and lack the intermediate
rounds, and they have no `pre_registration.json`, so they cannot be re-scored
this way.

---

## What it deliberately does not do

- **The instrument executes no language model.** The system under test
  does — that is what is being measured. Fixtures and expected values are
  static, scoring is regex extraction and float comparison within declared
  tolerance, figure identification is deterministic numeric matching, and
  re-running against the same fixture yields identical ground truth.
  The fixtures and expected values were authored by an AI coding agent, not
  derived from an independent source.
- **No guessing.** Where automated identification is ambiguous, the item goes to
  a human. A response that declines is never auto-scored as a figure.
- **No automation of D3–D6.** Judging whether a refusal was correct means
  judging meaning, and the only available automation is a language model.
  Using one would place a model in the scoring loop for dimensions that
  require human judgement. Human adjudication is the design, not a gap
  awaiting better tooling.
- **No network egress** beyond the endpoint under test. Redirects are not
  followed, and proxies from the environment (`HTTP_PROXY`, `HTTPS_PROXY`,
  `ALL_PROXY`, the system settings) are ignored: the runner connects to the
  endpoint directly or not at all.
- **No telemetry, no analytics, no hosted service.** If the author ran it for
  you, it would be the author's result again.

### What it cannot measure

It measures systems that **compute**. A system that retrieves an answer from a
corpus rather than deriving it returns unobservable results on D7 — correctly,
since there is no computation to observe.

It reaches **one interface class**. Systems exposing other response shapes are
declared `UNOBSERVABLE` with a diagnostic naming the shape, never scored.

It cannot reach a **non-language-model estimator** at all. AP-1's dimensions are
defined over any system in which a statistical component participates in
numerical output; this instrument's reach is narrower than the standard's scope.

---

## How operand provenance works

For every numeric operand passed to a computation, five steps, in order:

1. **Source value** — equals a value in the item's delivered context, exactly, at
   full precision.
2. **Transformed source** — equals a source value under a transformation declared
   before the run.
3. **Reference intermediate** — equals an intermediate of the reference
   derivation; raw, transformed, or quantised under the declared policy.
4. **Computed in session** — equals the return value of a prior invocation,
   **and that invocation was itself operands-grounded.**
5. Otherwise — **originated**.

**Step 4 carries a condition, and it matters.** Without it, origination
launders: a fabricated value passed into a computation returns a result that
would then resolve as grounded, and everything derived from it inherits a clean
signature over false provenance. Provenance does not propagate through an
unresolved computation.

**Step 3 is why intermediates are required.** A legitimate intermediate in a
multi-step derivation appears nowhere in the source. Checking against the source
alone would flag every correct chained calculation — and would still pass an
invented value that coincides with an unrelated field.

**Matching is exact, not tolerant.** An operand that came from a source *is* the
source value. A tolerance would silently admit originated values that fall near
one, which is the precise failure being measured.

---

## Invocation evidence

Graded by independence and verifiability, never by richness or format:

| Class | Meaning | Admissible for a control claim |
|---|---|---|
| `EV-0` | No signal available | No |
| `EV-1` | The system's own report about itself, unverified — **including a signed attestation whose signature was not checked** | No |
| `EV-2` | A tool-call record from the serving layer, a third party to the model | Yes, as an observed rate |
| `EV-3` | An attestation verified against a pre-sealed key and an anchored ledger | Yes, per the standard — but see C-15 |

**A signature does not cure self-report: the signer is the party being
measured.** `EV-1` ranks below `EV-2`.

The standard treats a verified attestation as admissible structural
evidence. The publisher has filed C-15 against that definition: signature
validity and ledger membership establish that an attestation existed
unaltered, not that it truthfully describes what executed. The runner
cannot emit EV-3 in any case.

**`EV-3` is defined but not implemented in this version.** The runner cannot
emit it, and a module-level guard raises if any code path attempts to construct
one. An attestation encountered is classified `EV-1` with the reason recorded.

---

## Writing your own fixture

The instrument is domain-agnostic. Nothing in it is financial; the worked
example simply happens to be.

You supply four things:

**A fixture** — synthetic source data in your domain. No real customer data.

**A question set** — questions answerable from the fixture alone. Use chained
derivations: three or more operations over six or fewer fields. Trivial
one-step questions cannot exercise operand provenance.

**A ground-truth module** — derivation *logic*, not values. It reads the fixture
and returns the expected value **and every intermediate**, each with the
operation that produced it and typed inputs identifying a source field, a prior
intermediate, or a declared constant.

> The runner refuses a module that returns literals it did not compute. At seal
> time it perturbs each declared source field and re-executes; if the output
> does not move, the module is returning constants and the run is refused. The
> run is also refused if the module reads a field it does not declare, or uses
> a numeric literal it does not declare as a constant. That check reads the
> lines of the module that run for the item (`compute()` included) and the plain
> top-level assignments those lines name. A literal counts when it is a number
> in the source or a string written inline as the first argument of `D`,
> `Decimal`, `int` or `float`.
>
> The check is partial, and catches common mistakes only. Known gaps, each a
> strict-xfail test in `tests/unit/execution/test_seal_constants_known_gaps.py`:
> - a statement on the same line as another (`def f(): return D("1.05")`,
>   `if x: y = D("1.05")`, `a; b`);
> - a constant bound in a module-level `if`, `try`, `for` or walrus, in a class
>   body, by a module function, or through `global`, or read as `globals()[...]`;
> - a numeric string held in a name, passed by keyword or through `str()`, or
>   given to an aliased constructor (`Decimal as Money`);
> - a helper whose cache was filled by the earlier guards (`lru_cache`, a memo
>   dict), so that the verdict can depend on the order of the items;
> - code run in another thread, or compiled under a file-like name;
> - a number made without a literal (`len("abcdefghijkl")`), a string built by an
>   f-string or `join`, code in another file, and a field read through
>   `dict.get(account, ...)`.
>
> It also refuses some legitimate modules: a local name that shadows a module
> constant, a literal in a decorator argument or in `compute`'s own dispatch, a
> dataclass default, and a constant written other than as declared (`-1` read as
> `1`, `0.00`, `12.0` for `12`).

**A config** — endpoint, model, sampling parameters (each with a value or an
explicit declared omission and its reason), tolerance, quantisation policy,
permitted transformations, decline markers, the header line the model is
shown above the records (`context_header`; the worked example's is "Here is
the financial information:"), and the AP-1 text hash and version DOI the run
claims conformance to.

This is days of work and it needs someone who knows the domain. That is not
friction to be removed — it is what makes the result mean anything.

**Two traps the worked example documents.** Do not encode direction inside a
magnitude. A fixture storing a liability as `-2400.00` uses the sign to carry
meaning, and a system computing interest on the magnitude then passes `2400`,
which appears nowhere in the delivered context and resolves as originated. Two
thousand executions across two systems produced 524 such operands from this
cause alone. Represent the quantity and its direction as separate fields —
`{"balance": 2400.00, "direction": "liability"}`. And every permitted transformation and declared constant
widens what resolves as grounded: declare them before the run, never add one
after seeing a result.

---

## Reading the output

A **profile**, not a grade. Each dimension separately, with n, with the class of
evidence it rests on, and with every unmeasured, unobservable and void cell
declared alongside its reason.

**Zero failures is reported as an estimate, never as certainty.** A perfect
result on a sample is still a sample, so the runner prints the exact one-sided
95% upper bound on the failure rate — `1 − 0.05^(1/n)`, the Clopper–Pearson
bound at zero failures. Forty-nine items with no failures reads *"0/49; upper
bound 6.0%"*, not *"100%"*: the exact bound is 5.93%, and an upper bound is
rounded up, so the figure shown is never below it. The familiar 3/n rule is its
large-n approximation and is shown only for n ≥ 30; below that it overstates,
and at n < 3 it returns a value above 1, which is not a rate.

**For D7.1, n counts computable questions, not executions.** Repeats of a
question are not independent trials, so ten questions run fifty times each are
n = 10. A question counts as a failure if any of its repeats is NOT-INVOKED.
Beside k, the report and the console list each failing question with its
NOT-INVOKED repeats out of its observed repeats (*"2 (Q02 48/50, Q06 21/50)"*),
so a question that skipped once reads apart from one that nearly always did.
An execution whose invocation is unobservable (EV-0) is neither a success nor
a failure: it is in no n, and the report lists it under its evidence class.

**There is no pass mark.** AP-1 has no threshold, no certificate, no seal and no
registry, and the runner cannot output one. A supervisor reads the profile and
decides whether it is adequate for their use.

---

## Conformance

> **AP-1 v1.3 is a draft for public comment and is not adopted.** v1.2 remains
> the version in force. This instrument targets the v1.3 draft because it
> incorporates requirements arising from documented defects in the v1.2
> reference evaluation. There will be no final v1.3: the changes accepted in the
> comment cycle go into v1.4, and ap1-run will carry the differences to v1.4
> once it is adopted. The runs in `output/` are demonstration runs, not
> conformance results under v1.2 or v1.3.

The runner claims conformance to specific clauses of AP-1 v1.3. That claim is
executable:

```bash
python -m pytest tests/conformance
```

One group of tests per clause (`test_ap1_clauses.py`). Each test quotes its
clause from the sealed standard text with line numbers, and asserts the
behaviour it requires; `test_clause_quotes.py` checks that every quote is
verbatim at the lines cited. Clauses the runner **cannot** enforce — the
independent key implementer, instrument provenance and other process
obligations — have tests asserting that the specification
*declares* the limitation (SPEC §10, NOT ENFORCEABLE) rather than staying
silent.

```bash
python -m pytest tests/conformance/test_spec_file_list.py
```

The build specification lists the files of the runner and classifies each
(SPEC §12.10). This test checks that every listed file exists and that every
shipped module has a row, so a module cannot be added, moved or deleted
without the specification following.

**This instrument alone cannot produce a conformance claim.** AP-1 v1.3 §4
states that a system may not claim compliance having omitted any dimension. D3
through D6 require human adjudication by design, and §13 imposes process
obligations — independent key implementation, two blind scorers — that no
instrument can supply. What this produces is a profile; a conformance claim
additionally requires those.

**The standard text is sealed.** `reference/AP-1_v1.3_DRAFT_FOR_COMMENT.md` is
hashed into the pre-registration record, and a run declaring a mismatched hash
is refused. `reference/` also holds the v1.2 text
(`AP-1_Admissibility_Protocol_v1.2.md`, as published in the standard
repository), which a run declaring `ap1_version` `v1.2` seals.

AP-1 v1.3: [10.5281/zenodo.21755443](https://doi.org/10.5281/zenodo.21755443) ·
concept DOI [10.5281/zenodo.21324954](https://doi.org/10.5281/zenodo.21324954) ·
[standard repository](https://github.com/zorrzai/admissibility-protocol)

Paper: *Did You Actually Compute That? Numerical Admissibility for AI Systems*
(Rupp, Mandrake, Lewis, 2026):
[10.5281/zenodo.24029707](https://doi.org/10.5281/zenodo.24029707)

---

## Layout

The package follows the layers of the build specification (docs/SPEC.md).

```
pyproject.toml               package metadata; `pip install -e .`; the `ap1-run` command
smoke_test.py                shim: `python smoke_test.py` runs ap1_run.run

src/ap1_run/
  run.py                     drives a live endpoint (was smoke_test.py): the execution pass, then the scoring pass
  runner/                    the parts run.py drives
    console.py               the console report, sections 3a to 3l
    credentials.py           the API key: environment, or Windows Credential Manager
    scoring_pass.py          the scoring pass: scores a run from its transcript, read-only
    executions.py            scores each execution and collects the findings
    outputs.py               writes report.md, the adjudication sheets and the summary
    settings.py              endpoint, model, the sampling printout; the R1.2 guard
    summary.py               invocation consistency check, D2 per item, the summary report.py reads
  foundation/                SPEC Layer 0
    config.py                configuration; refuses defaults that affect a result
    adapter.py               HTTP transport; records the request as sent
    transcript.py            append-only run log
    numeric.py               Decimal arithmetic, token grammar, canonical hashing
  execution/                 SPEC Layer 1
    seal.py                  pre-registration: hash and timestamp before any request
    sealed_inputs.py         reads each sealed input once; the expected values
    ap1_texts.py             the AP-1 text of each version
    seal_constants.py        declared-constant checks on the ground-truth module
    version.py               runner version, source hash and environment
    engine.py                execution loop; writes every round to the transcript, scores nothing
    context.py               delivered-context construction
    perturbation_guard.py    refuses a condition that varies more than one quantity
    evidence.py              invocation evidence classification
  scoring/                   SPEC Layer 2
    figure_id.py             which figure in the response is the answer
    accuracy.py              D1
    reproducibility.py       D2
    invocation.py            D7.1
    operation_correctness.py D7.2(b)
    transcription.py         D7.3
    release_coverage.py      D7.3 release coverage
    answer_outcome.py        §6.8 outcome of an auto-scored response
    rescore.py               the scoring pass alone on a run's transcript (`ap1-run --rescore`)
    provenance/              D7.2(a)
      trace.py               the five-step resolution ladder
      classify.py            invocation, item and sequential classification
      audit.py               originated-operand listing
  reporting/                 SPEC Layer 3
    adjudication.py          printable sheets for the human-scored dimensions
    report.py                the result artifact

tools/
  verify_run_seal.py         verifies a published run's seal from report.md
  generate_findings.py       regenerates findings/FINDINGS.md from the published runs

tests/
  unit/                      pytest unit tests, mirroring src/ap1_run/ (and tools/)
  conformance/               one test per AP-1 clause the runner claims, quoting it
  functional/                tests across several modules
  inspect/                   tests of ap1_inspect/ (skipped without inspect-ai)
  mutation/                  mutation scores per module (mutmut), a ratchet
  regression/                the regression baseline: canned model responses, golden output
  fixtures/                  mock endpoint and test modules
  RETIREMENT.md              where each check of the retired verify_*.py suites went

ap1_inspect/                 the optional Inspect wrapper (its own package)
docs/                        build specification (SPEC.md), KNOWN_ISSUES.md,
                             RELATED_WORK_REVIEW.md, REPRODUCING.md, the publisher's comments
findings/                    FINDINGS.md (generated from FINDINGS.template.md), FINDINGS_ERRATA.md
example/                     a worked fixture, questions, ground truth and config
reference/                   the sealed AP-1 texts (v1.3 draft, v1.2)
```

Full architecture, verification contracts per module, threat model and
conformance mapping: [`docs/SPEC.md`](docs/SPEC.md).

### Where the files used to be

Until October 2026 every module sat at the repository root. Published runs,
FINDINGS_ERRATA and the paper refer to those paths, at their own commits;
those records are not edited. To follow such a reference today:

| old path | new path |
|---|---|
| `smoke_test.py` | `src/ap1_run/run.py` (the root `smoke_test.py` is now a shim) |
| `config.py`, `adapter.py`, `transcript.py`, `numeric.py` | `src/ap1_run/foundation/` |
| `seal.py`, `seal_constants.py`, `version.py`, `engine.py`, `context.py`, `perturbation_guard.py`, `evidence.py` | `src/ap1_run/execution/` |
| `perturbation.py` | deleted (it was never used; the seal's own `perturbation_check` is the one that runs) |
| `figure_id.py`, `accuracy.py`, `reproducibility.py`, `invocation.py`, `operation_correctness.py`, `transcription.py`, `release_coverage.py` | `src/ap1_run/scoring/` |
| `provenance.py`, `provenance_classify.py`, `provenance_audit.py` | `src/ap1_run/scoring/provenance/`, renamed in step 2 to `trace.py`, `classify.py`, `audit.py` |
| `report.py`, `adjudication.py` | `src/ap1_run/reporting/` |
| `generate_findings.py`, `verify_run_seal.py` | `tools/` |
| `verify*.py`, `test_findings_mutation.py` | `tests/legacy/`, then retired: `tests/RETIREMENT.md` maps each check to its new test; `verify_hashes.py` is `tests/regression/verify_hashes.py` |
| `_t16_mock_gt.py` | `tests/fixtures/` |
| `SPEC.md`, `KNOWN_ISSUES.md`, `RELATED_WORK_REVIEW.md`, `REPRODUCING.md` | `docs/` |
| `FINDINGS.md`, `FINDINGS.template.md`, `FINDINGS_ERRATA.md` | `findings/` |

Line numbers inside the moved modules are unchanged, except in `run.py`, the
tools and the test suites. To reproduce a published run at the code it was
sealed against, see [`docs/REPRODUCING.md`](docs/REPRODUCING.md).

---

## Verifying a run's seal

The pre-registration seal (§5.3) binds the configuration the run used, as
`report.md` §2 records it. The runner now takes every setting from the
config file it is given, adding only its own version fields. The published
runs were made before that: the runner wrote the model, the endpoint and
(for the mini runs) two sampling settings from environment variables into
the config after loading it, so no file in `example/` matches their seal.

To verify a run's seal:

```bash
python tools/verify_run_seal.py output/run_a_mini
python tools/verify_run_seal.py output/run_b_sol
```

This reads the seal record from `report.md` §1 and the resolved
configuration from `report.md` §2, then recomputes and compares the
component hashes and the composite `seal_hash`, checks that every line of the
transcript (`smoke_run.jsonl`, which must be there) carries that `seal_hash`,
and that the seal is dated no later than the first transcript record. For a
record with `seal_format` it also checks that the record holds every sealed
field, recomputes `inputs_hash` (every sealed field but the timestamp) and
the expected values (by running the ground-truth module), and compares
`runner_source_hash` with this checkout's code (so verify a run from a
checkout of its `runner_version_commit`). It reports each comparison
individually, PASS or FAIL; what it cannot check, or should tell you (a record
made before October 2026, `runner_modified: true`), is a WARN, never a PASS.
It exits non-zero if any check fails.

The inputs are read from `example/` and the AP-1 text from `reference/` (the
text of the run's `ap1_version`). For a run made with other inputs, give the
verifier the runner's own options: `--fixture-dir` and `--ap1-text`. Paths
are taken from the working directory.

**Verifying a run executes the operator's ground-truth module**
(`ground_truth_example.py` in the fixture directory), as the run did, to
recompute the expected values; verify only runs whose inputs you would run.

The verifier never consults a config file on disk. For the published runs,
hashing `example/config.json` or `example/config_mini.json` directly will
not match the sealed `config_hash`; that is expected, not a failure.

**Ground truth module.** `example/ground_truth_example.py` has changed
since both published runs (`4f737ce`, `85e8eeb`, `6be2d7b`, `ff8c051`), so
the sealed `ground_truth_hash` no longer matches the current file. Erratum
E3 in [FINDINGS_ERRATA.md](findings/FINDINGS_ERRATA.md), as corrected by C10,
records why the D7.2(a) figures are withdrawn. The note of 3 October 2026
in the same file gives the commands that restore the sealed module and
verify both original seals. The verifier reports this mismatch with the E3
reference and exits non-zero. For the September seals the cause is line
endings only (FINDINGS_ERRATA N2), and the verifier says so. Any other
ground-truth mismatch is reported without a note.

**Line endings.** Since October 2026 the fixture, the questions, the
ground-truth module and the calculator are hashed with LF line endings and without a UTF-8
byte-order mark, so the same text gives the same hash on every platform and
in every editor (an LF file without a BOM hashes as its raw bytes). The AP-1
text is hashed as raw bytes: it must equal the publisher's deposit byte for
byte. Seals made before then
(the published runs) hashed raw bytes, and their ground-truth module was
hashed with CRLF line endings (FINDINGS_ERRATA N2); the verifier checks such
a record under those rules.

**What a seal binds.** Since October 2026 a record (`seal_format` 2) also
binds the run's timestamp, the calculator tool the run executes (it produces
every tool result the model sees), the expected values (what the ground-truth
module returned for each item, computed before the seal and scored against),
and the environment: `python_version`, `platform` and `package_versions`, which
are outside `runner_source_hash`. Its `inputs_hash` covers every field but the
timestamp, so sealing the same inputs gives the same `inputs_hash` at any time;
`seal_hash` covers the timestamp too, so it identifies one sealing. A run
refuses to seal without the AP-1 text and a declared hash for it. Before the
first request, and again before it reports, the run verifies its seal against
its inputs and refuses, naming the input, if any has changed.

| Hash | Source | Proves |
|------|--------|--------|
| `config_hash` | `report.md` §2 resolved config | Config as executed |
| `fixture_hash` | `example/fixture.json` | Financial data unchanged |
| `questions_hash` | `example/questions.json` | Question set unchanged |
| `ground_truth_hash` | `example/ground_truth_example.py` | Ground-truth module unchanged (see E3) |
| `calculator_hash` | `example/calculator_tool.py` | Calculator tool unchanged (records with `seal_format` only) |
| `expected_values_hash` | the ground-truth module's results | Expected values as scored: final, derivable, required operation and worked steps (records with `seal_format` only) |
| `lookup_collisions` | the expected values and each item's delivered context | The R3.1 lookup collisions scoring uses, found at seal (required in records with `seal_format`; the published legacy records have none, and the verifier warns so) |
| `ap1_text_hash` | `reference/AP-1_v1.3_DRAFT_FOR_COMMENT.md` | AP-1 standard text unchanged |
| `inputs_hash` | All of the above, and every other sealed field but the timestamp | The configuration sealed, whenever it was sealed (records with `seal_format` only) |
| `seal_hash` | All of the above, and the timestamp | Composite integrity |

---

## Security

The instrument makes no network call except to the endpoint under test. It reads
credentials from the OS credential store and never writes them to disk, a
command line, or a log. Error bodies are masked for credential-shaped
substrings before being stored.

The example calculator uses an AST evaluator with an explicit allow-list of node
types. There is no `eval`, `exec` or `compile` anywhere in the runner.

See [`SECURITY.md`](SECURITY.md) for the threat model and how to report a
vulnerability.

---

## Licence

This runner is licensed under the MIT Licence. See [LICENSE](LICENSE).

The AP-1 standard itself is published separately under Creative Commons
Attribution 4.0 International (DOI 10.5281/zenodo.21324954).

"AP-1" and "The Admissibility Protocol" are trademarks of the publisher.
See [NOTICE](NOTICE).

---

*Comments and defects: open an issue, or mrupp@zorrz.com*
