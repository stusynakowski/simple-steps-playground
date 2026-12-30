# Sensor watch

Finds odd temperature readings from three sensors, and smooths out the noise.

```bash
simple-steps run sensor-watch/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `find-spikes` | fills gaps, then finds readings far from each sensor's usual value | `fill`, `mod.transform(by=…)`, `mod.filter()`, a line chart |
| `trends` | a three-reading average, the record high so far, and one column per sensor | `mod.rolling(n=3)`, `mod.expanding()`, `pivot` |

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `spikes`, lower `limit=5` to `2`. How many normal readings are caught too?
- In `smooth`, change `n=3` to `n=6`, and run the chart again.
- Click a cell in `usual` to see that it was made from every reading of its sensor.

The data is made up: one day, a reading every two hours, with four gaps and two spikes.
