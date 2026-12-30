# Goal: flaky services

**What should be left when some calls fail, and what can be saved?**

From `data/customers.csv`: one row per customer. One postcode, 2000, belongs to no city. The same
steps in plain Python are in [goal.py](goal.py). ✗ is a cell without a value: its call failed, or
was never made because something before it failed.

## `recover`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `customers` | `customers.csv` | load | 8 |
| `fails` | `customers` | look up each postcode's city; the bad one fails, the others don't | 8 |
| `blocked` | `customers`, `fails` | write "name, city"; the row without a city can't be written | 8 |
| `noted` | `customers` | look up again, noting the failure without failing the step | 8 |
| `with_city` | `customers` | add `city`, with "unknown" for a failure | 8 |
| `labels` | `with_city` | write "name, city": now every row works | 8 |
| `retried` | `customers` | ask a service that fails every other time, twice if needed: all succeed | 8 |
| `gives_up` | `customers` | look up, and stop at the first failure: the rows after it aren't tried | 8 |

`blocked` should start:

<!-- sheet recover.blocked -->
| blocked |
|---|
| Ana, Lisbon |
| Ben, Porto |
| ✗ |
| Dev, Faro |
| Eva, Porto |
| Finn, Lisbon |

*and 2 more rows*
<!-- end -->

`labels` should start:

<!-- sheet recover.labels -->
| labels |
|---|
| Ana, Lisbon |
| Ben, Porto |
| Chloe, unknown |
| Dev, Faro |
| Eva, Porto |
| Finn, Lisbon |

*and 2 more rows*
<!-- end -->

## `slow-lane`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `customers` | `customers.csv` | load | 8 |
| `greetings` | `customers` | "Hello" and the name, a third of a second each | 8 |

## `fix-me`

This workflow is saved with one mistake in every step after the first. The goal is what each step
gives once it is repaired, so `check.py` doesn't compare it.

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `customers` | `customers.csv` | load | 8 |
| `typo_in_tool` | `customers` | greet each customer | 8 |
| `typo_in_step` | `customers` | greet each customer | 8 |
| `missing_column` | `customers` | keep only the `name` column | 8 |
| `nothing_to_give` | `customers` | write "name, city" for each customer, with the city Lisbon | 8 |
| `no_retries_given` | `customers` | look up each city, trying twice; the bad postcode still fails | 8 |
