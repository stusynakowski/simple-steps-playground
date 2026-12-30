"""The goal of sensor-watch in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px

DATA = Path(__file__).parent / "data"


def two_decimals(column: pd.Series) -> pd.Series:
    return column.map(lambda v: round(v, 2))


def filled_readings() -> dict:
    readings = pd.read_csv(DATA / "readings.csv")
    filled = readings.assign(temperature=readings.groupby("sensor")["temperature"].ffill())
    return {"readings": readings, "filled": filled}


def find_spikes() -> dict:
    sheets = filled_readings()
    filled = sheets["filled"]
    usual = two_decimals(filled.groupby("sensor")["temperature"].transform("median"))
    with_usual = filled.assign(usual=usual)
    with_offset = with_usual.assign(offset=two_decimals(with_usual.temperature - with_usual.usual))
    return {**sheets, "usual": with_usual[["usual"]], "with_usual": with_usual, "with_offset": with_offset,
            "spikes": with_offset[with_offset.offset.abs() > 5],
            "chart": px.line(filled, x="time", y="temperature", color="sensor")}


def trends() -> dict:
    sheets = filled_readings()
    filled = sheets["filled"]
    per_sensor = filled.groupby("sensor")["temperature"]
    with_smooth = filled.assign(smooth=two_decimals(per_sensor.transform(lambda t: t.rolling(3, min_periods=1).mean())))
    with_record = filled.assign(record_high=per_sensor.cummax())
    side_by_side = filled.pivot(index="time", columns="sensor", values="temperature").reset_index()
    return {**sheets, "smooth": with_smooth[["smooth"]], "with_smooth": with_smooth,
            "smooth_chart": px.line(with_smooth, x="time", y="smooth", color="sensor"),
            "record_high": with_record[["record_high"]], "with_record": with_record,
            "side_by_side": side_by_side}


GOALS = {"find-spikes": find_spikes, "trends": trends}
