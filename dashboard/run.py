"""Cross-platform launcher: offline flags + a Streamlit theme taken from the tokens.

    python dashboard/run.py [--port 8501] [--headless]

The app draws itself from dashboard/ui/tokens.py. The Streamlit theme below
only colours the first paint, before the app's own CSS arrives; it reads the
same tokens, so they stay the single source of colour.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))


def theme_flags() -> list[str]:
    from dashboard.ui import tokens

    color = tokens.LIGHT
    return [
        "--theme.base",
        "light",
        "--theme.primaryColor",
        color["run"],
        "--theme.backgroundColor",
        color["bench"],
        "--theme.secondaryBackgroundColor",
        color["body"],
        "--theme.textColor",
        color["ink"],
    ]


def flags(port: str, headless: bool) -> list[str]:
    """Everything the app needs to run offline, with telemetry off."""
    return [
        "--server.address",
        "localhost",
        "--server.port",
        port,
        "--server.headless",
        str(headless).lower(),
        "--server.enableStaticServing",
        "true",
        "--server.showEmailPrompt",
        "false",
        "--browser.gatherUsageStats",
        "false",
        "--client.toolbarMode",
        "minimal",
        *theme_flags(),
    ]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="8501")
    ap.add_argument("--headless", action="store_true")
    a = ap.parse_args(argv)
    from streamlit.web import cli

    sys.argv = ["streamlit", "run", str(HERE / "app.py"), *flags(a.port, a.headless)]
    sys.exit(cli.main())


if __name__ == "__main__":
    main()
