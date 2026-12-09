"""Print the handout HTML to an A4 PDF with headless Chromium (Playwright) and
save a PNG of the whole page, margins included.

Usage: python print_handout.py <page.html> <out.pdf> <preview.png>
Run it with a Python that has Playwright (C:\\Projects\\fm-tools\\venv).

The body of the page is 188 mm wide in both modes, so the lines break the same
way on paper and in the picture. Nothing is fetched: every request that is not
the file itself or a data: font is blocked.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

MM = 96 / 25.4  # CSS px per millimetre


def main() -> None:
    page_html = Path(sys.argv[1]).resolve()
    pdf = Path(sys.argv[2]).resolve()
    png = Path(sys.argv[3]).resolve()
    pdf.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=2)
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:")) else r.abort())
        page.goto(page_html.as_uri())
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        page.pdf(path=str(pdf), format="A4", print_background=True, prefer_css_page_size=True)
        page.evaluate("document.documentElement.classList.add('preview')")
        info = page.evaluate(
            """() => {
              const body = document.body.getBoundingClientRect();
              const kids = [...document.body.children].filter(e => !e.classList.contains('grow'));
              let used = 0;
              for (const e of kids) {
                const cs = getComputedStyle(e);
                used += e.getBoundingClientRect().height + parseFloat(cs.marginTop) + parseFloat(cs.marginBottom);
              }
              const wide = [];
              for (const e of document.querySelectorAll('body *')) {
                if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') continue;
                const name = e.tagName.toLowerCase() + '.' + (e.getAttribute('class') || '');
                const r = e.getBoundingClientRect();
                if (r.right > body.right + 0.6 || r.left < body.left - 0.6) wide.push(name);
                if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline')
                  wide.push('clipped ' + name);
              }
              const fonts = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight);
              // the smallest text on the page in pt; text inside the drawing is scaled with it
              let minPt = 99, minName = '';
              for (const e of document.querySelectorAll('body *')) {
                if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
                let px = parseFloat(getComputedStyle(e).fontSize);
                const svg = e.closest('svg');
                if (svg && svg.viewBox.baseVal && svg.viewBox.baseVal.width)
                  px *= svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
                if (px * 0.75 < minPt) {
                  minPt = px * 0.75;
                  minName = e.tagName.toLowerCase() + ' "' + e.textContent.trim().slice(0, 28) + '"';
                }
              }
              return {bodyH: body.height, used, wide, fonts, minPt, minName,
                      spare: document.querySelector('.grow').getBoundingClientRect().height};
            }"""
        )
        page.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": 794, "height": 1123})
        browser.close()
    data = pdf.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    print(f"pdf: {pdf.name}, {len(data)} bytes, pages: {pages}")
    print(f"content: {info['used'] / MM:.1f} mm used of {info['bodyH'] / MM:.1f} mm; spare {info['spare'] / MM:.1f} mm")
    print("outside the page or clipped:", ", ".join(info["wide"]) or "nothing")
    print("web fonts loaded:", ", ".join(sorted(set(info["fonts"]))) or "none")
    print(f"smallest text: {info['minPt']:.1f} pt, {info['minName']}")
    if info["minPt"] < 8.95:
        print("SMALL TEXT: something on the page is below 9 pt")


if __name__ == "__main__":
    main()
