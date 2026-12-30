"""The goal of study-analysis in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words.
"""

from itertools import combinations
from pathlib import Path

import pandas as pd
import plotly.express as px

DATA = Path(__file__).parent / "data"


def fused_patients() -> dict:
    patients = pd.read_csv(DATA / "patients.csv")
    scores = pd.read_csv(DATA / "scores.csv")
    adults = patients[patients.age >= 18]
    measured = scores[scores.after.notna()]
    fused = adults.merge(measured, on="patient", how="inner", validate="one_to_one")
    changes = fused.assign(change=(fused.after - fused.before).round(1))
    return {"patients": patients, "scores": scores, "adults": adults, "measured": measured,
            "fused": fused, "changes": changes}


def compare_groups() -> dict:
    sheets = fused_patients()
    changes = sheets["changes"]
    per_group = changes.groupby("group", sort=False)["change"].agg(patients="count", mean="mean", sd="std")

    # every way of choosing which patients could have been the treated ones
    treated = changes.change[changes.group == "treatment"]
    values, size = list(changes.change), len(treated)
    total, others = sum(values), len(values) - size
    seen = treated.mean() - changes.change[changes.group == "control"].mean()
    ways = as_big = 0
    for chosen in combinations(values, size):
        ways += 1
        part = sum(chosen)
        as_big += abs(part / size - (total - part) / others) >= abs(seen) - 1e-9
    return {
        **sheets,
        "per_group": per_group.round(2).reset_index(),
        "test": pd.DataFrame({"difference": [round(seen, 2)], "p_value": [round(as_big / ways, 6)]}),
        "box_plot": px.box(changes, x="group", y="change", points="all"),
    }


def age_effect() -> dict:
    sheets = fused_patients()
    changes = sheets["changes"]
    x, y = changes.age, changes.change
    slope = x.cov(y) / x.var()
    fit = pd.DataFrame({"slope": [round(slope, 3)], "intercept": [round(y.mean() - slope * x.mean(), 2)],
                        "correlation": [round(x.corr(y), 3)]})
    return {**sheets, "fit": fit, "scatter": px.scatter(changes, x="age", y="change", color="group")}


GOALS = {"compare-groups": compare_groups, "age-effect": age_effect}
