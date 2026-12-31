"""
check.py: run every workflow the way the browser does, and compare the results.

    python check.py                      check every use case
    python check.py sales-report         check one or more
    python check.py --show sales-report  also print each step's table
    python check.py --record             accept today's results as the expected ones

Each workflow gets a server on a free port, four at once. It is loaded,
opened, run a step at a time and read back through the routes the UI calls.
The result is compared with the use case's ``expected.json``: each step's
status, columns, number of rows and cell values. An image, table or chart is
compared by its type only. After updating Simple Steps, a difference here is
something that changed in the platform.

Results are also compared with ``goal.py``, the right answers in plain Python
(``goals.py``); ``--record`` refuses results that miss the goal.

Exits 1 if anything differs.
"""

from __future__ import annotations

import argparse
import http.cookiejar
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

import goals
from playground import ROOT, free_port, serve_command, use_cases

#: servers running at once: enough to be quick, few enough for a laptop
AT_ONCE = min(4, os.cpu_count() or 1)


class Browser:
    """The app's HTTP API, asked as the browser asks it (its session cookie kept)."""

    def __init__(self, base: str) -> None:
        self.base = base
        jar = urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        self._open = urllib.request.build_opener(jar).open

    def _ask(self, request, refusals: bool = False) -> object:
        try:
            with self._open(request, timeout=120) as reply:
                return json.loads(reply.read() or b"null")
        except urllib.error.HTTPError as exc:
            body = exc.read()
            if exc.code == 400 and refusals:       # a step that can't run; its status says why
                return json.loads(body)
            raise RuntimeError(f"HTTP {exc.code}: {body.decode(errors='replace')[:500]}") from None

    def get(self, path: str, **params) -> object:
        query = f"?{urllib.parse.urlencode(params)}" if params else ""
        return self._ask(f"{self.base}{urllib.parse.quote(path)}{query}")

    def post(self, path: str, body: dict, refusals: bool = False) -> object:
        return self._ask(urllib.request.Request(
            f"{self.base}{path}", data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"}, method="POST"), refusals)


def simplify(value: object) -> object:
    """A value as it is recorded: floats rounded, so machines agree."""
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, list):
        return [simplify(v) for v in value]
    if isinstance(value, dict):
        return {k: simplify(v) for k, v in value.items()}
    return value


def shown(cell: dict) -> object:
    """A cell as the grid shows it: its value, a rich cell's type, or why it has none."""
    if cell["state"] != "known":
        return {"state": cell["state"], "why": cell.get("error")}
    if cell.get("cell_type") and cell["value"] is None:
        return {"cell_type": cell["cell_type"]}
    return simplify(cell["value"])


def run_workflow(browser: Browser, project: str, name: str) -> dict:
    """Workflow *name*, opened and run: each step's status and table."""
    saved = browser.get(f"/api/projects/{project}/pipelines/{name}")
    dropped = ("created_at", "updated_at", "meta", "groups")
    doc = {k: v for k, v in saved.items() if k not in dropped and v is not None}
    doc["steps"] = [{"step_id": s["step_id"], "label": s["label"], "formula": s["formula"]}
                    for s in saved["steps"]]
    return run_document(browser, name, doc)


def run_document(browser: Browser, name: str, doc: dict) -> dict:
    """Workflow *doc*, as the browser holds it, opened and run: each step's status and table."""
    key = f"check-{name}"
    opened = browser.post("/api/workflow/open", {"workflow_key": key, "workflow": doc})
    if opened.get("engine") != "2.0":
        raise RuntimeError(f"{name} didn't open in core 2.0")
    if opened.get("refused"):
        raise RuntimeError(f"{name}: refused when opened: {opened['refused']}")
    for step in doc["steps"]:
        browser.post("/api/run", {"workflow_key": key, "step_id": step["step_id"],
                                  "operation_id": "", "config": {}}, refusals=True)
    result = {}
    for label, state in browser.get("/api/workflow", workflow_key=key)["steps"].items():
        view = browser.get("/api/view", workflow_key=key, step=label, offset=0, limit=10_000)
        columns = [c["name"] for c in view["columns"]]
        rows: dict = {}
        for cell in view["cells"]:
            rows.setdefault(cell["row_id"], {})[cell["column_id"]] = shown(cell)
        result[label] = {"status": state["status"], "why": state.get("why"),
                         "problems": state.get("problems") or [], "columns": columns,
                         "rows": [[rows[r].get(c) for c in columns] for r in sorted(rows)]}
    return result


def workflows(name: str) -> list[str]:
    """The workflows saved in use case *name*."""
    ending = ".simple-steps-workflow"
    return sorted(p.name.removesuffix(ending) for p in (ROOT / name / "workflows").glob(f"*{ending}"))


@contextmanager
def serving(app_file: Path):
    """A server of its own for the app in *app_file*, stopped at the end: its Browser."""
    port = free_port()
    with tempfile.TemporaryFile("w+") as log:
        server = subprocess.Popen(serve_command(app_file, port), cwd=ROOT,
                                  stdout=log, stderr=subprocess.STDOUT)
        try:
            browser = Browser(f"http://127.0.0.1:{port}")
            deadline = time.monotonic() + 60
            while True:
                try:
                    browser.get("/api/projects")
                    break
                except (urllib.error.URLError, ConnectionError):
                    if server.poll() is not None or time.monotonic() > deadline:
                        log.seek(0)
                        raise RuntimeError(f"the server didn't start:\n{log.read()[-3000:]}") from None
                    time.sleep(0.1)
            yield browser
        finally:
            server.terminate()
            try:
                server.wait(10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


def project_of(browser: Browser, workflow: str) -> str:
    """The project the app lists *workflow* in."""
    project = next((p["id"] for p in browser.get("/api/projects") if workflow in p["pipelines"]), None)
    if project is None:
        raise RuntimeError(f"the app doesn't list {workflow}")
    return project


def run_on_server(name: str, workflow: str) -> dict:
    """Workflow *workflow* of use case *name*, on a server of its own."""
    with serving(ROOT / name / "app.py") as browser:
        return run_workflow(browser, project_of(browser, workflow), workflow)


def differences(got: dict, expected: dict) -> list[str]:
    """What differs, one line each."""
    out = []
    for workflow in sorted(set(got) | set(expected)):
        if workflow not in got or workflow not in expected:
            out.append(f"{workflow}: {'not expected' if workflow in got else 'missing'}")
            continue
        steps, wanted = got[workflow], expected[workflow]
        if list(steps) != list(wanted):
            out.append(f"{workflow}: steps are {list(steps)}, expected {list(wanted)}")
        for step in steps:
            if step not in wanted:
                continue
            for part in ("status", "why", "problems", "columns"):
                if steps[step][part] != wanted[step][part]:
                    out.append(f"{workflow}.{step}: {part} is {steps[step][part]!r}, "
                               f"expected {wanted[step][part]!r}")
            a, b = steps[step]["rows"], wanted[step]["rows"]
            if len(a) != len(b):
                out.append(f"{workflow}.{step}: {len(a)} rows, expected {len(b)}")
            elif a != b:
                i = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
                out.append(f"{workflow}.{step}: row {i} is {a[i]!r}, expected {b[i]!r}")
    return out


def show(found: dict) -> None:
    for workflow, steps in found.items():
        for label, step in steps.items():
            print(f"\n  {workflow}.{label}: {step['status']}, {len(step['rows'])} rows"
                  + (f" ({step['why']})" if step["why"] else ""))
            for problem in step["problems"]:
                print(f"    ! {problem}")
            print(f"    {step['columns']}")
            for row in step["rows"][:6]:
                print(f"    {str(row)[:200]}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("names", nargs="*", help="use cases to check (default: all)")
    parser.add_argument("--record", action="store_true", help="write the results to expected.json")
    parser.add_argument("--show", action="store_true", help="print each step's table")
    args = parser.parse_args()
    names = args.names or use_cases()
    unknown = sorted(set(names) - set(use_cases()))
    if unknown:
        parser.error(f"no use case called {', '.join(unknown)}; there are: {', '.join(use_cases())}")

    took: dict[tuple[str, str], float] = {}

    def attempt(job: tuple[str, str]):
        start = time.monotonic()
        try:
            return run_on_server(*job)
        except Exception as exc:                      # reported below, against its use case
            return exc
        finally:
            took[job] = time.monotonic() - start

    jobs = [(name, workflow) for name in names for workflow in workflows(name)]
    with ThreadPoolExecutor(AT_ONCE) as pool:
        results = dict(zip(jobs, pool.map(attempt, jobs)))

    failed = 0
    for name in names:
        found = {w: results[name, w] for n, w in jobs if n == name}
        broken = {w: r for w, r in found.items() if isinstance(r, Exception)}
        if broken:
            failed += 1
            for workflow, exc in broken.items():
                print(f"FAIL {name}: {workflow}: {exc}")
            continue
        if args.show:
            show(found)
        path = ROOT / name / "expected.json"
        count = f"{len(found)} workflows, {sum(map(len, found.values()))} steps, slowest {max(took[j] for j in jobs if j[0] == name):.0f}s"
        # through JSON, so both sides hold the same kinds of value
        found = json.loads(json.dumps(found))
        misses = goals.misses(name, found)
        if args.record and misses:
            failed += 1
            print(f"MISS {name}: not recorded, it isn't what goal.py says")
            for line in misses[:10]:
                print(f"       {line}")
            continue
        if args.record:
            path.write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n")
            print(f"rec  {name}: {count}")
            continue
        expected = json.loads(path.read_text()) if path.exists() else {}
        differs = [f"not the goal: {line}" for line in misses] + differences(found, expected)
        failed += bool(differs)
        print(f"{'DIFF' if differs else 'ok  '} {name}: {count}")
        for line in differs[:10]:
            print(f"       {line}")
    print(f"\n{len(names) - failed}/{len(names)} use cases "
          + ("recorded" if args.record else "give what's expected"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
