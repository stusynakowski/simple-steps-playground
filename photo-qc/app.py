"""Serves this use case: ``simple-steps run photo-qc/app.py``."""

import os
from pathlib import Path

import tools
from SIMPLE_STEPS import App

# Steps name files as "data/…", read from the folder the server runs in.
os.chdir(Path(__file__).resolve().parent)

app = App(
    tools=[tools],
    resources=[tools.PhotoFolder],
    title="Photo quality check",
)

if __name__ == "__main__":
    app.serve()
