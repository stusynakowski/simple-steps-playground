"""Tools and resources for sorting support tickets.

A *resource* is something tools use that isn't data. Here: a text model and a
set of help articles. Resource types and their methods use core's decorators
(``simple_steps_core.lang``), which core 2.0 workflows need for bound tools
such as ``res["articles"].find``.
"""

import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Literal

from simple_steps_core.lang import simple_step_resource
from simple_steps_core.lang import simple_step_tool as bound_tool
from SIMPLE_STEPS import simple_step_tool

TOPICS = {
    "billing": ("charge", "invoice", "refund", "card", "billing"),
    "access": ("log in", "login", "password", "locked"),
    "feature request": ("feature", "would love", "suggestion"),
    "bug": ("crash", "error", "broken", "fail"),
    "other": (),
}
URGENT = ("urgent", "asap", "immediately", "locked out", "today")


class TextModel:
    """Any model that can pick one label for a text."""

    def choose(self, text: str, labels: list[str]) -> str:
        raise NotImplementedError


@simple_step_resource
class KeywordModel(TextModel):
    """A stand-in for a language model: picks a label by keywords. No network."""

    def choose(self, text: str, labels: list[str]) -> str:
        low = text.lower()
        return next((label for label in labels if any(w in low for w in TOPICS.get(label, ()))), labels[-1])


@simple_step_resource
class OllamaModel(TextModel):
    """A real language model, run on this computer by Ollama (https://ollama.com)."""

    def __init__(self, model: str = "llama3.2:3b", host: str = "http://localhost:11434"):
        self.model, self.host = model, host.rstrip("/")

    def choose(self, text: str, labels: list[str]) -> str:
        body = {
            "model": self.model, "stream": False, "think": False,
            "messages": [{"role": "user", "content":
                          f"Choose the one label that fits this support ticket best.\n"
                          f"Labels: {', '.join(labels)}\n\nTicket: {text}"}],
            "format": {"type": "object", "required": ["label"],
                       "properties": {"label": {"type": "string", "enum": labels}}},
            "options": {"temperature": 0, "seed": 0},
        }
        request = urllib.request.Request(f"{self.host}/api/chat", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=120) as reply:
                answer = json.loads(reply.read())["message"]["content"]
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"Ollama refused: {exc.read().decode(errors='replace')[:200]}") from None
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama isn't answering at {self.host}: {exc.reason}") from None
        return json.loads(answer)["label"]


@simple_step_resource
class HelpArticles:
    """Help articles by topic, read from a JSON file."""

    def __init__(self, path: str = "data/articles.json"):
        self.articles = json.loads(Path(path).read_text(encoding="utf-8"))

    @bound_tool
    def find(self, topic: str) -> str:
        """The help article for a topic.

        Args:
            topic: the ticket's topic.
        """
        return self.articles.get(topic, self.articles["other"])


@simple_step_tool(category="Support")
def topic_of(message: str, model: TextModel) -> str:
    """What a ticket is about, chosen by a text model.

    Args:
        message: the ticket's text.
        model: the model to ask.
    """
    return model.choose(message, list(TOPICS))


@simple_step_tool(category="Support")
def is_urgent(message: str) -> bool:
    """Whether a ticket asks for help right away.

    Args:
        message: the ticket's text.
    """
    return any(word in message.lower() for word in URGENT)


@simple_step_tool(category="Support")
def is_topic(topic: str, wanted: Literal["billing", "access", "feature request", "bug", "other"] = "billing") -> bool:
    """Whether a ticket is about one topic.

    Args:
        topic: the ticket's topic.
        wanted: the topic to keep.
    """
    return topic == wanted


@simple_step_tool(category="Support")
def draft_reply(customer: str, article: str, tone: Literal["friendly", "formal"] = "friendly") -> str:
    """A reply to a customer, built around a help article.

    Args:
        customer: who wrote in.
        article: the help text to include.
        tone: how the reply opens and closes.
    """
    if tone == "formal":
        return f"Dear {customer},\n\n{article}\n\nKind regards,\nSupport"
    return f"Hi {customer.split()[0]},\n\n{article}\n\nThanks!\nSupport"


@simple_step_tool(category="Support")
def word_count(text: str) -> int:
    """The number of words in a text.

    Args:
        text: the text to count.
    """
    return len(re.findall(r"\S+", text))
