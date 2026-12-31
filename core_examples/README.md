# Core's examples

The example workflows from [simple-steps-core](https://github.com/stusynakowski/simple-steps-core),
copied so tests can check any version of Simple Steps against results that don't move with it.

- **20 examples**: a workflow, its tools, and what every step should give.
- **8 scenarios**: a workflow changed over time (data grows, a cell is typed, a step is renamed),
  and what each step gives after each change.
- **16 mistakes** (`mistakes/cases.py`): a formula written wrong, what should happen, and its fix.

To see the 20 in the app, open the `workflows` folder after:

```bash
simple-steps run core_examples/serve.py
```

## Use them in a test

```python
import core_examples as examples

examples.names()                        # ('table-tools', 'all-orchestrations', ...)
examples.check("table-tools")           # run in core: [] when every step is right
examples.saved("table-tools")           # the workflow as a file holds it
examples.compare("table-tools", got)    # results from anywhere else: what differs
examples.play("the-data-grows")         # a scenario, stage by stage
```

## Refresh the copy

```bash
python copy_core_examples.py            # what differs from the installed core's examples
python copy_core_examples.py --write    # copy again, then review: git diff core_examples
```

The Python files are core's, apart from their imports. Change them in core, not here. `COPIED_FROM`
says which version they came from. `serve.py` and this file belong to the playground.
