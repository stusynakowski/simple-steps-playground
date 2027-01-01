# simple-steps-playground

Example workflows for Simple Steps that **must work**. The repo has two jobs:

1. **A try-it-out pack for users.** Each use-case folder is a small Simple Steps app (tools, sample
   data, ready-made workflows). Users install everything (core, the app, the agent) and open them in
   the browser. README.md is written for them.
2. **A shared test suite.** core (`../simple-steps-core`), the app (`../Simple_Steps`) and the agent
   (`../simple-steps-agent`) install this repo as a test dependency and run every workflow. A wrong
   answer then lands in one layer: core, the app's adapter, or the screen.

## Decided (owner, 2026-12-31)

- **The examples move here from core.** Core's `simple_steps_core.examples` (20 examples, each
  with tools, steps and what every step should give, plus the harness `names`, `open`, `check`,
  `compare`, `play`, `from_saved`, `Scenario`) will live here. Core then keeps only small fixtures
  for its own unit tests.
- **Install split.** `pip install simple-steps-playground` = the test layer, which needs **core
  only**. `pip install "simple-steps-playground[app]"` (and `requirements.txt`) = core, the app
  and the agent, for users. Core must be able to test itself without the app, because the app
  pins core and the reverse would be a cycle.
  - So tools import `simple_step_tool` / `simple_step_resource` from core
    (`simple_steps_core.lang`), not from `SIMPLE_STEPS`. Only `*/app.py`, `playground.py`,
    `check.py`, `known_issues.py` and `core_examples/serve.py` may import the app.
  - Libraries the tools need (pandas, numpy, plotly, Pillow) go in the base install, so every
    workflow runs in tests.
- **The cost, accepted:** when a core change is *meant* to change what a step gives, the new
  results are recorded here first, then the repos bump their pin of this repo. Never record a
  result that misses the goal (`goal.py`).

## The plan, one piece at a time (confirm each with the owner before it lands)

1. **Make this repo installable with core alone.** A `pyproject.toml` with the `[app]` extra;
   switch the 9 use cases' `tools.py` to core's imports (all still import `SIMPLE_STEPS`); a package (`simple_steps_playground`) with
   `names()` / `open(name)` that opens a use case's saved workflow in a core `Kernel`; a pytest
   that runs every workflow through core alone and compares the results with `goal.py`. Before
   editing, run each use case on core alone and report any that only work through the app.
   Nothing in core changes.
2. **Bring core's 20 examples in**, checked here against core. *Done* (`7c492d5`):
   `core_examples/` is a copy of core **2.0.0a6** (`90870d4`, per `core_examples/COPIED_FROM`),
   its tools importing core only; `copy_core_examples.py` shows where the copy differs from core's
   and recopies (`--write`). `tests/` runs them by layer: `test_core.py`, `test_app.py`,
   `test_agent.py`, `test_ui.py`, `test_playground.py`.
3. **Core's acceptance tests read this repo**, pinned by commit, skipped with the reason if it
   isn't installed. That piece is done in core, not here.
4. **Remove `simple_steps_core.examples` from core**, and point the app's three test files
   (`tests/test_core2_examples.py`, `test_examples.py`, `test_core2_routes.py`) here.

Open questions for the owner, not yet answered: one format or two (the saved workflow +
`goal.py` + `expected.json` used here, versus core's Python examples with recorded `expected`);
the package name; where core's test-only examples (mistakes, fixtures, lazy, run-feedback) sit,
e.g. a `tests-only/` folder that isn't listed for users.

## What's here now

- 9 use cases: bike-rides, flaky-services, forecast-tuning, photo-qc, sales-report, sensor-watch,
  study-analysis, support-inbox, survey-cleanup. Each one has `README.md`, `goal.md`, `goal.py`
  (the same sheets in plain pandas: the target, syntax-free), `app.py`, `tools.py`, `data/`,
  `workflows/*.simple-steps-workflow` (format 2, `"core": "2.0"`) and `expected.json`.
- `check.py` runs every workflow through the **app's HTTP routes** and compares the results with
  the goals and `expected.json` (`--record`, `--show`). This stays the app's check.
- `goals.py` compares the recorded results with `goal.py`. `known_issues.py` checks whether each
  known core/app problem is still there.
- `requirements.txt` pins the app by commit (`334515a`, core 2.0.0a6). The
  app's `scripts/playground_check.py` runs `check.py` and `known_issues.py` against its own
  checkout.

## How we work (same as core)

- **Verify a claim by running it, never by reading docs.**
- Small pieces. Each one gets its tests and every check green; then docs, commit and push.
  Confirm each behaviour change with the owner first.
- Use core's words (`../simple-steps-core/docs/design/expression-grammar/step.md` §2): step, tool,
  modifier, pick, sheet, cell, workflow, kernel. To find core's API, run it; the decisions are in
  `../simple-steps-core/docs/design/expression-grammar/decisions.md`.
- Don't edit core, the app or the agent from here. Say what they need, and the owner takes it to
  that repo's session.
- Someone else may be working in this tree. Commit only your own files and never `git stash`.

## Commands

```bash
.venv/bin/python check.py                 # every workflow through the app; compare with goals and expected.json
.venv/bin/python goals.py                 # recorded results against goal.py
.venv/bin/python known_issues.py          # which known problems are still there
.venv/bin/python copy_core_examples.py    # what differs from core's own examples (--write to recopy)
.venv/bin/pip install -e ../simple-steps-core -e ../Simple_Steps   # test against local checkouts
```
