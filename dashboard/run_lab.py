"""Launcher of the lab: the same offline flags and theme as dashboard/run.py.

python dashboard/run_lab.py [--port 8502] [--headless]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))


def main(argv: list[str] | None = None) -> None:
    from dashboard.run import flags

    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="8502")
    ap.add_argument("--headless", action="store_true")
    a = ap.parse_args(argv)
    from streamlit.web import cli

    sys.argv = [
        "streamlit",
        "run",
        str(HERE / "lab_app.py"),
        *flags(a.port, a.headless),
    ]
    sys.exit(cli.main())


if __name__ == "__main__":
    main()
