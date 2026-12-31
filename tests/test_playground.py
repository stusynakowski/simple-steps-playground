"""The playground itself: its goals, and its copy of core's examples."""

import copy_core_examples
import pytest

import goals
from playground import use_cases


@pytest.mark.parametrize("name", use_cases())
def test_the_recorded_results_reach_the_goal(name):
    recorded = (goals.ROOT / name / "expected.json").read_text(encoding="utf-8")
    assert goals.misses(name, goals.json.loads(recorded)) == []


def test_the_workflow_files_are_what_the_copied_python_says():
    for name, content in copy_core_examples.workflows().items():
        assert (copy_core_examples.COPY / name).read_bytes() == content, name
