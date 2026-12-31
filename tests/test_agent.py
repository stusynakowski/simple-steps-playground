"""The agent's builder (simple-steps-agent) with core as its checker and a scripted model.

The app's copilot is not covered: it still works on core 1.x, so it can't use these tools."""

import pytest

import core_examples as examples
from core_examples.mistakes import cases, corrected
from simple_steps_core.engine import Kernel

agent = pytest.importorskip("simple_steps_agent")


def build(kernel, answers: dict[str, list[str]], retries: int = 2):
    """The steps named in *answers* built in *kernel*, the model giving those
    answers in turn. The built steps, and the prompts it was sent."""
    prompts = []

    def ask(messages):
        prompts.append(messages[-1]["content"])
        step = next(n for n in answers if f"Step: {n}:" in prompts[-1])
        return answers[step].pop(0)

    def check(spec, formula, built):
        kernel.workflow[spec.name] = formula.removeprefix("=")
        status = kernel.workflow[spec.name].status
        return " ".join(p.message for p in status.problems) or "refused" if status == "invalid" else None

    built = agent.build_steps([agent.StepSpec(n, "as planned") for n in answers], ask=ask, check=check,
                              tools=lambda spec: "", earlier=lambda spec, done: "", syntax="", retries=retries)
    return built, prompts


@pytest.mark.parametrize("name", examples.names())
def test_a_workflow_built_from_a_model_s_answers_gives_what_core_gives(name):
    """Each formula, wrapped as a model writes it, reaches core meaning the same."""
    example, saved = examples.get(name), examples.saved(name)
    want = {n: s for n, s in example.expected.items() if s["status"] != "invalid"}
    kernel = examples.from_saved({**saved, "steps": []}, example.tools, example.types,
                                 example.loaded() if example.loaded else None)
    answers = {s["name"]: [f"Here is the formula:\n```python\n={s['expression']}\n```"]
               for s in saved["steps"] if s["name"] in want}
    built, _ = build(kernel, answers)
    assert [(b.name, b.problem) for b in built] == [(n, None) for n in want]
    kernel.workflow.run()
    got = {n: examples.observe(kernel.workflow, n) for n in want}
    skipped = [f"{n}: missing" for n in example.expected if n not in want]
    assert examples.compare(name, got) == skipped


#: core raises on one (known_issues.py) and runs the other, as test_core.py says
NOT_REFUSED = {"setting_is_a_step", "nullable_column"}


@pytest.mark.parametrize("case", [c for c in cases.CASES if c.kind == "refused" and c.id not in NOT_REFUSED],
                         ids=lambda c: c.id)
def test_a_refused_formula_goes_back_with_core_s_reason(case):
    kernel = Kernel(tools=list(corrected.TOOLS))
    for step, text in cases.SOURCES + cases.CORRECTED_SETUP:
        kernel.workflow[step] = text
    kernel.workflow.run()                       # as in the app: core then knows each step's columns
    built, prompts = build(kernel, {case.id: [f"={case.bad}", f"={case.fixed}"]})
    assert [(b.name, b.problem, b.attempts) for b in built] == [(case.id, None, 2)]
    kernel.workflow["again"] = case.bad
    said = kernel.workflow["again"].status.problems[0].message
    assert said.split(" (")[0] in prompts[1]    # what follows may list the steps there are
