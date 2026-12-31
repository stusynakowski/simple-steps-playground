"""
copy_core_examples.py: refresh core_examples/ from the installed simple-steps-core.

    python copy_core_examples.py            say what differs from core's own examples
    python copy_core_examples.py --write    copy them again, then review: git diff core_examples

core_examples/ is a copy on purpose. Core can record new results for its own
examples; the copy keeps the old ones until someone accepts the change here.

The files are core's, except that their imports name core in full, so they
run from here. Exits 1 if anything differs.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import re
import sys
from pathlib import Path

COPY = Path(__file__).resolve().parent / "core_examples"
#: the version copied, then every file copied: the only ones --write may delete
RECORD = COPY / "COPIED_FROM"


def files() -> dict[str, bytes]:
    """Core's example files as they are copied: path -> content."""
    from simple_steps_core import examples      # here, so the copy outlives core's own
    source, out = Path(examples.__file__).parent, {}
    for path in sorted(source.rglob("*")):
        inside = path.relative_to(source)
        if path.is_dir() or "__pycache__" in inside.parts:
            continue
        content = path.read_bytes()
        if path.suffix == ".py":
            # a relative import that leaves the examples folder is one of core's own modules
            dots = "." * (len(inside.parts) + 1)
            content = re.sub(rf"(?m)^(\s*)from {re.escape(dots)}(?=\w)", r"\1from simple_steps_core.",
                             content.decode("utf-8")).encode("utf-8")
        out[inside.as_posix()] = content
    return out


def workflows() -> dict[str, bytes]:
    """Each example of the copy, as the workflow file the app opens."""
    import core_examples
    return {f"workflows/{name}.simple-steps-workflow":
            (json.dumps(core_examples.saved(name), indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            for name in core_examples.names()}


def copied() -> list[str]:
    """The files the last copy wrote."""
    return RECORD.read_text(encoding="utf-8").splitlines()[1:] if RECORD.exists() else []


def differences() -> list[str]:
    """How core's examples differ from the copy, one line per file."""
    want, before = files(), copied()
    have = {f: (COPY / f).read_bytes() for f in {*want, *before} if (COPY / f).exists()}
    return [f"{'new' if f not in have else 'gone' if f not in want else 'changed'}: {f}"
            for f in sorted(want.keys() | have.keys()) if want.get(f) != have.get(f)]


def core_version() -> str:
    """The installed core: its version, and its commit when it came from git."""
    dist = importlib.metadata.distribution("simple-steps-core")
    origin = json.loads(dist.read_text("direct_url.json") or "{}")
    commit = origin.get("vcs_info", {}).get("commit_id", "")
    return f"simple-steps-core {dist.version}" + (f" ({commit[:7]})" if commit else "")


def write() -> None:
    before, new = copied(), files()

    def put(found: dict[str, bytes]) -> None:
        for name, content in found.items():
            (COPY / name).parent.mkdir(parents=True, exist_ok=True)
            (COPY / name).write_bytes(content)

    put(new)
    made = workflows()                      # from the copy just written
    put(made)
    for name in set(before) - {*new, *made}:
        (COPY / name).unlink(missing_ok=True)
    RECORD.write_text("\n".join([core_version(), *new, *made]) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--write", action="store_true", help="copy core's examples again")
    if parser.parse_args().write:
        write()
        print(f"copied from {core_version()}; review with: git diff core_examples")
        return 0
    found = [d for d in differences() if "workflows/" not in d]
    print(f"copy: {RECORD.read_text(encoding='utf-8').splitlines()[0]}\ninstalled: {core_version()}")
    print("\n".join(found) or "the same examples")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
