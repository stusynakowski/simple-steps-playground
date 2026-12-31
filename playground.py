"""
playground.py: list the use cases, or start their servers.

    python playground.py                     list the use cases
    python playground.py sales-report        start one, and open it in the browser
    python playground.py sales-report photo-qc   start several, a port each
    python playground.py all                 start every one
    python playground.py all --no-browser    the same, without opening tabs

One Simple Steps process serves one app, so each use case gets its own server.
Ctrl-C stops the ones started here.
"""

from __future__ import annotations

import argparse
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def use_cases() -> list[str]:
    """Every folder here with an app.py."""
    return sorted(p.parent.name for p in ROOT.glob("*/app.py") if not p.parent.name.startswith("."))


def about(name: str) -> str:
    """A use case's one line: the first plain paragraph line of its README."""
    readme = ROOT / name / "README.md"
    lines = readme.read_text(encoding="utf-8").splitlines() if readme.exists() else []
    return next((line for line in lines if line and not line.startswith("#")), "")


def free_port(wanted: int = 0) -> int:
    """*wanted* if nothing uses it, else a later free one; 0 for any."""
    while True:
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", wanted))
                return s.getsockname()[1]
            except OSError:
                wanted += 1


def serve_command(app_file: Path, port: int, browser: bool = False) -> list[str]:
    """The command that serves the app in *app_file*: ``simple-steps run <app_file>``."""
    return [sys.executable, "-m", "simple_steps", "run", str(app_file),
            "--port", str(port), *([] if browser else ["--no-browser"])]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("names", nargs="*", help="use cases to start, or 'all'")
    parser.add_argument("--port", type=int, default=8000, help="the first port to try (default: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="don't open browser tabs")
    args = parser.parse_args()

    known = use_cases()
    if not args.names:
        width = max(map(len, known), default=0)
        for name in known:
            print(f"  {name:<{width}}  {about(name)}")
        print("\nStart one with: python playground.py <name>")
        return 0
    names = known if args.names == ["all"] else args.names
    unknown = [n for n in names if n not in known]
    if unknown:
        parser.error(f"no use case called {', '.join(unknown)}; there are: {', '.join(known)}")

    servers, port = [], args.port
    # a stop request ends the servers too, as Ctrl-C does
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        for name in names:
            port = free_port(port)
            print(f"  {name}: http://localhost:{port}", flush=True)
            servers.append(subprocess.Popen(serve_command(ROOT / name / "app.py", port, not args.no_browser), cwd=ROOT))
            port += 1
        while any(s.poll() is None for s in servers):
            time.sleep(0.5)
        return max(abs(s.returncode) for s in servers)
    except KeyboardInterrupt:
        return 0
    finally:
        for s in servers:
            if s.poll() is None:
                s.terminate()
        for s in servers:
            s.wait()


if __name__ == "__main__":
    sys.exit(main())
