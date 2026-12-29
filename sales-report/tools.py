"""Tools for a small café chain's sales."""

import pandas as pd
import plotly.express as px
from SIMPLE_STEPS import simple_step_tool


@simple_step_tool(category="Sales")
def revenue_of(price: float, quantity: int) -> float:
    """An order's revenue: its price times its quantity.

    Args:
        price: the price of one item.
        quantity: how many were sold.
    """
    return round(price * quantity, 2)


@simple_step_tool(category="Sales")
def profit_of(price: float, cost: float, quantity: int) -> float:
    """An order's profit: what is left after the cost of the items.

    Args:
        price: the price of one item.
        cost: what one item costs the shop.
        quantity: how many were sold.
    """
    return round((price - cost) * quantity, 2)


@simple_step_tool(category="Sales")
def is_big_order(revenue: float, threshold: float = 50) -> bool:
    """Whether an order brought in at least a given amount.

    Args:
        revenue: the order's revenue.
        threshold: the smallest revenue that counts as big.
    """
    return revenue >= threshold


@simple_step_tool(category="Sales")
def sum_of(values: list[float]) -> float:
    """The sum of a column, or of each group of it.

    Args:
        values: the numbers to add up.
    """
    return round(sum(values), 2)


@simple_step_tool(category="Charts")
def bar_chart(table: pd.DataFrame, x: str, y: str, title: str = "") -> object:
    """A bar chart of one column against another.

    Args:
        table: the data to draw.
        x: the column along the bottom.
        y: the column that sets each bar's height.
        title: the chart's title.
    """
    return px.bar(table, x=x, y=y, title=title)
