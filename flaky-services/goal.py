"""The goal of flaky-services in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words. A cell that should fail,
or be left out because an earlier one failed, holds the exception.
"""

from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"
#: a postcode's first digit → its city; 2000 belongs to no city
CITIES = {1: "Lisbon", 3: "Coimbra", 4: "Porto", 8: "Faro", 9: "Funchal"}

#: saved broken on purpose: the goal is what they give once repaired
TO_REPAIR = {"fix-me"}


def customers() -> pd.DataFrame:
    return pd.read_csv(DATA / "customers.csv")


def cities(table: pd.DataFrame) -> list:
    return [CITIES.get(p // 1000) or ValueError(f"no city has postcode {p}") for p in table.postcode]


def recover() -> dict:
    table = customers()
    found = cities(table)
    or_unknown = ["unknown" if isinstance(c, Exception) else c for c in found]
    first_failure = next(i for i, c in enumerate(found) if isinstance(c, Exception))
    return {
        "customers": table,
        "fails": pd.DataFrame({"city": found}),
        "blocked": pd.DataFrame({"blocked": [c if isinstance(c, Exception) else f"{n}, {c}"
                                             for n, c in zip(table.name, found)]}),
        "noted": pd.DataFrame({"city": found}),
        "with_city": table.assign(city=or_unknown),
        "labels": pd.DataFrame({"labels": table.name + ", " + pd.Series(or_unknown)}),
        "retried": pd.DataFrame({"score": 500 + 37 * table.customer_id.str[1:].astype(int)}),
        "gives_up": pd.DataFrame({"city": [c if i <= first_failure else RuntimeError("not tried")
                                           for i, c in enumerate(found)]}),
    }


def slow_lane() -> dict:
    table = customers()
    return {"customers": table, "greetings": pd.DataFrame({"greeting": "Hello " + table.name})}


def fix_me() -> dict:
    table = customers()
    return {
        "customers": table,
        "typo_in_tool": pd.DataFrame({"typo_in_tool": "Hello " + table.name}),
        "typo_in_step": pd.DataFrame({"typo_in_step": "Hello " + table.name}),
        "missing_column": table[["name"]],
        "nothing_to_give": pd.DataFrame({"nothing_to_give": table.name + ", Lisbon"}),
        "no_retries_given": pd.DataFrame({"no_retries_given": cities(table)}),
    }


GOALS = {"recover": recover, "slow-lane": slow_lane, "fix-me": fix_me}
