"""Serves this use case: ``simple-steps run study-analysis/app.py``."""

import os
from pathlib import Path

import tools
from SIMPLE_STEPS import App

# Steps name files as "data/…", read from the folder the server runs in.
os.chdir(Path(__file__).resolve().parent)

app = App(
    tools=[tools],
    title="Study analysis",
)

if __name__ == "__main__":
    app.serve()
