# Goal: bike rides

**Do people ride more when it is warm, and on which days?**

From `data/rides_2025.csv` and `data/rides_2026.csv` (one row per day) and `data/weather.csv` (one
row per day, both years). The same steps in plain Python are in [goal.py](goal.py).

## `weather-effect`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `rides_2025` | `rides_2025.csv` | load | 14 |
| `rides_2026` | `rides_2026.csv` | load | 14 |
| `weather` | `weather.csv` | load | 28 |
| `rides` | `rides_2025`, `rides_2026` | put one under the other | 28 |
| `fused` | `rides`, `weather` | fuse on `date` | 28 |
| `dry_days` | `fused` | keep days with 1 mm of rain or less | 16 |
| `fit` | `dry_days` | best straight line of `rides` against `temperature`, and R² | 1 |
| `scatter` | `dry_days` | scatter plot: temperature, rides | 1 |

`fit` should be:

<!-- sheet weather-effect.fit -->
| slope | intercept | r_squared |
|---|---|---|
| 11.42 | 200.4 | 0.659 |
<!-- end -->

The slope is the extra rides for each degree. R² is the share of the ups and downs in rides that
temperature accounts for.

## `weekends`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `rides_2025` | `rides_2025.csv` | load | 14 |
| `rides_2026` | `rides_2026.csv` | load | 14 |
| `rides` | `rides_2025`, `rides_2026` | put one under the other | 28 |
| `with_day_type` | `rides` | add `day_type`: "weekend" for Saturday and Sunday, else "weekday" | 28 |
| `per_day_type` | `with_day_type` | for each day type: how many days, mean, lowest and highest `rides` | 2 |
| `chart` | `per_day_type` | bar chart: day type, mean | 1 |
| `busiest` | `with_day_type` | sort by rides, most first | 28 |
| `top_five` | `busiest` | keep the first 5 rows | 5 |

`per_day_type` should be:

<!-- sheet weekends.per_day_type -->
| day_type | days | mean | lowest | highest |
|---|---|---|---|---|
| weekend | 8 | 401.0 | 193 | 483 |
| weekday | 20 | 329.2 | 145 | 514 |
<!-- end -->

`top_five` should be:

<!-- sheet weekends.top_five -->
| date | rides | day_type |
|---|---|---|
| 2026-05-06 | 514 | weekday |
| 2025-05-17 | 483 | weekend |
| 2026-05-16 | 477 | weekend |
| 2025-05-07 | 474 | weekday |
| 2025-05-11 | 472 | weekend |
<!-- end -->
