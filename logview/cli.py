"""CLI entry point: `logview [DIR]` -> serve UI on localhost and open browser."""
from __future__ import annotations

import argparse
import os
import threading
import webbrowser
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(
        prog="seemylogs", description="Point it at a log folder and read the run's story in your browser."
    )
    ap.add_argument(
        "dir", nargs="?", default=".", help="log folder to read (default: cwd)"
    )
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument(
        "--no-browser", action="store_true", help="do not auto-open browser"
    )
    args = ap.parse_args()

    log_dir = Path(args.dir).resolve()
    if not log_dir.is_dir():
        ap.error(f"not a directory: {log_dir}")

    os.environ["LOGVIEW_DIR"] = str(log_dir)

    import uvicorn  # imported late so --help stays fast

    url = f"http://{args.host}:{args.port}"
    print(f"seemylogs serving {log_dir}\n  -> {url}")

    if not args.no_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    uvicorn.run("logview.server:app", host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
