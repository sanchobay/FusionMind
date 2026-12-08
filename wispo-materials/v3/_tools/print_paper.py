"""Print the paper's HTML file to an A4 PDF with headless Chromium (Playwright).

Usage: python -I -B print_paper.py <paper.html> <out.pdf>
Run it with a Python that has Playwright (the kit uses C:/Projects/fm-tools/venv).
A browser run is a heavy job on this PC: take the kit's lock before it and release it after.

Nothing is fetched: every request that is not the file itself (file:) or an embedded font or
picture (data:) is blocked, and the count of blocked requests is printed. The page size, the
margins, the page numbers and the running footer come from the CSS of the HTML file.

Before printing, the page is laid out at the width of the printed text column and every element
is checked: anything wider than the column, or clipped, is listed.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

MM = 96 / 25.4  # CSS pixels per millimetre
COLUMN_MM = 178  # A4 width (210 mm) minus the left and right margins (16 mm each) set in the HTML file

CHECK = """() => {
  const limit = document.documentElement.clientWidth + 0.75;
  const wide = [];
  for (const e of document.querySelectorAll('body *')) {
    if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') continue;
    if (e.closest('.math')) continue;
    const name = e.tagName.toLowerCase() + (e.className && e.className.baseVal === undefined && e.className ? '.' + e.className : '');
    const r = e.getBoundingClientRect();
    if (r.right > limit || r.left < -0.75) wide.push(name + ' (' + Math.round(r.right) + ' px)');
  }
  const svgText = [];
  for (const svg of document.querySelectorAll('svg')) {
    const box = svg.getBoundingClientRect();
    for (const t of svg.querySelectorAll('text')) {
      const r = t.getBoundingClientRect();
      if (r.right > box.right + 1 || r.left < box.left - 1 || r.bottom > box.bottom + 1 || r.top < box.top - 1)
        svgText.push((t.textContent || '').slice(0, 40));
    }
  }
  const fonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight);
  return {wide, svgText, fonts, figures: document.querySelectorAll('figure.fig svg').length,
          tables: document.querySelectorAll('table').length};
}"""


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    page_html = Path(sys.argv[1]).resolve()
    pdf = Path(sys.argv[2]).resolve()
    pdf.parent.mkdir(parents=True, exist_ok=True)
    blocked: list[str] = []

    def route(r) -> None:
        if r.request.url.startswith(("file:", "data:")):
            r.continue_()
        else:
            blocked.append(r.request.url[:80])
            r.abort()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": round(COLUMN_MM * MM), "height": 1000})
            page.route("**/*", route)
            page.goto(page_html.as_uri())
            page.emulate_media(media="print")
            page.evaluate("document.fonts.ready")
            info = page.evaluate(CHECK)
            page.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
        finally:
            browser.close()
    data = pdf.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    print(f"pdf: {pdf.name}, {len(data)} bytes, pages: {pages}")
    print(f"figures: {info['figures']}, tables: {info['tables']}")
    print("wider than the text column:", "; ".join(info["wide"]) or "nothing")
    print("figure labels outside their picture:", "; ".join(info["svgText"]) or "nothing")
    print("web fonts loaded:", ", ".join(sorted(set(info["fonts"]))) or "none")
    print(f"requests blocked: {len(blocked)}" + (" " + "; ".join(blocked) if blocked else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
