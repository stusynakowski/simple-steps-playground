"""Tools for choosing a forecast's settings by trying many of them."""

import pandas as pd
import plotly.express as px
from SIMPLE_STEPS import simple_step_tool


def _predict(history: list[float], window: int, trend: float) -> float:
    recent = history[-window:]
    step = (recent[-1] - recent[0]) / max(window - 1, 1)
    return sum(recent) / window + trend * step * (window + 1) / 2


@simple_step_tool(category="Forecast")
def forecast_error(history: list[float], window: int, trend: float) -> float:
    """How far off a forecast would have been, on average, over the last 12 months.

    Args:
        history: the monthly values, oldest first.
        window: how many recent months the forecast looks at.
        trend: how much of the recent trend to follow, 0 (none) to 1 (all).
    """
    misses = [abs(_predict(history[:i], window, trend) - history[i])
              for i in range(len(history) - 12, len(history))]
    return round(sum(misses) / len(misses), 1)


@simple_step_tool(category="Forecast")
def next_month(history: list[float], window: int, trend: float) -> float:
    """The forecast for the month after the last one.

    Args:
        history: the monthly values, oldest first.
        window: how many recent months the forecast looks at.
        trend: how much of the recent trend to follow, 0 (none) to 1 (all).
    """
    return round(_predict(history, window, trend), 1)


@simple_step_tool(category="Forecast")
def running_total(acc: float, visits: float) -> float:
    """The total so far, given the total before this row.

    Args:
        acc: the total before this row.
        visits: this row's visits.
    """
    return float(acc + visits)


@simple_step_tool(category="Charts")
def heatmap(table: pd.DataFrame, x: str, y: str, value: str) -> object:
    """A grid of colours: one square per pair of settings.

    Args:
        table: one row per pair of settings.
        x: the setting along the bottom.
        y: the setting up the side.
        value: the column that sets each square's colour.
    """
    grid = table.pivot(index=y, columns=x, values=value)
    return px.imshow(grid, text_auto=True, labels={"x": x, "y": y, "color": value})
