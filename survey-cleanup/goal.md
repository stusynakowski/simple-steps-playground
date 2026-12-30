# Goal: survey cleanup

**What did people really answer, once their typing is tidied up?**

From `data/responses.csv`: one row per response, typed by hand. One person answered twice. The same
steps in plain Python are in [goal.py](goal.py).

## `clean-ages`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `responses` | `responses.csv` | load | 10 |
| `unique` | `responses` | keep each respondent's first response | 9 |
| `strict` | `unique` | the first whole number in `age`; fail if there is none, or it isn't between 1 and 119 | 9 |
| `with_age` | `unique` | add the same as `age_years`, with a gap instead of a failure | 9 |
| `grouped` | `with_age` | add `group`: "under 35", "35 and over", or "unknown" for a gap | 9 |
| `per_group` | `grouped` | count people in each group | 3 |

`strict` should start (✗ is a failed cell):

<!-- sheet clean-ages.strict -->
| age_years |
|---|
| 34 |
| 41 |
| ✗ |
| ✗ |
| 29 |
| 52 |

*and 3 more rows*
<!-- end -->

`per_group` should be:

<!-- sheet clean-ages.per_group -->
| group | per_group |
|---|---|
| under 35 | 3 |
| 35 and over | 3 |
| unknown | 3 |
<!-- end -->

## `tools-used`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `responses` | `responses.csv` | load | 10 |
| `unique` | `responses` | keep each respondent's first response | 9 |
| `one_per_row` | `unique` | split `tools_used` at each ";", in small letters: a row per choice | 15 |
| `answered` | `one_per_row` | drop the row of someone who chose nothing | 14 |
| `popular` | `answered` | count people for each choice | 6 |
| `ranked` | `popular` | sort by people, most first | 6 |
| `chart` | `ranked` | bar chart: choice, people | 1 |

`ranked` should be:

<!-- sheet tools-used.ranked -->
| choice | people |
|---|---|
| excel | 5 |
| python | 3 |
| r | 2 |
| sql | 2 |
| tableau | 1 |
| power bi | 1 |
<!-- end -->

## `ratings`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `responses` | `responses.csv` | load | 10 |
| `unique` | `responses` | keep each respondent's first response | 9 |
| `long` | `unique` | turn the columns `ease`, `speed` and `support` into rows | 27 |
| `scored` | `long` | add `rating`, 1 to 5: poor = 1, ok = 3, good = 4, great = 5, else the first digit | 27 |
| `per_question` | `scored` | mean `rating` for each question | 3 |
| `chart` | `per_question` | bar chart: question, average | 1 |

`per_question` should be:

<!-- sheet ratings.per_question -->
| question | average |
|---|---|
| ease | 3.67 |
| speed | 3.44 |
| support | 3.44 |
<!-- end -->
