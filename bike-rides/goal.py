"""The goal of bike-rides in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px

DATA = Path(__file__).parent / "data"


def all_rides() -> dict:
    rides_2025 = pd.read_csv(DATA / "rides_2025.csv")
    rides_2026 = pd.read_csv(DATA / "rides_2026.csv")
    return {"rides_2025": rides_2025, "rides_2026": rides_2026, "rides": pd.concat([rides_2025, rides_2026])}


def weather_effect() -> dict:
    sheets = all_rides()
    weather = pd.read_csv(DATA / "weather.csv")
    fused = sheets["rides"].merge(weather, on="date", how="inner", validate="one_to_one")
    dry_days = fused[fused.rain_mm <= 1]
    x, y = dry_days.temperature, dry_days.rides
    slope = x.cov(y) / x.var()
    fit = pd.DataFrame({"slope": [round(slope, 2)], "intercept": [round(y.mean() - slope * x.mean(), 1)],
                        "r_squared": [round(x.corr(y) ** 2, 3)]})
    return {**sheets, "weather": weather, "fused": fused, "dry_days": dry_days, "fit": fit,
            "scatter": px.scatter(dry_days, x="temperature", y="rides")}


def weekends() -> dict:
    sheets = all_rides()
    rides = sheets["rides"]
    weekend = pd.to_datetime(rides.date).dt.dayofweek >= 5
    with_day_type = rides.assign(day_type=weekend.map({True: "weekend", False: "weekday"}))
    per_day_type = (with_day_type.groupby("day_type", sort=False)["rides"]
                    .agg(days="count", mean="mean", lowest="min", highest="max").round(1).reset_index())
    busiest = with_day_type.sort_values("rides", ascending=False, kind="stable")
    return {**sheets, "with_day_type": with_day_type, "per_day_type": per_day_type,
            "chart": px.bar(per_day_type, x="day_type", y="mean"),
            "busiest": busiest, "top_five": busiest.head(5)}


GOALS = {"weather-effect": weather_effect, "weekends": weekends}
