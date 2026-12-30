# Forecast tuning

Tries twelve settings for a forecast of website visits, and uses the best one.

```bash
simple-steps run forecast-tuning/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `pick-settings` | scores every pair of settings, ranks them, and forecasts next month with the winner | `mod.sweep(…)`, a heatmap, a whole column given to a tool with `.tolist()`, `mod.fold(…)` |

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `tried`, add `0.25` and `0.75` to `trend=[…]`. Does the best setting change?
- In `best`, change `stop=1` to `stop=3` to compare three forecasts.
- Change a number in `visits.csv`, and refresh the `visits` step.
