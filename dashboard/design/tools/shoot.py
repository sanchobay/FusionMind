"""Screenshot every mockup page with Playwright (dev tool, outside the lock).

Run with the tools venv, not the repo venv:

    C:/Projects/fm-tools/venv/Scripts/python.exe dashboard/design/tools/shoot.py

Booth sizes 1920x1080 and 1366x768 are captured full-page. Overview and
Results also get a viewport-only "fold" capture at 1366x768 (what a judge sees
without scrolling). 1024x768 is a no-horizontal-scroll smoke check only (see
check_mockup.py), so no PNG is stored for it. Every request that is not
file:// is aborted, so a page that needs the network shows up broken.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

DESIGN = Path(__file__).resolve().parent.parent
MOCKUP = DESIGN / "mockup"
OUT = DESIGN / "screenshots"

PAGES = [
    "index",
    "simulation",
    "controller-settings",
    "optimization",
    "results#no-results",
    "results#infra-only",
    "results#evidence",
    "results#invalid",
    "sensitivity",
    "methodology",
    "tamper-check",
    "legacy",
    "mission-to-mars",
    "engine-control-room",
    "states",
]
SIZES = [(1920, 1080), (1366, 768)]
FOLD = {"index", "results#no-results", "results#evidence"}


def chromium_path() -> str | None:
    """Reuse the Chromium build already on this PC (no browser download)."""
    override = os.environ.get("FM_CHROMIUM")
    if override:
        return override
    root = Path(os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright"))
    shells = sorted(
        root.glob("chromium_headless_shell-*/chrome-headless-shell-win64/*.exe")
    )
    return str(shells[-1]) if shells else None


def name_for(page: str) -> str:
    base, _, state = page.partition("#")
    return f"{base}-{state}" if state else base


def main() -> int:
    OUT.mkdir(exist_ok=True)
    blocked: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chromium_path())
        for w, h in SIZES:
            ctx = browser.new_context(viewport={"width": w, "height": h})
            ctx.route(
                "**/*",
                lambda route: (
                    route.continue_()
                    if route.request.url.startswith("file:")
                    else (blocked.append(route.request.url), route.abort())
                ),
            )
            page = ctx.new_page()
            for item in PAGES:
                base, _, state = item.partition("#")
                url = (MOCKUP / f"{base}.html").as_uri() + (
                    f"#{state}" if state else ""
                )
                page.goto("about:blank")
                page.goto(url)
                page.evaluate("document.fonts.ready")
                page.evaluate("window.scrollTo(0, 0)")  # :target scrolls; show the top
                stem = f"{name_for(item)}-{w}x{h}"
                page.screenshot(path=OUT / f"{stem}.png", full_page=True)
                if (w, h) == (1366, 768) and item in FOLD:
                    page.screenshot(path=OUT / f"{stem}-fold.png", full_page=False)
            ctx.close()
        browser.close()
    print(f"screenshots in {OUT}; blocked external requests: {len(blocked)}")
    for url in blocked:
        print("  blocked:", url)
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main())
