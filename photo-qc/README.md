# Photo quality check

Finds photos that are too dark, too bright or blurry, and evens out their lighting.

```bash
simple-steps run photo-qc/app.py
```

| Workflow | What it does | What it shows |
|---|---|---|
| `inspect` | measures each photo and gives a verdict | images and charts in cells, a folder as a resource |
| `fix-lighting` | brings every photo to the same brightness, with a before and after | tools that make new images |

What each sheet should hold is in [goal.md](goal.md).

## Try this

- Click a photo or a histogram to open it.
- In `judged`, add `blurriest=1000`, and see which photos no longer pass.
- Put your own `.jpg` or `.png` files in `data/photos` and refresh the `files` step.

Several steps say "the run differs from its plan". The results are right: it's a known issue in core
(see `known_issues.py`).

The photos are drawn by a script; three are spoiled on purpose.
