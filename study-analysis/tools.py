"""Tools for comparing two groups of patients, before and after a treatment."""

import math
from itertools import combinations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from SIMPLE_STEPS import simple_step_tool


@simple_step_tool(category="Study")
def is_adult(age: int, youngest: int = 18) -> bool:
    """Whether a patient is old enough for the study.

    Args:
        age: the patient's age.
        youngest: the youngest age that counts.
    """
    return age >= youngest


@simple_step_tool(category="Study")
def is_measured(after: float | None) -> bool:
    """Whether a patient came back to be measured again.

    Args:
        after: the score after the study, if there is one.
    """
    return not pd.isna(after)


@simple_step_tool(category="Study")
def change_in(before: float, after: float) -> float:
    """How much a score went up, or down if negative.

    Args:
        before: the score at the start.
        after: the score at the end.
    """
    return round(after - before, 1)


@simple_step_tool(category="Statistics")
def summary_of(values: list[float]) -> dict:
    """How many values there are, their mean and their standard deviation.

    Args:
        values: the numbers to describe.
    """
    x = np.asarray(values, dtype=float)
    return {"patients": len(x), "mean": round(float(x.mean()), 2), "sd": round(float(x.std(ddof=1)), 2)}


@simple_step_tool(category="Statistics")
def difference_test(values: list[float], groups: list[str], first: str, second: str) -> dict:
    """The difference between two groups' means, and how often chance alone gives one as big.

    An exact permutation test, two-sided: every way of dealing the values into two
    groups of the same sizes is tried. Meant for small groups, up to about 12 each.

    Args:
        values: every patient's value.
        groups: the group each value belongs to.
        first: the group whose mean is subtracted from.
        second: the group whose mean is subtracted.
    """
    a = [v for v, g in zip(values, groups) if g == first]
    b = [v for v, g in zip(values, groups) if g == second]
    pooled = np.array(a + b, dtype=float)
    if math.comb(len(pooled), len(a)) > 3_000_000:
        raise ValueError("too many patients for an exact test")
    picks = np.fromiter((i for c in combinations(range(len(pooled)), len(a)) for i in c), dtype=np.intp)
    sums = pooled[picks.reshape(-1, len(a))].sum(axis=1)
    differences = sums / len(a) - (pooled.sum() - sums) / len(b)
    seen = np.mean(a) - np.mean(b)
    return {"difference": round(float(seen), 2),
            "p_value": round(float(np.mean(np.abs(differences) >= abs(seen) - 1e-9)), 6)}


@simple_step_tool(category="Statistics")
def line_fit(x: list[float], y: list[float]) -> dict:
    """The straight line that fits best, and the correlation between x and y.

    Args:
        x: the values along the bottom.
        y: the values up the side.
    """
    slope, intercept = np.polyfit(x, y, 1)
    return {"slope": round(float(slope), 3), "intercept": round(float(intercept), 2),
            "correlation": round(float(np.corrcoef(x, y)[0, 1]), 3)}


@simple_step_tool(category="Charts")
def box_plot(table: pd.DataFrame, x: str, y: str) -> go.Figure:
    """A box per group, with every value beside it.

    Args:
        table: the data to draw.
        x: the column that says which group a row is in.
        y: the column to compare.
    """
    return px.box(table, x=x, y=y, points="all")


@simple_step_tool(category="Charts")
def scatter_plot(table: pd.DataFrame, x: str, y: str, color: str) -> go.Figure:
    """A dot per row, with the best straight line through all of them.

    Args:
        table: the data to draw.
        x: the column along the bottom.
        y: the column up the side.
        color: the column that sets each dot's colour.
    """
    figure = px.scatter(table, x=x, y=y, color=color)
    slope, intercept = np.polyfit(table[x].astype(float), table[y].astype(float), 1)
    ends = [float(table[x].min()), float(table[x].max())]
    figure.add_scatter(x=ends, y=[intercept + slope * e for e in ends], mode="lines", name="best line")
    return figure
