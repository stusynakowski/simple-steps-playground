"""The app: the copied examples through a running server, over the routes the screen uses.

Core's own results are checked in test_core.py. If that passes, a failure here is the app's."""

import pytest

import check
import core_examples as examples
from core_examples.mistakes import cases


def as_core_says(steps: dict) -> dict:
    """What check.py reads back, in the terms core's results are recorded in:
    the grid gets a picture's or chart's type, not its content."""
    def cell(value):
        rich = isinstance(value, dict) and set(value) == {"cell_type"}
        return {examples.WITHHELD: value["cell_type"]} if rich else value
    return {name: {**s, "rows": [[cell(v) for v in row] for row in s["rows"]]} for name, s in steps.items()}


def test_the_app_lists_every_workflow(app):
    listed = {w for project in app.get("/api/projects") for w in project["pipelines"]}
    assert listed >= set(examples.names())


@pytest.mark.parametrize("name", examples.names())
def test_a_workflow_gives_what_core_gives(app, name):
    got = check.run_workflow(app, check.project_of(app, name), name)
    assert examples.compare(name, as_core_says(got)) == []


def test_each_mistake_is_kept_and_says_why(app):
    """A step written wrong doesn't stop the others: it keeps its place, and says what's wrong."""
    mistakes = [c for c in cases.CASES if c.id != "setting_is_a_step"]     # below
    steps = [*cases.SOURCES, *((c.id, c.bad) for c in mistakes)]
    got = check.run_document(app, "mistakes", {
        "id": "mistakes", "name": "mistakes", "format_version": 2, "core": "2.0",
        "steps": [{"step_id": n, "label": n, "formula": text} for n, text in steps]})
    kinds = {"refused": "invalid", "fails": "failed"}
    want = {n: "completed" for n, _ in cases.SOURCES} | {c.id: kinds[c.kind] for c in mistakes}
    want["nullable_column"] = "failed"          # as in test_core.py
    assert {n: s["status"] for n, s in got.items()} == want
    assert [c.id for c in mistakes if not (got[c.id]["why"] or got[c.id]["problems"])] == []


@pytest.mark.xfail(strict=True, reason="the step disappears when the workflow opens: see known_issues.py")
def test_a_setting_given_a_step_is_kept_too(app):
    bad = next(c for c in cases.CASES if c.id == "setting_is_a_step")
    got = app.post("/api/workflow/open", {"workflow_key": "check-setting", "workflow": {
        "id": "setting", "name": "setting", "format_version": 2, "core": "2.0",
        "steps": [{"step_id": n, "label": n, "formula": text} for n, text in [cases.SOURCES[0], (bad.id, bad.bad)]]}})
    assert bad.id in got["steps"]
