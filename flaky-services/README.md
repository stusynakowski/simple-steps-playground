# Flaky services

Shows what happens when steps fail, run slowly or are written wrong.

```bash
simple-steps run flaky-services/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `recover` | handles failures in several ways, side by side | failed and blocked cells, `mod.try_except()`, `mod.retry(times=2)`, `mod.breaker(after=1)` |
| `slow-lane` | greets eight customers, slowly | progress while a step runs |
| `fix-me` | five steps that can't run, each with one mistake | how a step says what is wrong |

In `recover`, the steps `fails`, `blocked` and `gives_up` fail on purpose, and so does every step after
the first in `fix-me`. Nothing uses the network.

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `fix-me`, repair each step from what it tells you.
- In `slow-lane`, set `seconds=2`, run it, and try to edit another step meanwhile.
- In `recover`, add `mod.try_except(default="unknown")` to `fails`, and see `blocked` recover.
