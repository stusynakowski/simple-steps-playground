"""Tools for temperature readings from several sensors."""

import statistics

import pandas as pd
import plotly.express as px
from SIMPLE_STEPS import simple_step_tool


@simple_step_tool(category="Sensors")
def median_of(values: list[float]) -> float:
    """The middle value of a column, a group or a window.

    Args:
        values: the numbers to look at.
    """
    return round(statistics.median(values), 2)


@simple_step_tool(category="Sensors")
def mean_of(values: list[float]) -> float:
    """The average of a column, a group or a window.

    Args:
        values: the numbers to average.
    """
    return round(statistics.fmean(values), 2)


@simple_step_tool(category="Sensors")
def highest(values: list[float]) -> float:
    """The largest value of a column, a group or a window.

    Args:
        values: the numbers to look at.
    """
    return max(values)


@simple_step_tool(category="Sensors")
def difference(value: float, usual: float) -> float:
    """How far a value is from what is usual.

    Args:
        value: the value measured.
        usual: the value expected.
    """
    return round(value - usual, 2)


@simple_step_tool(category="Sensors")
def is_spike(offset: float, limit: float = 5) -> bool:
    """Whether a reading is further from usual than a limit.

    Args:
        offset: the reading's distance from usual.
        limit: the largest distance that is still normal.
    """
    return abs(offset) > limit


@simple_step_tool(category="Charts")
def line_chart(table: pd.DataFrame, x: str, y: str, color: str) -> object:
    """A line chart, one line per group.

    Args:
        table: the data to draw.
        x: the column along the bottom.
        y: the column that sets the height.
        color: the column that says which line a row belongs to.
    """
    return px.line(table, x=x, y=y, color=color)
