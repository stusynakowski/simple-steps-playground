# Study analysis

Compares two groups of patients before and after a treatment, with statistics and plots.

```bash
simple-steps run study-analysis/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `compare-groups` | filters and fuses two tables, then compares the groups | `mod.filter()`, `join`, statistics per group, a box plot |
| `age-effect` | asks whether the change depends on age | a line fit, a scatter plot |

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `adults`, change `youngest=18` to `youngest=40`. Does the difference in `test` hold?
- In `fused`, change `how="inner"` to `how="left"`: patients without a score now stay, with gaps.
- In `box_plot`, change `y="change"` to `y="after"`.

The patients are made up.
