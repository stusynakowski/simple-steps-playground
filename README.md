# Simple Steps Playground

*Example use cases you can open, run and change in
[Simple Steps](https://github.com/stusynakowski/Simple_Steps).*

Each folder is a small, complete Simple Steps app: its tools, sample data and ready-made
**workflows**. Open one, run it, click any cell to see how it was made, then change a step and see
what happens. You don't need to write Python, an account or a network connection.

## Get started

You need **Python 3.13**.

```bash
git clone https://github.com/stusynakowski/simple-steps-playground.git
cd simple-steps-playground
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

simple-steps run sales-report/app.py
```

The app opens in your browser. Open a workflow from the project **Workspace / workflows** and press
**Run Workflow**.

## The use cases

| Use case | What it does | What it shows |
|---|---|---|
| [sales-report](sales-report/) | revenue by month, products by profit | files, a join, totals, charts |
| [study-analysis](study-analysis/) | did a treatment help? | filter, fuse, statistics, a box plot |
| [bike-rides](bike-rides/) | rides against the weather | stacked files, a line fit, a scatter plot |
| [support-inbox](support-inbox/) | sorts tickets and drafts replies | resources, a stand-in or real language model |
| [photo-qc](photo-qc/) | finds dark, bright and blurry photos | images and charts in cells |
| [sensor-watch](sensor-watch/) | finds spikes in temperature readings | gaps, rolling and per-group values |
| [survey-cleanup](survey-cleanup/) | tidies hand-typed answers | failures with a default, lists into rows |
| [forecast-tuning](forecast-tuning/) | tries settings and keeps the best | sweeps, a heatmap, running totals |
| [flaky-services](flaky-services/) | fails on purpose, in several ways | retries, blocked cells, steps to repair |

New here? Start with `sales-report`. Each folder's README says what to try changing,
and its `goal.md` says what every sheet should hold.

To run several at once, each on its own port:

```bash
python playground.py                              # list them
python playground.py sales-report sensor-watch    # start two
python playground.py all --no-browser             # start all; Ctrl-C stops them
```

## How to read a workflow

A workflow is a list of **steps**, read from top to bottom. Each step is one line, and makes one table:

```python
orders       = load_table(path="data/orders.csv")
with_revenue = revenue_of[mod.assign(), mod.name("revenue")](wf["orders"])
big_orders   = is_big_order[mod.filter()](wf["with_revenue"], threshold=100)
```

- **`revenue_of`** is a **tool**: a function someone wrote.
- **`[mod.assign()]`** says *how* to apply it: here, once per row, adding a column.
- **`wf["orders"]`** is the table an earlier step made.

## The goals

Every use case has its goal written down twice, without any Simple Steps syntax:

- **`goal.md`**: the question, each sheet in order (what it's made from, what to do, how many rows),
  and the results.
- **`goal.py`**: the same sheets made with plain pandas.

These are the target. When Simple Steps or its syntax changes, rewrite the workflow and leave the goal
alone: `check.py` compares every workflow with it. Charts and pictures are only checked to be there,
not what they draw.

```bash
python goals.py                          # compare the recorded results with the goals: a few seconds
python goals.py study-analysis --show    # print a goal's sheets
python goals.py --write                  # refresh the tables in goal.md after changing a goal.py
```

## Test a new version of Simple Steps

```bash
pip install --upgrade --force-reinstall --no-cache-dir -r requirements.txt
python check.py            # run every workflow; compare with the goals and the last recorded results
python known_issues.py      # which known problems are still there
```

`check.py` starts each app and runs its workflows through the same requests the browser makes. It
doesn't test the screen itself. If it reports a difference, Simple Steps changed how a step behaves:
either that is a bug to fix there, or it's intended and you accept it with `python check.py --record`.
Results that miss the goal are never recorded.

`check.py` takes one to four minutes, or name one use case to check just that. The longest is
`sales-report`, where a step can take several seconds:
steps get slower the deeper a workflow is, which is the first item in `known_issues.py`. The sample
data is kept small for the same reason.

To try a local copy instead: `pip install -e ../simple-steps-core -e ../Simple_Steps`.

## Test each part on its own

`tests/` runs core's own example workflows through each part of Simple Steps, so a wrong answer
points at the part that gave it:

| File | Tests | How |
|---|---|---|
| `test_core.py` | core | runs the examples with no app, saves and reloads them, changes them step by step, and checks that mistakes say why |
| `test_app.py` | the app | the same examples through a running server |
| `test_agent.py` | the agent's builder | a scripted model's formulas, checked by core. Not the copilot in the app, which can't use core 2.0 tools yet |
| `test_ui.py` | the screen | two examples opened and run in Chrome |
| `test_playground.py` | this repo | the recorded results against the goals |

```bash
pip install -r requirements-test.txt
pytest                         # all of it: two to three minutes
pytest tests/test_core.py      # core only: under a minute
```

If `test_core.py` fails, look in core. If only `test_app.py` fails, look in the app.
A test marked as an expected failure is a known problem. When the problem is fixed, the test fails to
say so: remove its mark.

The examples are in [core_examples](core_examples/), which other tests can import too.

## Add a use case

```
my-use-case/
├── README.md        what it does (first line), the workflows, what to try
├── goal.md          the question, the sheets, the results: write this first
├── goal.py          the same sheets in plain pandas
├── app.py           starts Simple Steps with these tools: copy one from another folder
├── tools.py         functions marked with @simple_step_tool
├── data/            small sample data
├── workflows/       build them in the app and save, or copy one and edit it
└── expected.json    written by: python check.py --record my-use-case
```

A tool is an ordinary Python function. People see its name, types and docstring:

```python
from SIMPLE_STEPS import simple_step_tool

@simple_step_tool
def word_count(text: str) -> int:
    """Count the words in a piece of text.

    Args:
        text: the text to count.
    """
    return len(text.split())
```

Before recording, look at the results with `python check.py --show my-use-case`.

## Related repos

- [Simple Steps](https://github.com/stusynakowski/Simple_Steps): the app
- [simple-steps-core](https://github.com/stusynakowski/simple-steps-core): the engine
