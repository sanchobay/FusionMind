"""Screenshots of the QR site on a phone (390 px) and a laptop (1366 px); with --play, a playback check.

Usage: python shoot_site.py <url or path of index.html> <out folder> [--play]
  --play  opens the page in Microsoft Edge (it plays H.264), plays each film for two seconds and prints
          whether its time moved; for a web address it also checks the page, the PDF and the films over
          HTTP (status, type, first bytes, range requests that phones use for video).
Only the site's own address is loaded; every other request is blocked. Run it with the Playwright Python
(C:\\Projects\\fm-tools\\venv) under lock.ps1.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright

PLAY = """async () => {
  const out = [];
  for (const v of document.querySelectorAll('video')) {
    v.muted = true;
    try { await v.play(); } catch (e) { out.push({src: v.currentSrc, error: String(e)}); continue; }
    await new Promise(r => setTimeout(r, 2000));
    out.push({src: v.currentSrc.split('/').pop(), seconds: Math.round(v.duration), time: +v.currentTime.toFixed(2),
              ready: v.readyState, error: v.error && v.error.code});
    v.pause();
  }
  return out;
}"""


def http_checks(url: str, page_html: str) -> None:
    files = [url] + [urljoin(url, x) for x in dict.fromkeys(re.findall(r'(?:href|src|poster)="([^"#][^"]*)"', page_html))
                     if not x.startswith("http")]
    for f in files:
        with urllib.request.urlopen(urllib.request.Request(f, method="GET"), timeout=30) as r:
            head = r.read(5)
            print(f"http {r.status} {r.headers.get('Content-Type', '')[:24]:24} {head[:5]!r:12} {f}")
        if f.endswith(".mp4"):
            req = urllib.request.Request(f, headers={"Range": "bytes=0-1"})
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"     range request: {r.status} {r.headers.get('Content-Range', '')}")


def main() -> None:
    target, out = sys.argv[1], Path(sys.argv[2])
    play = "--play" in sys.argv
    url = target if target.startswith("http") else Path(target).resolve().as_uri()
    origin = urlparse(url)
    out.mkdir(parents=True, exist_ok=True)

    def allow(route):
        u = route.request.url
        own = u.startswith("file:") if origin.scheme == "file" else urlparse(u).netloc == origin.netloc
        return route.continue_() if own or u.startswith("data:") else route.abort()

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge") if play else p.chromium.launch()
        shots = (("phone-390", {"width": 390, "height": 844}, 2, True), ("laptop-1366", {"width": 1366, "height": 768}, 1, False))
        for name, viewport, scale, mobile in shots:
            ctx = browser.new_context(viewport=viewport, device_scale_factor=scale, is_mobile=mobile, has_touch=mobile)
            page = ctx.new_page()
            page.route("**/*", allow)
            response = page.goto(url, wait_until="load")
            page.evaluate("document.fonts.ready")
            info = page.evaluate(
                """() => ({overflow: document.documentElement.scrollWidth - innerWidth,
                           height: document.documentElement.scrollHeight,
                           fonts: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight)})"""
            )
            page.screenshot(path=str(out / f"{name}.png"), full_page=True)
            status = response.status if response and origin.scheme != "file" else "file"
            print(f"{name}: status {status} · sideways overflow {info['overflow']} px · height {info['height']} px · "
                  f"fonts {', '.join(sorted(set(info['fonts'])))}")
            if play and not mobile:
                for film in page.evaluate(PLAY):
                    print("film:", json.dumps(film))
                if origin.scheme.startswith("http"):
                    http_checks(url, page.content())
            ctx.close()
        browser.close()


if __name__ == "__main__":
    main()
