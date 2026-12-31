"""
known_issues.py: problems in Simple Steps found while building these examples.

    python known_issues.py

Reproduces each one in a few lines and says whether the installed version
still has it. Run it after updating core or the app. When one is fixed, the
example that works around it (named below) can be written the plain way.
"""

from __future__ import annotations

import tempfile
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from simple_steps_core import lang
from simple_steps_core.engine import Kernel
from SIMPLE_STEPS import simple_step_resource, simple_step_tool


@simple_step_tool
def pi_facts(city: str) -> dict:
    """Two facts about a city's name."""
    return {"upper": city.upper(), "length": len(city)}


@simple_step_tool
def pi_picture(n: int) -> np.ndarray:
    """A picture."""
    return np.full((160, 240, 3), n, dtype=np.uint8)


@simple_step_tool
def pi_mean(picture: np.ndarray) -> float:
    """A picture's mean."""
    return float(picture.mean())


@simple_step_tool
def pi_same(n: int) -> int:
    """The number given."""
    return n


@simple_step_tool
def pi_count(table: pd.DataFrame) -> pd.DataFrame:
    """A small summary of a table."""
    return pd.DataFrame({"column": list(table.columns), "rows": len(table), "kind": "x"})


@simple_step_resource
class PiDatabase:
    """A resource whose tool is marked with the app's decorator."""

    @simple_step_tool
    def look_up(self, n: int) -> int:
        """The number given."""
        return n


def last_step(*steps: tuple[str, str], resources=(), folder=None) -> tuple[str, list[str], list]:
    """The steps, each given as text and run: the last one's status, problems and columns."""
    k = Kernel(tools=[pi_facts, pi_picture, pi_mean, pi_same, pi_count], resources=list(resources),
               **({"folder": folder} if folder else {}))
    w = k.workflow
    for r in resources:
        w.define("db", r.__name__)
    w["t"] = pd.DataFrame({"city": ["SF", "NYC"], "n": [1, 2]})
    for name, text in steps:
        w[name] = text
    w.run()
    step = w[steps[-1][0]]
    if folder:
        k.flush()
    return str(step.status), [p.message for p in step.status.problems], list(step.data.sheet.columns)


def reading_a_summary() -> str:
    k = Kernel(tools=[pi_same, pi_count])
    w = k.workflow
    w["s0"] = pd.DataFrame({"n": range(12), **{c: ["x"] * 12 for c in "abcde"}})
    for i in range(1, 4):
        w[f"s{i}"] = f'pi_same[mod.assign(), mod.name("m{i}")](wf["s{i - 1}"])'
    w["summary"] = 'pi_count[mod.pipe()](wf["s3"])'
    w.run()
    start = time.perf_counter()
    step = k.handle({"type": "Snapshot"})["steps"][-1]["id"]     # read as the app reads it
    rows = k.handle({"type": "GetSheet", "step": step, "start": 0, "stop": 50})["row_count"]
    took = time.perf_counter() - start
    return "" if took < 0.5 else (f"{took:.1f} s to read {rows} rows made from 12. GetSheet's ledger.columns "
                                  "looks up every input cell for every output cell")


def pivot_before_run() -> str:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "t.csv"
        path.write_text("day,city,n\n1,SF,1\n1,NYC,2\n")
        status, problems, _ = last_step(
            ("file", f'load_table(path="{path.as_posix()}")'),
            ("wide", 'pivot(wf["file"], index="day", columns="city", values="n")'))
    return "" if status == "completed" else f"{status}: {problems}"


def row_condition_as_text() -> str:
    status, problems, _ = last_step(("kept", 'wf["t"][cols["n"] > 1]'))
    return "" if status == "completed" else f"{status}: {problems}"


def widen_on_a_tool() -> str:
    status, problems, columns = last_step(("wide", 'pi_facts[mod.widen()](wf["t"])'))
    return "" if status == "completed" and "upper" in columns else f"{status}: {problems}"


def picture_kept_beside_a_result() -> str:
    # kept in a folder, as the app keeps a workflow: big cells are then put on disk
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        status, problems, _ = last_step(
            ("pictures", 'pi_picture[mod.assign(), mod.name("picture")](wf["t"])'),
            ("means", 'pi_mean[mod.assign(), mod.name("mean")](wf["pictures"])'), folder=folder)
    return "" if status == "completed" and not problems else f"{status}, but says: {problems[:1]}"


def slower_with_every_step() -> str:
    k = Kernel(tools=[pi_same])
    w = k.workflow
    w["s0"] = pd.DataFrame({"n": [1, 2, 3]})
    took = []
    for i in range(1, 9):
        w[f"s{i}"] = f'pi_same[mod.map(), mod.name("n")](wf["s{i - 1}"])'
        start = time.perf_counter()
        w[f"s{i}"].run()
        took.append(time.perf_counter() - start)
    # the same three calls each time, so the eighth step should cost about what the second does
    if took[7] < 5 * took[1]:
        return ""
    return (f"step 2 took {took[1] * 1000:.0f} ms, step 8 {took[7] * 1000:.0f} ms. Each status check asks every "
            "earlier step again, and Kernel's tool_code re-reads the tool's source each time")


def app_decorator_on_a_resource() -> str:
    status, problems, _ = last_step(
        ("found", 'res["db"].look_up[mod.map()](wf["t"])'), resources=[PiDatabase])
    return "" if status == "completed" else f"{status}: {problems}"


def time_limit() -> str:
    status, problems, _ = last_step(("quick", 'pi_same[mod.map(), mod.timeout(seconds=20)](wf["t"])'))
    return "" if status == "completed" else f"{status}: {problems}"


def setting_given_a_step() -> str:
    status, problems, _ = last_step(("sorted", 'mod.sort(by=wf["t"])(wf["t"])'))
    return "" if status == "invalid" and problems else f"{status}: {problems}"


#: what should work, where the fix belongs, how the examples get by, the check
ISSUES = [
    ("a step deep in a workflow runs about as fast as an early one",
     "core", "short chains of steps", slower_with_every_step),
    ("the small result of a whole-table tool, mod.pipe(), is quick to read",
     "core", "whole-table tools are only used for charts", reading_a_summary),
    ("pivot over a file step that hasn't run yet (in the app, the workflow can't be opened: HTTP 500)",
     "core", "mod.select(columns=[...]) before pivot, in sensor-watch", pivot_before_run),
    ('a step written as a row condition, wf["t"][cols["n"] > 1], as docs/guide.md section 6 shows',
     "core", "a yes/no tool with mod.filter()", row_condition_as_text),
    ("tool[mod.widen()], listed in docs/spec-sheet.md section 2",
     "core", "not used here", widen_on_a_tool),
    ("a picture kept beside a new column with mod.assign(), without a warning about the plan",
     "core", "none: photo-qc shows the warning", picture_kept_beside_a_result),
    ("the app's @simple_step_tool on a resource's method, in a core 2.0 workflow",
     "app", "core's decorators, in support-inbox and photo-qc", app_decorator_on_a_resource),
    ("mod.timeout(seconds=...)",
     "app: its core pin", "not used here", time_limit),
    ('a setting given a step, mod.sort(by=wf["t"]), is refused as other mistakes are: kept, saying why',
     "core, which raises; and the app, which opens the workflow without the step and doesn't say so",
     "not used here", setting_given_a_step),
]


def main() -> None:
    print(f"simple-steps {version('simple-steps')}, simple-steps-core {version('simple-steps-core')}"
          f" (from {Path(lang.__file__).parents[2]})\n")
    left = 0
    for what, where, around, check in ISSUES:
        try:
            wrong = check()
        except Exception as exc:                      # raising is one way to be broken
            wrong = f"raised {type(exc).__name__}: {exc}"
        left += bool(wrong)
        print(f"{'still there' if wrong else 'works      '}  {what}")
        if wrong:
            print(f"             {wrong[:220]}\n             fix in {where}; worked around by: {around}")
    print(f"\n{left} of {len(ISSUES)} still there")


if __name__ == "__main__":
    main()
