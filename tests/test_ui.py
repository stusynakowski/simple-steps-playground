"""The screen: core's examples opened, run and read in a real browser (the installed Chrome).

If test_app.py passes, a failure here is the frontend's. What a chart or picture
shows is not checked."""

import pytest

import core_examples as examples

sync_api = pytest.importorskip("playwright.sync_api")

#: milliseconds: a step can take seconds to run when the machine is busy
WAIT = 60_000
#: how a step's column is marked after a run, by the status core gives it
MARKED = {"completed": "run-ran", "failed": "run-partial", "invalid": "run-failed"}


@pytest.fixture(scope="module")
def chrome():
    with sync_api.sync_playwright() as play:
        try:
            browser = play.chromium.launch(channel="chrome")
        except sync_api.Error as exc:
            pytest.skip(f"Chrome didn't start: {str(exc).splitlines()[0]}")
        yield browser
        browser.close()


@pytest.fixture
def page(chrome, app):
    page = chrome.new_page(viewport={"width": 1500, "height": 900})
    page.set_default_timeout(20_000)
    broken = []
    page.on("pageerror", lambda error: broken.append(str(error)))
    page.goto(app.base)
    yield page
    page.close()
    assert broken == []                 # nothing the page's own code raised


def column(page, step: str):
    return page.get_by_test_id(f"operation-column-{step}")


def run(page, name: str) -> None:
    """Workflow *name* opened from the explorer and run; each step ends marked as core says."""
    page.get_by_text("workflows", exact=True).first.click()
    page.get_by_text(f"{name}.simple-steps-workflow").click()
    page.get_by_role("button", name="Run Workflow").click()
    for step, want in examples.get(name).expected.items():
        sync_api.expect(column(page, step)).to_contain_class(MARKED[want["status"]], timeout=WAIT)


def test_a_workflow_runs_and_shows_core_s_values(page):
    run(page, "table-filter-chart")
    for step in ("readings", "big"):
        if step != "readings":          # the first step is open already
            column(page, step).locator(".op-header").click()
        want = [str(v) for row in examples.get("table-filter-chart").expected[step]["rows"] for v in row]
        sync_api.expect(column(page, step).get_by_role("gridcell")).to_have_text(want, timeout=WAIT)


def test_a_failed_and_a_refused_step_are_marked(page):
    run(page, "run-feedback")
