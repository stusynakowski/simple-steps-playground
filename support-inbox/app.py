"""Serves this use case: ``simple-steps run support-inbox/app.py``."""

import os
from pathlib import Path

import tools
from simple_steps_core.lang import Loaded
from SIMPLE_STEPS import App

# Steps name files as "data/…", read from the folder the server runs in.
os.chdir(Path(__file__).resolve().parent)

app = App(
    tools=[tools],
    resources=[tools.KeywordModel, tools.OllamaModel, tools.HelpArticles],
    loaded={
        "house_model": Loaded(tools.KeywordModel),
        # built on first use, so the app starts without Ollama
        "local_model": Loaded(tools.OllamaModel, model=os.environ.get("OLLAMA_MODEL", "llama3.2:3b")),
    },
    title="Support inbox",
)

if __name__ == "__main__":
    app.serve()
