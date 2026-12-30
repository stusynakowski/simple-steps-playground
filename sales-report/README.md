# Sales report

Turns a café chain's orders into monthly revenue and a ranking of products.

```bash
simple-steps run sales-report/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `monthly-revenue` | adds a price to each order, then totals revenue by month and by region | loading files, `join`, `mod.assign()`, `mod.collapse(by=…)`, a chart |
| `top-products` | ranks products by profit and lists the big orders | `mod.sort`, `mod.slice`, `mod.filter()` |

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `big_orders`, change `threshold=100` to `50`, and run it again. Only that step needs to run.
- In `by_region`, change `by="region"` to `by="city"`. `best_region` is now out of date: run it again.
- In `top_three`, keep five products instead of three.

The data is made up: 32 orders from January to April 2026.
