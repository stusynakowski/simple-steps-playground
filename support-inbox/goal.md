# Goal: support inbox

**What are the tickets about, which can't wait, and what do we answer?**

From `data/tickets.csv` (one row per ticket) and `data/articles.json` (one help text per topic). The
same steps in plain Python are in [goal.py](goal.py).

Topics come from a stand-in for a language model. The first line that matches the message wins:

| Topic | Words |
|---|---|
| billing | charge, invoice, refund, card, billing |
| access | log in, login, password, locked |
| feature request | feature, would love, suggestion |
| bug | crash, error, broken, fail |
| other | anything else |

A real model may choose differently, so these results only hold for the stand-in.

## `triage`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `tickets` | `tickets.csv` | load | 12 |
| `with_topic` | `tickets` | add `topic`, by the rules above | 12 |
| `with_urgency` | `with_topic` | add `urgent`: the message has urgent, asap, immediately, locked out or today | 12 |
| `urgent_first` | `with_urgency` | sort urgent tickets to the top, otherwise in the same order | 12 |
| `urgent_only` | `with_topic` | keep urgent tickets | 4 |
| `per_topic` | `with_topic` | count tickets for each topic | 5 |

`per_topic` should be:

<!-- sheet triage.per_topic -->
| topic | per_topic |
|---|---|
| billing | 4 |
| bug | 3 |
| access | 2 |
| feature request | 2 |
| other | 1 |
<!-- end -->

`urgent_only` should be:

<!-- sheet triage.urgent_only -->
| ticket_id | customer | subject | message | topic |
|---|---|---|---|---|
| T-102 | Tom Okafor | App keeps crashing | The app crashes every time I open the reports page. This is urgent, our board meets today. | bug |
| T-103 | Mei Lin | Cannot log in | My password reset link says it has expired and now I am locked out. | access |
| T-107 | Sara Haddad | Locked out of the team account | Nobody on the team can log in since this morning. We need this fixed immediately. | access |
| T-112 | Kate Moore | Invoice address | Our invoice has the old company address. Can you correct it ASAP? | billing |
<!-- end -->

## `draft-replies`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `tickets` | `tickets.csv` | load | 12 |
| `with_topic` | `tickets` | add `topic`, by the rules above | 12 |
| `billing` | `with_topic` | keep billing tickets | 4 |
| `with_article` | `billing`, `articles.json` | add `article`: the topic's help text | 4 |
| `replies` | `with_article` | add `reply`: a greeting by first name, the article, a thank you | 4 |
| `lengths` | `replies` | count the words in each reply | 4 |

`lengths` should be:

<!-- sheet draft-replies.lengths -->
| words |
|---|
| 14 |
| 14 |
| 14 |
| 14 |
<!-- end -->
