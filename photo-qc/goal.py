"""The goal of photo-qc in plain numpy and pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
from PIL import Image

DATA = Path(__file__).parent / "data"


def grey(photo: np.ndarray) -> np.ndarray:
    red, green, blue = photo[..., 0], photo[..., 1], photo[..., 2]
    return 0.299 * red + 0.587 * green + 0.114 * blue


def brightness(photo: np.ndarray) -> float:
    return round(grey(photo).mean(), 1)


def sharpness(photo: np.ndarray) -> float:
    # how much each pixel differs from its four neighbours
    g = grey(photo)
    around = g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return round((4 * g[1:-1, 1:-1] - around).var(), 1)


def verdict(row: pd.Series) -> str:
    if row.brightness < 60:
        return "too dark"
    if row.brightness > 225:
        return "too bright"
    return "blurry" if row.sharpness < 60 else "ok"


def loaded() -> dict:
    files = pd.DataFrame({"file": sorted(p.name for p in (DATA / "photos").glob("*.png"))})
    pictures = [np.asarray(Image.open(DATA / "photos" / f).convert("RGB")) for f in files.file]
    return {"files": files, "photos": files.assign(photo=pd.Series(pictures))}


def inspect() -> dict:
    sheets = loaded()
    photos = sheets["photos"]
    with_brightness = photos.assign(brightness=photos.photo.map(brightness))
    measured = with_brightness.assign(sharpness=photos.photo.map(sharpness))
    judged = measured.assign(verdict=measured.apply(verdict, axis=1))
    charts = [px.histogram(x=grey(p).ravel(), nbins=16) for p in photos.photo]
    return {**sheets, "with_brightness": with_brightness, "measured": measured, "judged": judged,
            "usable": judged[judged.verdict == "ok"],
            "per_verdict": judged.groupby("verdict", sort=False).size().reset_index(name="per_verdict"),
            "histograms": photos.assign(histogram=pd.Series(charts, dtype=object))}


def fix_lighting() -> dict:
    sheets = loaded()
    photos = sheets["photos"]
    edited = [np.clip(p * (130 / grey(p).mean()), 0, 255).astype(np.uint8) for p in photos.photo]
    evened = photos.assign(edited=pd.Series(edited))
    return {**sheets, "evened": evened,
            "compared": evened.assign(before_after=pd.Series([np.hstack(pair) for pair in zip(photos.photo, edited)])),
            "checked": pd.DataFrame({"new_brightness": [brightness(p) for p in edited]}),
            "grey": pd.DataFrame({"grey": pd.Series([grey(p).round().astype(np.uint8) for p in edited])})}


GOALS = {"inspect": inspect, "fix-lighting": fix_lighting}
