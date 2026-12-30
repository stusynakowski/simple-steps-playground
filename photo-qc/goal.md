# Goal: photo quality check

**Which photos can we use, and can the badly lit ones be saved?**

From the six photos in `data/photos`. The same steps in plain Python are in [goal.py](goal.py).

- **Brightness** is the mean grey level, 0 to 255. Grey is 0.299 × red + 0.587 × green + 0.114 × blue.
- **Sharpness** is the variance of 4 × each grey pixel minus its four neighbours. Blur lowers it.

## `inspect`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `files` | `data/photos` | list the photos, by name | 6 |
| `photos` | `files` | add each `photo` | 6 |
| `with_brightness` | `photos` | add `brightness` | 6 |
| `measured` | `with_brightness` | add `sharpness` | 6 |
| `judged` | `measured` | add `verdict`: too dark below 60, too bright above 225, blurry if sharpness is below 60, else ok | 6 |
| `usable` | `judged` | keep photos that are ok | 3 |
| `per_verdict` | `judged` | count photos for each verdict | 4 |
| `histograms` | `photos` | add a chart of each photo's grey levels | 6 |

`judged` should be:

<!-- sheet inspect.judged -->
| file | photo | brightness | sharpness | verdict |
|---|---|---|---|---|
| beach.png | (picture) | 172.9 | 915.1 | ok |
| desert.png | (picture) | 166.5 | 826.9 | ok |
| hills_night.png | (picture) | 20.8 | 20.8 | too dark |
| meadow.png | (picture) | 155.0 | 797.7 | ok |
| meadow_blurry.png | (picture) | 155.0 | 0.6 | blurry |
| snow_overexposed.png | (picture) | 252.3 | 709.8 | too bright |
<!-- end -->

## `fix-lighting`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `files` | `data/photos` | list the photos, by name | 6 |
| `photos` | `files` | add each `photo` | 6 |
| `evened` | `photos` | add `edited`: every pixel × (130 ÷ brightness), at most 255 | 6 |
| `compared` | `evened` | add `before_after`: the two side by side | 6 |
| `checked` | `evened` | measure the brightness of `edited` | 6 |
| `grey` | `evened` | `edited` in shades of grey | 6 |

`checked` should be close to 130:

<!-- sheet fix-lighting.checked -->
| new_brightness |
|---|
| 129.5 |
| 129.5 |
| 128.0 |
| 129.5 |
| 129.4 |
| 129.6 |
<!-- end -->
