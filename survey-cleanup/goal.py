"""The goal of survey-cleanup in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words. A cell that should fail
holds the exception.
"""

import re
from pathlib import Path

import pandas as pd
import plotly.express as px

DATA = Path(__file__).parent / "data"
WORDS = {"poor": 1, "ok": 3, "good": 4, "great": 5}


def one_answer_each() -> dict:
    responses = pd.read_csv(DATA / "responses.csv")
    return {"responses": responses, "unique": responses.drop_duplicates("respondent")}


def age_or_error(typed: object) -> object:
    digits = re.search(r"\d+", "" if pd.isna(typed) else str(typed))
    if digits and 0 < int(digits[0]) < 120:
        return int(digits[0])
    return ValueError(f"no believable age in {typed!r}")


def clean_ages() -> dict:
    sheets = one_answer_each()
    strict = [age_or_error(a) for a in sheets["unique"].age]
    years = [None if isinstance(a, Exception) else a for a in strict]
    groups = ["unknown" if a is None else "under 35" if a < 35 else "35 and over" for a in years]
    with_age = sheets["unique"].assign(age_years=pd.Series(years, dtype=object).to_numpy())
    grouped = with_age.assign(group=groups)
    per_group = grouped.groupby("group", sort=False).size().reset_index(name="per_group")
    return {**sheets, "strict": pd.DataFrame({"age_years": strict}), "with_age": with_age,
            "grouped": grouped, "per_group": per_group}


def tools_used() -> dict:
    sheets = one_answer_each()
    unique = sheets["unique"]
    choices = unique.tools_used.fillna("").str.lower().str.split(";").map(lambda c: [x.strip() for x in c if x.strip()])
    one_per_row = unique.assign(choice=choices).explode("choice")
    answered = one_per_row[one_per_row.choice.notna()]
    popular = answered.groupby("choice", sort=False).size().reset_index(name="people")
    ranked = popular.sort_values("people", ascending=False, kind="stable")
    return {**sheets, "one_per_row": one_per_row, "answered": answered, "popular": popular, "ranked": ranked,
            "chart": px.bar(ranked, x="choice", y="people")}


def ratings() -> dict:
    sheets = one_answer_each()
    questions = ["ease", "speed", "support"]
    # one row per answer, each respondent's three together
    rows = [(r.respondent, q, getattr(r, q)) for r in sheets["unique"].itertuples() for q in questions]
    long = pd.DataFrame(rows, columns=["respondent", "question", "answer"])
    scored = long.assign(rating=[WORDS.get(a.strip().lower()) or int(a.strip()[0]) for a in long.answer])
    per_question = scored.groupby("question", sort=False)["rating"].mean().round(2).reset_index(name="average")
    return {**sheets, "long": long, "scored": scored, "per_question": per_question,
            "chart": px.bar(per_question, x="question", y="average")}


GOALS = {"clean-ages": clean_ages, "tools-used": tools_used, "ratings": ratings}
