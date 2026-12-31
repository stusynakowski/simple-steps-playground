"""Serves core's examples in one app: ``simple-steps run core_examples/serve.py``."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import core_examples  # noqa: E402
from SIMPLE_STEPS import App  # noqa: E402

EXAMPLES = [core_examples.get(name) for name in core_examples.names()]


def each(items) -> list:
    """The items once each: examples share tools."""
    return list({id(item): item for item in items}.values())


app = App(
    tools=each(t for e in EXAMPLES for t in e.tools),
    resources=each(t for e in EXAMPLES for t in e.types),
    loaded={name: r for e in EXAMPLES if e.loaded for name, r in e.loaded().items()},
    workspace=str(HERE),
    title="Core's examples",
)

if __name__ == "__main__":
    app.serve()
