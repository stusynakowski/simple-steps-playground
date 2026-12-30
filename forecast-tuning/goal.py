"""The goal of forecast-tuning in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px

DATA = Path(__file__).parent / "data"


def forecast(past: pd.Series, window: int, trend: float) -> float:
    recent = past.tail(window)
    monthly_step = (recent.iloc[-1] - recent.iloc[0]) / (window - 1)
    # the mean sits in the middle of the window: (window + 1) / 2 months before the next one
    return recent.mean() + trend * monthly_step * (window + 1) / 2


def pick_settings() -> dict:
    visits = pd.read_csv(DATA / "visits.csv")
    history = visits.visits
    tried = pd.DataFrame([
        {"window": window, "trend": trend, "error": round(sum(
            abs(forecast(history[:month], window, trend) - history[month]) for month in range(24, 36)) / 12, 1)}
        for window in (2, 3, 6, 12) for trend in (0.0, 0.5, 1.0)])
    ranked = tried.sort_values("error", kind="stable")
    best = ranked.head(1)
    window, trend = int(best.window.iloc[0]), float(best.trend.iloc[0])
    return {"visits": visits, "tried": tried, "ranked": ranked, "best": best,
            "map_of_errors": px.imshow(tried.pivot(index="trend", columns="window", values="error")),
            "forecast": best.assign(next_month=round(forecast(history, window, trend), 1)),
            "all_time": pd.DataFrame({"all_time": [history.sum()]})}


GOALS = {"pick-settings": pick_settings}
