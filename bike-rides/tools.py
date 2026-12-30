"""Tools for seeing how the weather changes the number of bike rides."""

from datetime import date as calendar_date

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from SIMPLE_STEPS import simple_step_tool


@simple_step_tool(category="Rides")
def day_type(date: str) -> str:
    """Whether a date is a weekday or in a weekend.

    Args:
        date: a date, YYYY-MM-DD.
    """
    return "weekend" if calendar_date.fromisoformat(str(date)[:10]).weekday() >= 5 else "weekday"


@simple_step_tool(category="Rides")
def is_dry(rain_mm: float, most: float = 1) -> bool:
    """Whether a day had little or no rain.

    Args:
        rain_mm: the day's rain, in millimetres.
        most: the most rain a dry day can have.
    """
    return rain_mm <= most


@simple_step_tool(category="Statistics")
def summary_of(values: list[float]) -> dict:
    """How many values there are, their mean, and the lowest and highest.

    Args:
        values: the numbers to describe.
    """
    x = np.asarray(values, dtype=float)
    return {"days": len(x), "mean": round(float(x.mean()), 1), "lowest": float(x.min()), "highest": float(x.max())}


@simple_step_tool(category="Statistics")
def line_fit(x: list[float], y: list[float]) -> dict:
    """The straight line that fits best, and how much of the change in y it explains.

    Args:
        x: the values along the bottom.
        y: the values up the side.
    """
    slope, intercept = np.polyfit(x, y, 1)
    return {"slope": round(float(slope), 2), "intercept": round(float(intercept), 1),
            "r_squared": round(float(np.corrcoef(x, y)[0, 1]) ** 2, 3)}


@simple_step_tool(category="Charts")
def bar_chart(table: pd.DataFrame, x: str, y: str) -> go.Figure:
    """A bar chart of one column against another.

    Args:
        table: the data to draw.
        x: the column along the bottom.
        y: the column that sets each bar's height.
    """
    return px.bar(table, x=x, y=y)


@simple_step_tool(category="Charts")
def scatter_plot(table: pd.DataFrame, x: str, y: str) -> go.Figure:
    """A dot per row, with the best straight line through them.

    Args:
        table: the data to draw.
        x: the column along the bottom.
        y: the column up the side.
    """
    figure = px.scatter(table, x=x, y=y)
    slope, intercept = np.polyfit(table[x].astype(float), table[y].astype(float), 1)
    ends = [float(table[x].min()), float(table[x].max())]
    figure.add_scatter(x=ends, y=[intercept + slope * e for e in ends], mode="lines", name="best line")
    return figure
