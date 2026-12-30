"""
goals.py: the right answers, worked out in plain Python, without Simple Steps.

    python goals.py                      compare every goal with the recorded results
    python goals.py sales-report --show  print a goal's sheets
    python goals.py --write              refresh the tables in each goal.md

Each use case has a ``goal.py``: for each workflow, a function that returns
its sheets by name, made with pandas. These are the target. The syntax and
the tools may change; the sheets named here must keep these values.

A workflow may have extra steps the goal doesn't name. A sheet's columns may
be in any order, its rows may not. A picture or chart is only checked to be
one: what it draws isn't compared.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import sys

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from playground import ROOT, use_cases

FAILED, PICTURE, CHART = "✗", "(picture)", "(chart)"
#: how many rows of a sheet goal.md shows
SHOWN = 6


def load(name: str):
    """Use case *name*'s goal.py, as a module."""
    spec = importlib.util.spec_from_file_location(f"goal_{name.replace('-', '_')}", ROOT / name / "goal.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def plain(value: object) -> object:
    """A goal's cell as something that can be compared: a number, text, or a mark."""
    if isinstance(value, Exception):
        return FAILED
    if isinstance(value, go.Figure):
        return CHART
    if isinstance(value, np.ndarray):
        return PICTURE
    if value is None or value is pd.NA or (isinstance(value, float) and math.isnan(value)):
        return None
    return value.item() if isinstance(value, np.generic) else value


def recorded(cell: object) -> object:
    """A workflow's cell, as check.py reads it, in the same terms."""
    if isinstance(cell, dict) and "state" in cell:
        return None if cell["state"] == "absent" else FAILED if cell["state"] in ("failed", "blocked") else cell["state"]
    if isinstance(cell, dict) and "cell_type" in cell:
        return {"image": PICTURE, "plotly": CHART}.get(cell["cell_type"], cell["cell_type"])
    return cell


def sheets(name: str) -> dict[str, dict[str, dict]]:
    """Each workflow's goal: its sheets, as columns and rows."""
    out = {}
    for workflow, goal in load(name).GOALS.items():
        out[workflow] = {}
        for sheet, table in goal().items():
            if isinstance(table, go.Figure):
                table = pd.DataFrame({sheet: [table]})
            rows = [[plain(table.iloc[i, j]) for j in range(table.shape[1])] for i in range(len(table))]
            out[workflow][sheet] = {"columns": [str(c) for c in table.columns], "rows": rows}
    return out


def same(a: object, b: object) -> bool:
    numbers = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (a, b))
    return math.isclose(a, b, abs_tol=1e-6) if numbers else type(a) is type(b) and a == b


def misses(name: str, found: dict) -> list[str]:
    """Where *found*, workflow results as check.py reads them, isn't the goal."""
    out = []
    to_repair = getattr(load(name), "TO_REPAIR", set())
    for workflow, wanted in sheets(name).items():
        if workflow in to_repair:
            continue
        if workflow not in found:
            out.append(f"{workflow}: no such workflow")
            continue
        for sheet, goal in wanted.items():
            where, got = f"{workflow}.{sheet}", found[workflow].get(sheet)
            if got is None:
                out.append(f"{where}: no such step")
            elif sorted(got["columns"]) != sorted(goal["columns"]):
                out.append(f"{where}: columns are {got['columns']}, the goal has {goal['columns']}")
            elif len(got["rows"]) != len(goal["rows"]):
                out.append(f"{where}: {len(got['rows'])} rows, the goal has {len(goal['rows'])}")
            else:
                at = [got["columns"].index(c) for c in goal["columns"]]
                wrong = next(((i, c, recorded(row[j]), want)
                              for i, (row, right) in enumerate(zip(got["rows"], goal["rows"]))
                              for c, j, want in zip(goal["columns"], at, right)
                              if not same(recorded(row[j]), want)), None)
                if wrong:
                    out.append("{}: row {}, {}: {!r}, the goal is {!r}".format(where, *wrong))
    return out


def as_markdown(sheet: dict) -> str:
    def text(value: object) -> str:
        return "" if value is None else str(value).replace("|", "\\|").replace("\n", "<br>")
    lines = ["| " + " | ".join(sheet["columns"]) + " |", "|" + "---|" * len(sheet["columns"])]
    lines += ["| " + " | ".join(map(text, row)) + " |" for row in sheet["rows"][:SHOWN]]
    more = len(sheet["rows"]) - SHOWN
    return "\n".join(lines) + (f"\n\n*and {more} more rows*" if more > 0 else "")


def written(name: str) -> str:
    """goal.md with its results filled in from goal.py: the last column of each
    list of sheets (rows), and the table between each pair of ``<!-- -->`` marks."""
    goal, workflow, out = sheets(name), None, []
    text = (ROOT / name / "goal.md").read_text(encoding="utf-8")
    for line in text.split("\n"):
        if heading := re.match(r"## `([^`]+)`", line):
            workflow = heading[1]
        if (step := re.match(r"\| `([^`]+)` \|", line)) and workflow:
            cells = line.rstrip().rstrip("|").split("|")
            line = "|".join(cells[:-1]) + f"| {len(goal[workflow][step[1]]['rows'])} |"
        out.append(line)
    return re.sub(r"<!-- sheet ([\w-]+)\.(\w+) -->\n.*?<!-- end -->",
                  lambda m: f"<!-- sheet {m[1]}.{m[2]} -->\n{as_markdown(goal[m[1]][m[2]])}\n<!-- end -->",
                  "\n".join(out), flags=re.S)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("names", nargs="*", help="use cases (default: all)")
    parser.add_argument("--show", action="store_true", help="print the goal's sheets")
    parser.add_argument("--write", action="store_true", help="refresh the tables in goal.md")
    args = parser.parse_args()
    names = args.names or use_cases()
    unknown = sorted(set(names) - set(use_cases()))
    if unknown:
        parser.error(f"no use case called {', '.join(unknown)}; there are: {', '.join(use_cases())}")
    failed = 0
    for name in names:
        if args.show:
            for workflow, found in sheets(name).items():
                for sheet, table in found.items():
                    print(f"\n{workflow}.{sheet}\n{as_markdown(table)}")
        if args.write:
            (ROOT / name / "goal.md").write_text(written(name), encoding="utf-8")
        path = ROOT / name / "expected.json"
        wrong = misses(name, json.loads(path.read_text(encoding="utf-8"))) if path.exists() else ["no expected.json yet"]
        if written(name) != (ROOT / name / "goal.md").read_text(encoding="utf-8"):
            wrong.append("goal.md is out of date: python goals.py --write")
        failed += bool(wrong)
        print(f"{'MISS' if wrong else 'ok  '} {name}")
        for line in wrong[:10]:
            print(f"       {line}")
    print(f"\n{len(names) - failed}/{len(names)} use cases reach their goal")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
