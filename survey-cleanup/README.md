# Survey cleanup

Makes sense of survey answers people typed by hand, such as "4 out of 5" and "forty".

```bash
simple-steps run survey-cleanup/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `clean-ages` | reads ages, leaving a gap where there isn't one | `mod.distinct`, `mod.try_except()`, with and without a default |
| `tools-used` | counts each choice in answers such as "Excel; Python" | `mod.expand()`: one row becomes several |
| `ratings` | averages three questions | `unpivot`: columns become rows |

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `clean-ages`, hover over the failed cells of `strict` to see why each age couldn't be read.
- In `with_age`, change `default=None` to `default=0`. Which age group do those people land in now?
- In `ratings`, sort `per_question` to put the lowest score first.
