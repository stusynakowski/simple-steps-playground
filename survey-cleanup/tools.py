"""Tools for cleaning answers people typed by hand."""

import re

import pandas as pd
import plotly.express as px
from SIMPLE_STEPS import simple_step_tool

WORDS = {"poor": 1, "ok": 3, "good": 4, "great": 5}


@simple_step_tool(category="Clean")
def read_age(age: str | None) -> int:
    """An age as a number; fails when there isn't a believable one.

    Args:
        age: the age as it was typed.
    """
    if pd.isna(age):
        raise ValueError("no answer")
    found = re.search(r"\d+", str(age))
    if not found:
        raise ValueError(f"no number in {age!r}")
    if not 0 < int(found[0]) < 120:
        raise ValueError(f"{found[0]} isn't a believable age")
    return int(found[0])


@simple_step_tool(category="Clean")
def age_group(age_years: int | None) -> str:
    """The age group someone is in, or "unknown" without an age.

    Args:
        age_years: the age in years, if there is one.
    """
    if pd.isna(age_years):
        return "unknown"
    return "under 35" if age_years < 35 else "35 and over"


@simple_step_tool(category="Clean")
def read_rating(answer: str) -> int:
    """A rating from 1 to 5, from "4", "4/5", "4 out of 5" or a word such as "good".

    Args:
        answer: the rating as it was typed.
    """
    text = str(answer).strip().lower()
    if text in WORDS:
        return WORDS[text]
    found = re.match(r"[1-5]\b", text)
    if not found:
        raise ValueError(f"can't read a rating from {answer!r}")
    return int(found[0])


@simple_step_tool(category="Clean")
def split_choices(tools_used: str | None) -> list[str]:
    """Each choice in a list separated by semicolons, tidied up.

    Args:
        tools_used: the choices as they were typed.
    """
    return [c.strip().lower() for c in str(tools_used or "").split(";") if c.strip()]


@simple_step_tool(category="Clean")
def is_answered(choice: str | None) -> bool:
    """Whether there is an answer at all.

    Args:
        choice: one choice, or a gap.
    """
    return not pd.isna(choice)


@simple_step_tool(category="Summarize")
def average(values: list[float]) -> float:
    """The average of a column, or of each group of it.

    Args:
        values: the numbers to average.
    """
    return round(sum(values) / len(values), 2)


@simple_step_tool(category="Charts")
def bar_chart(table: pd.DataFrame, x: str, y: str) -> object:
    """A bar chart of one column against another.

    Args:
        table: the data to draw.
        x: the column along the bottom.
        y: the column that sets each bar's height.
    """
    return px.bar(table, x=x, y=y)
