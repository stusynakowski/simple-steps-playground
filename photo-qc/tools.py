"""Tools for checking photos: each photo is a cell, as a numpy array.

``PhotoFolder`` uses core's decorators, which core 2.0 workflows need for
bound tools such as ``res["photos"].load``.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from PIL import Image
from simple_steps_core.lang import simple_step_resource
from simple_steps_core.lang import simple_step_tool as bound_tool
from SIMPLE_STEPS import simple_step_tool


def _grey(photo: np.ndarray) -> np.ndarray:
    return photo[..., :3] @ np.array([0.299, 0.587, 0.114])


@simple_step_resource
class PhotoFolder:
    """A folder of photos."""

    def __init__(self, path: str = "data/photos"):
        self.folder = Path(path).expanduser()
        if not self.folder.is_dir():
            raise ValueError(f"no folder at {self.folder}")

    @bound_tool
    def files(self) -> pd.DataFrame:
        """One row per photo in the folder."""
        found = (p.name for p in self.folder.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"})
        return pd.DataFrame({"file": sorted(found)})

    @bound_tool
    def load(self, file: str) -> np.ndarray:
        """The photo in a file.

        Args:
            file: the photo's file name.
        """
        with Image.open(self.folder / file) as image:
            return np.asarray(image.convert("RGB"))


@simple_step_tool(category="Measure")
def brightness_of(photo: np.ndarray) -> float:
    """How bright a photo is, from 0 (black) to 255 (white).

    Args:
        photo: a photo from an earlier step.
    """
    return round(float(_grey(photo).mean()), 1)


@simple_step_tool(category="Measure")
def sharpness_of(photo: np.ndarray) -> float:
    """How much fine detail a photo has; a blurry one scores low.

    Args:
        photo: a photo from an earlier step.
    """
    g = _grey(photo)
    edges = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return round(float(edges.var()), 1)


@simple_step_tool(category="Measure")
def verdict_on(brightness: float, sharpness: float, darkest: float = 60, brightest: float = 225,
               blurriest: float = 60) -> str:
    """Whether a photo is usable, or what is wrong with it.

    Args:
        brightness: the photo's brightness.
        sharpness: the photo's sharpness.
        darkest: below this brightness a photo is too dark.
        brightest: above this brightness a photo is too bright.
        blurriest: below this sharpness a photo is blurry.
    """
    if brightness < darkest:
        return "too dark"
    if brightness > brightest:
        return "too bright"
    return "blurry" if sharpness < blurriest else "ok"


@simple_step_tool(category="Measure")
def is_verdict(verdict: str, wanted: str = "ok") -> bool:
    """Whether a photo got a given verdict.

    Args:
        verdict: the photo's verdict.
        wanted: the verdict to keep.
    """
    return verdict == wanted


@simple_step_tool(category="Measure")
def histogram(photo: np.ndarray) -> go.Figure:
    """A chart of how many pixels are dark, medium or bright.

    Args:
        photo: a photo from an earlier step.
    """
    counts, edges = np.histogram(_grey(photo), bins=16, range=(0, 256))
    return go.Figure(go.Bar(x=edges[:-1].tolist(), y=counts.tolist()), layout_title_text="Brightness")


@simple_step_tool(category="Edit")
def to_grayscale(photo: np.ndarray) -> np.ndarray:
    """The photo in shades of grey.

    Args:
        photo: a photo from an earlier step.
    """
    return np.stack([_grey(photo).round().astype(np.uint8)] * 3, axis=-1)


@simple_step_tool(category="Edit")
def set_brightness(photo: np.ndarray, target: float = 130) -> np.ndarray:
    """The photo made brighter or darker, to a target brightness.

    Args:
        photo: a photo from an earlier step.
        target: the brightness to aim for, 0 to 255.
    """
    return (photo * (target / max(_grey(photo).mean(), 1))).clip(0, 255).astype(np.uint8)


@simple_step_tool(category="Edit")
def side_by_side(photo: np.ndarray, edited: np.ndarray) -> np.ndarray:
    """Two photos of the same height next to each other.

    Args:
        photo: the photo on the left.
        edited: the photo on the right.
    """
    return np.concatenate([photo, edited], axis=1)
