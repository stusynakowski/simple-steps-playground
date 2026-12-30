# Bike rides

Fuses two years of bike rides with the weather, and asks what makes people ride.

```bash
simple-steps run bike-rides/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `weather-effect` | stacks two files, fuses the weather, fits a line through the dry days | `stack`, `join`, `mod.filter()`, a scatter plot |
| `weekends` | compares weekdays with weekends, and finds the busiest days | statistics per group, `mod.sort`, `mod.slice` |

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `dry_days`, change `most=1` to `most=100` to keep the rainy days. What happens to `r_squared`?
- In `top_five`, keep ten days instead.

The data is made up: two weeks in May, in 2025 and 2026.
