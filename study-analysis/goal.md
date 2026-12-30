# Goal: study analysis

**Did the treatment help, and does it depend on age?**

From `data/patients.csv` (one row per patient: age and group) and `data/scores.csv` (one row per
patient measured, before and after). The two files don't match exactly: some patients are missing
from one of them, some never came back, and some are too young for the study. The same steps in
plain Python are in [goal.py](goal.py).

Both workflows start with the same six sheets.

## `compare-groups`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `patients` | `patients.csv` | load | 24 |
| `scores` | `scores.csv` | load | 24 |
| `adults` | `patients` | keep ages 18 and over | 22 |
| `measured` | `scores` | keep rows with an `after` score | 22 |
| `fused` | `adults`, `measured` | fuse on `patient`; keep only patients in both | 19 |
| `changes` | `fused` | add `change` = after − before, to 1 decimal | 19 |
| `per_group` | `changes` | for each group: how many patients, mean and standard deviation of `change` | 2 |
| `test` | `changes` | how much more the treatment group changed, and its p-value | 1 |
| `box_plot` | `changes` | box plot: group, change | 1 |

The standard deviation is the sample one (divided by n − 1). The p-value comes from an exact
two-sided permutation test: of all the ways to deal the 19 patients into groups of the same sizes,
the share that gives a difference at least as big. It needs no assumption about the shape of the data.

`changes` should start:

<!-- sheet compare-groups.changes -->
| patient | age | group | before | after | change |
|---|---|---|---|---|---|
| P01 | 48 | control | 69.9 | 69.4 | -0.5 |
| P02 | 69 | treatment | 55.0 | 63.1 | 8.1 |
| P04 | 50 | treatment | 54.7 | 61.0 | 6.3 |
| P05 | 26 | control | 58.9 | 63.8 | 4.9 |
| P07 | 48 | control | 57.3 | 57.6 | 0.3 |
| P08 | 30 | treatment | 53.9 | 61.7 | 7.8 |

*and 13 more rows*
<!-- end -->

`per_group` should be:

<!-- sheet compare-groups.per_group -->
| group | patients | mean | sd |
|---|---|---|---|
| control | 10 | 2.43 | 2.1 |
| treatment | 9 | 9.06 | 1.45 |
<!-- end -->

`test` should be:

<!-- sheet compare-groups.test -->
| difference | p_value |
|---|---|
| 6.63 | 1.1e-05 |
<!-- end -->

## `age-effect`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `patients` | `patients.csv` | load | 24 |
| `scores` | `scores.csv` | load | 24 |
| `adults` | `patients` | keep ages 18 and over | 22 |
| `measured` | `scores` | keep rows with an `after` score | 22 |
| `fused` | `adults`, `measured` | fuse on `patient`; keep only patients in both | 19 |
| `changes` | `fused` | add `change` = after − before, to 1 decimal | 19 |
| `fit` | `changes` | best straight line of `change` against `age`, and their correlation | 1 |
| `scatter` | `changes` | scatter plot: age, change, coloured by group | 1 |

`fit` should be:

<!-- sheet age-effect.fit -->
| slope | intercept | correlation |
|---|---|---|
| -0.06 | 8.12 | -0.228 |
<!-- end -->

The link with age is weak here. Both groups are in one line, so the big gap between them hides most
of it: the plot shows this better than the number does.
