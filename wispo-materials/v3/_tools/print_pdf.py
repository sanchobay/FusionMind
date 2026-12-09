"""Print an HTML file to an A4 PDF with headless Chromium (Playwright) and
save a PNG preview of the printed page.

Usage: python print_pdf.py <page.html> <out.pdf> <preview.png>
Run it with a Python that has Playwright (C:\\Projects\\fm-tools\\venv).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> None:
    page_html = Path(sys.argv[1]).resolve()
    pdf = Path(sys.argv[2]).resolve()
    png = Path(sys.argv[3]).resolve()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        # A4 at 96 dpi is 794 x 1123 CSS px; margins come from @page in the file
        page = browser.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=2)
        page.goto(page_html.as_uri())
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        page.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
        # the printable box: 210 - 22 mm wide, 297 - 19 mm high
        box_w = round((210 - 22) / 25.4 * 96)
        box_h = round((297 - 19) / 25.4 * 96)
        page.set_viewport_size({"width": box_w, "height": box_h})
        # bottom edge of the last element: scrollHeight never reports less than the window
        height = page.evaluate("Math.ceil(document.body.lastElementChild.getBoundingClientRect().bottom)")
        fonts = page.evaluate("[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family)")
        page.screenshot(path=str(png), full_page=True)
        browser.close()
    data = pdf.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    print(f"pdf: {pdf.name}, {len(data)} bytes, pages: {pages}")
    print(f"content height: {height} px of {box_h} px available ({height / box_h:.0%})")
    print("web fonts loaded:", ", ".join(sorted(set(fonts))) or "none")


if __name__ == "__main__":
    main()
