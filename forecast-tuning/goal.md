# Goal: forecast tuning

**Which settings forecast next month's visits best, and what do they say?**

From `data/visits.csv`: one row per month, for three years. The same steps in plain Python are in
[goal.py](goal.py).

The forecast looks at the last `window` months. It takes their mean, and adds `trend` × their
average monthly step × (`window` + 1) ÷ 2, which carries the mean forward to next month.

## `pick-settings`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `visits` | `visits.csv` | load | 36 |
| `tried` | `visits` | for each window (2, 3, 6, 12) and trend (0, 0.5, 1): the mean miss over the last 12 months | 12 |
| `ranked` | `tried` | sort by error, smallest first | 12 |
| `best` | `ranked` | keep the first row | 1 |
| `map_of_errors` | `tried` | heatmap: window, trend, coloured by error | 1 |
| `forecast` | `best`, `visits` | add `next_month`, forecast with the best settings | 1 |
| `all_time` | `visits` | total visits | 1 |

Each of the 12 months is forecast from only the months before it.

`ranked` should start:

<!-- sheet pick-settings.ranked -->
| window | trend | error |
|---|---|---|
| 2 | 1.0 | 58.8 |
| 2 | 0.5 | 60.9 |
| 3 | 1.0 | 76.6 |
| 3 | 0.5 | 78.5 |
| 2 | 0.0 | 102.4 |
| 6 | 0.5 | 122.7 |

*and 6 more rows*
<!-- end -->

`forecast` should be:

<!-- sheet pick-settings.forecast -->
| window | trend | error | next_month |
|---|---|---|---|
| 2 | 1.0 | 58.8 | 2069.0 |
<!-- end -->
