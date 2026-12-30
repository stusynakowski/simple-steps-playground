# Support inbox

Sorts support tickets by topic and urgency, then drafts replies.

```bash
simple-steps run support-inbox/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `triage` | gives each ticket a topic, finds the urgent ones, counts per topic | a ready-made resource, `res["house_model"]`, given to a tool |
| `draft-replies` | writes a reply to each billing ticket from a help article | a resource with its own tool, `res["articles"].find` |

`house_model` is a stand-in for a language model: it looks for keywords, needs no network and always
gives the same answer.

What each sheet should hold is in [goal.md](goal.md).

## Try this

- In `draft-replies`, change `wanted="billing"` to `wanted="bug"`, or `tone="friendly"` to `tone="formal"`.
- **Use a real model.** With [Ollama](https://ollama.com) running, start the app with a model you have:

  ```bash
  OLLAMA_MODEL=llama3.2:3b simple-steps run support-inbox/app.py
  ```

  Then, in `with_topic`, change `res["house_model"]` to `res["local_model"]`, and compare the topics.
  Everything stays on your computer.
