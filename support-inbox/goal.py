"""The goal of support-inbox in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words. The topic rules are the
stand-in model's; a real language model may choose other topics.
"""

import json
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"
#: the first topic with a word in the message wins
TOPIC_WORDS = [
    ("billing", "charge|invoice|refund|card|billing"),
    ("access", "log in|login|password|locked"),
    ("feature request", "feature|would love|suggestion"),
    ("bug", "crash|error|broken|fail"),
]
URGENT_WORDS = "urgent|asap|immediately|locked out|today"


def tickets_with_topic() -> dict:
    tickets = pd.read_csv(DATA / "tickets.csv")
    message = tickets.message.str.lower()
    topic = pd.Series("other", index=tickets.index)
    for name, words in reversed(TOPIC_WORDS):
        topic[message.str.contains(words)] = name
    return {"tickets": tickets, "with_topic": tickets.assign(topic=topic)}


def triage() -> dict:
    sheets = tickets_with_topic()
    with_topic = sheets["with_topic"]
    with_urgency = with_topic.assign(urgent=with_topic.message.str.lower().str.contains(URGENT_WORDS))
    return {**sheets, "with_urgency": with_urgency,
            "urgent_first": with_urgency.sort_values("urgent", ascending=False, kind="stable"),
            "urgent_only": with_topic[with_urgency.urgent],
            "per_topic": with_topic.groupby("topic", sort=False).size().reset_index(name="per_topic")}


def draft_replies() -> dict:
    sheets = tickets_with_topic()
    articles = json.loads((DATA / "articles.json").read_text(encoding="utf-8"))
    billing = sheets["with_topic"].query("topic == 'billing'")
    with_article = billing.assign(article=billing.topic.map(articles))
    first_name = with_article.customer.str.split().str[0]
    replies = with_article.assign(reply="Hi " + first_name + ",\n\n" + with_article.article + "\n\nThanks!\nSupport")
    return {**sheets, "billing": billing, "with_article": with_article, "replies": replies,
            "lengths": pd.DataFrame({"words": replies.reply.str.split().str.len()})}


GOALS = {"triage": triage, "draft-replies": draft_replies}
