# Goal: sensor watch

**Which readings are odd, and where is the temperature heading?**

From `data/readings.csv`: one row per sensor every two hours, with a few gaps. The same steps in
plain Python are in [goal.py](goal.py).

## `find-spikes`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `readings` | `readings.csv` | load | 36 |
| `filled` | `readings` | fill each gap with the same sensor's last reading | 36 |
| `usual` | `filled` | on every row, its sensor's median temperature | 36 |
| `with_usual` | `filled`, `usual` | put side by side | 36 |
| `with_offset` | `with_usual` | add `offset` = temperature − usual | 36 |
| `spikes` | `with_offset` | keep rows more than 5 degrees from usual, above or below | 2 |
| `chart` | `filled` | line chart: time, temperature, a line per sensor | 1 |

`spikes` should be:

<!-- sheet find-spikes.spikes -->
| time | sensor | temperature | usual | offset |
|---|---|---|---|---|
| 2026-05-04 08:00 | cold store | 15.0 | 3.9 | 11.1 |
| 2026-05-04 14:00 | greenhouse | 35.0 | 23.9 | 11.1 |
<!-- end -->

## `trends`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `readings` | `readings.csv` | load | 36 |
| `filled` | `readings` | fill each gap with the same sensor's last reading | 36 |
| `smooth` | `filled` | mean of this and the sensor's 2 readings before it (fewer at the start) | 36 |
| `with_smooth` | `filled`, `smooth` | put side by side | 36 |
| `smooth_chart` | `with_smooth` | line chart: time, smooth, a line per sensor | 1 |
| `record_high` | `filled` | the sensor's highest reading so far | 36 |
| `with_record` | `filled`, `record_high` | put side by side | 36 |
| `side_by_side` | `filled` | one row per time, one column per sensor | 12 |

`side_by_side` should start:

<!-- sheet trends.side_by_side -->
| time | cold store | greenhouse | office |
|---|---|---|---|
| 2026-05-04 00:00 | 1.8 | 22.2 | 18.8 |
| 2026-05-04 02:00 | 2.2 | 22.2 | 19.4 |
| 2026-05-04 04:00 | 2.9 | 22.2 | 19.7 |
| 2026-05-04 06:00 | 3.8 | 23.9 | 21.2 |
| 2026-05-04 08:00 | 15.0 | 25.1 | 21.8 |
| 2026-05-04 10:00 | 5.8 | 25.7 | 22.6 |

*and 6 more rows*
<!-- end -->
