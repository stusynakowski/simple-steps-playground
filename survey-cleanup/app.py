"""Serves this use case: ``simple-steps run survey-cleanup/app.py``."""

import os
from pathlib import Path

import tools
from SIMPLE_STEPS import App

# Steps name files as "data/…", read from the folder the server runs in.
os.chdir(Path(__file__).resolve().parent)

app = App(
    tools=[tools],
    title="Survey cleanup",
)

if __name__ == "__main__":
    app.serve()
