"""Core alone: the copied examples run in the installed simple-steps-core, no app.

A failure here is core's. If this passes and test_app.py fails, it's the app's."""

import pytest

import core_examples as examples
from core_examples.mistakes import cases, corrected
from simple_steps_core.engine import Kernel


def given(example) -> dict:
    return dict(tools=list(example.tools), resources=list(example.types),
                loaded=example.loaded() if example.loaded else None)


def results(kernel) -> dict:
    return {n: examples.observe(kernel.workflow, n) for n in kernel.workflow.steps}


@pytest.mark.parametrize("name", examples.names())
def test_an_example_gives_its_recorded_results(name):
    assert examples.check(name) == []


@pytest.mark.parametrize("name", examples.names())
def test_its_saved_text_gives_the_same_results(name):
    example = examples.get(name)
    kernel = examples.from_saved(examples.saved(name), example.tools, example.types,
                                 example.loaded() if example.loaded else None)
    kernel.workflow.run()
    assert examples.compare(name, results(kernel)) == []


@pytest.mark.parametrize("name", examples.names())
def test_saved_with_its_results_and_loaded_it_is_the_same(name, tmp_path):
    kernel = examples.open(name)
    kernel.workflow.run()
    lost = {kept["step"] for kept in kernel.save(tmp_path)}      # what core says it can't keep: a chart
    loaded = Kernel.load(tmp_path, **given(examples.get(name))).workflow
    assert {n for n in loaded.steps if loaded[n].status == "staged"} == lost
    loaded.run()
    assert examples.compare(name, {n: examples.observe(loaded, n) for n in loaded.steps}) == []


@pytest.mark.parametrize("name", examples.scenarios())
def test_a_workflow_changed_over_time_gives_its_recorded_stages(name):
    """After each change: what every step gives, and how many tool calls it took."""
    assert examples.compare_scenario(name, examples.play(name)) == []


def outcome(name: str, formula: str) -> tuple[str, str]:
    """What core does with *formula*, after the good steps it reads, and what it says."""
    kernel = Kernel(tools=list(corrected.TOOLS))
    workflow = kernel.workflow
    for step, text in cases.SOURCES + cases.CORRECTED_SETUP:
        workflow[step] = text
    workflow[name] = formula
    workflow[name].run()
    status = workflow[name].status
    said = " ".join([status.why or "", *(p.message for p in status.problems)]).strip()
    return {"invalid": "refused", "failed": "fails"}.get(str(status), str(status)), said


#: core's case says "refused"; core 2.0 runs it, and the row with the gap fails
RUNS_AND_FAILS = {"nullable_column"}


#: a TypeError, where every other mistake is a refused step that says why
RAISES = pytest.mark.xfail(strict=True, reason="core raises on mod.sort(by=wf[...]): see known_issues.py")


@pytest.mark.parametrize("case", [pytest.param(c, marks=RAISES if c.id == "setting_is_a_step" else (), id=c.id)
                                  for c in cases.CASES])
def test_a_mistake_goes_wrong_and_says_why(case):
    kind, said = outcome(case.id, case.bad)
    assert kind == ("fails" if case.id in RUNS_AND_FAILS else case.kind)
    assert said


@pytest.mark.parametrize("case", cases.CASES, ids=lambda c: c.id)
def test_its_fix_runs(case):
    assert outcome(case.id, case.fixed)[0] == "completed"
