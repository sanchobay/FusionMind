"""Automated checks for the A1 HTML mockup (UI_RULES R-01..R-12).

Run with the tools venv (Playwright lives outside the repository lock):

    C:/Projects/fm-tools/venv/Scripts/python.exe dashboard/design/tools/check_mockup.py

Static checks read the files; browser checks open every page from file:// with
all non-file requests aborted. Prints a report, writes
screenshots/checks.json, and exits 1 if any check fails.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from build_mockup import PAGES, STATUS_LINE, SUBTITLE, TITLE
from playwright.sync_api import sync_playwright
from shoot import chromium_path

DESIGN = Path(__file__).resolve().parent.parent
MOCKUP = DESIGN / "mockup"
TOKENS = json.loads((DESIGN / "tokens.json").read_text(encoding="utf-8"))

HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
FUNC_COLOR = re.compile(r"\b(rgba?|hsla?)\(")
PX = re.compile(r"(?<![\w.-])\d+(\.\d+)?px\b")
EXTERNAL = re.compile(r"(https?:)?//[a-z0-9.-]+\.[a-z]{2,}", re.IGNORECASE)
# Forbidden wording (TRD 9.2, ADR-004, T-UI-04). "first" is checked as a claim
# word; the technical term "first-order" is allowed.
FORBIDDEN = [
    r"\bAI\b",
    r"AI-powered",
    r"AI controller",
    r"fusion engine simulator",
    r"\bvalidated?\b",
    r"machine learning",
    r"\bneural\b",
    r"\bbreakthrough\b",
    r"\bfirst\b(?!-order)",
    r"\blearns?\b",
    r"\brealistic\b",
    r"flight-ready",
    r"\brocket\b",
    r"\bspacecraft\b",
    r"\bsatellite\b",
    r"\bthrust\b",
    r"\bIsp\b",
]
# Emoji and pictographs are banned outright (rockets, satellites, flames ...).
EMOJI = re.compile(
    "[\U0001f300-\U0001faff\u2600-\u27bf\u2b00-\u2bff\U0001f000-\U0001f2ff]"
)
# Text with digits that is not data: document and test references.
NOT_DATA = [
    r"§\s?\d+(\.\d+)*",
    r"\bADR-\d+\b",
    r"\b(?:FR|NFR)-[A-Z0-9]+(?:-\d+)?\b",
    r"\bT-[A-Z]+-\d+\b",
    r"\bG[0-4]b?(?:-[EI])?\b",
    r"\bM[1-7](?:[–-]M[1-7])?\b",
    r"tier1-v1",
    r"\bTier [12]\b",
    r"\bV0\.1\b",
    r"\bsha256\b|SHA-256",
    r"\b95\s?%",
    r"\bE-[PSAX]\b",
    r"\bB[12]\b",
]


def wcag(a: str, b: str) -> float:
    def lum(h: str) -> float:
        c = [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def token_colour(name: str) -> str:
    return TOKENS["color"].get(name) or TOKENS["series"][name]


def static_checks() -> dict:
    res: dict = {}
    files = sorted(MOCKUP.glob("*.html")) + [MOCKUP / "components.css"]
    files += sorted((DESIGN / "tools").glob("*.py"))
    hex_hits = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        for m in HEX.finditer(text):
            hex_hits.append(f"{f.name}: {m.group()}")
        for m in FUNC_COLOR.finditer(text):
            if f.name != "check_mockup.py":
                hex_hits.append(f"{f.name}: {m.group()}")
    res["hex_only_in_token_files"] = {"ok": not hex_hits, "hits": hex_hits}

    css = (MOCKUP / "components.css").read_text(encoding="utf-8")
    px_hits = [
        f"line {i}: {line.strip()[:70]}"
        for i, line in enumerate(css.splitlines(), 1)
        if PX.search(line) and "@media" not in line
    ]
    res["no_px_outside_tokens"] = {"ok": not px_hits, "hits": px_hits}

    style_hits, ext_hits = [], []
    for f in sorted(MOCKUP.glob("*.html")):
        text = f.read_text(encoding="utf-8")
        for m in re.finditer(r'style="([^"]*)"', text):
            if not re.fullmatch(r"--pos:\d+%", m.group(1)):
                style_hits.append(f"{f.name}: {m.group(1)}")
        for m in EXTERNAL.finditer(text):
            ext_hits.append(f"{f.name}: {m.group()}")
    for m in EXTERNAL.finditer(
        css + (DESIGN / "tokens.css").read_text(encoding="utf-8")
    ):
        ext_hits.append(f"css: {m.group()}")
    res["inline_style_only_pos"] = {"ok": not style_hits, "hits": style_hits}
    res["no_external_urls_in_files"] = {"ok": not ext_hits, "hits": ext_hits}

    missing = [
        u
        for u in re.findall(
            r'url\("([^"]+)"\)', (DESIGN / "tokens.css").read_text(encoding="utf-8")
        )
        if not (DESIGN / u).exists()
    ]
    res["font_files_present"] = {"ok": not missing, "hits": missing}

    contrast = []
    limits = {"text_min_7": 7.0, "text_min_4_5": 4.5, "ui_min_3": 3.0}
    ok = True
    for group, limit in limits.items():
        for fg, bg in TOKENS["contrast_requirements"][group]:
            r = wcag(token_colour(fg), token_colour(bg))
            contrast.append(f"{fg} on {bg}: {r:.2f} (min {limit})")
            ok = ok and r >= limit
    res["contrast_tokens"] = {"ok": ok, "pairs": contrast}
    return res


JS_PAGE = r"""
([notData, scale, lines, fontScale, colours]) => {
  const out = {};
  const hdr = document.querySelector('[data-fm="page_header"]');
  out.title = hdr ? hdr.querySelector('[data-title]')?.textContent.trim() : null;
  out.subtitle = hdr?.querySelector('[data-fm="subtitle"]')?.textContent.trim() ?? null;
  out.status = hdr?.querySelector('[data-fm="status_line"] span:last-child')
      ?.textContent.replace(/\s+/g, ' ').trim() ?? null;
  // visible text without the registered title
  const clone = document.body.cloneNode(true);
  clone.querySelectorAll('[data-title="registered"], svg title, svg desc')
      .forEach(e => e.remove());
  out.text = clone.textContent.replace(/\s+/g, ' ');
  // digits outside a MOCK-marked block
  const re = new RegExp(notData.join('|'), 'g');
  const bad = [];
  const walker = document.createTreeWalker(document.querySelector('main'),
      NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const el = node.parentElement;
    if (el.closest('title, desc, [data-fm="page_header"], [data-fm="mock_ribbon"], code')) continue;
    const t = node.textContent.replace(re, '');
    if (/\d/.test(t) && !el.closest('[data-mock], [data-nodata]')) bad.push(node.textContent.trim().slice(0, 60));
  }
  out.unmarked_numbers = bad;
  // every chart and KPI sits under a header that carries a badge
  const orphan = [];
  document.querySelectorAll('svg.chart:not(.diagram), [data-fm="kpi"], [data-fm="table"]').forEach(el => {
    // documentation tables without data numbers need no source badge
    if (el.matches('[data-fm="table"]') && !el.querySelector('.num')) return;
    const box = el.closest('.card, [data-fm="kpi_row"]');
    const hasBadge = box && box.querySelector(':scope > .card-hd .badge, :scope > .card-hd .mock');
    if (!hasBadge) orphan.push(el.getAttribute('data-fm') + ': ' + (el.textContent || '').trim().slice(0, 40));
  });
  out.unbadged = orphan;
  // computed styles on the scale
  const allowedSpace = new Set([0, ...scale, ...lines, ...scale.map(v => -v), ...lines.map(v => -v)]);
  const allowedFont = new Set(fontScale);
  const allowedColour = new Set(colours);
  const off = [];
  const px = v => parseFloat(v);
  document.querySelectorAll('body *').forEach(el => {
    if (el.closest('svg')) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none') return;
    // auto margins (centred content column, sidebar footer pushed down) are layout, not spacing
    const autoMargin = el.matches('.block, .sb-foot');
    for (const p of ['paddingTop','paddingRight','paddingBottom','paddingLeft',
                     'marginTop','marginRight','marginBottom','marginLeft']) {
      const v = cs[p];
      if (autoMargin && p.startsWith('margin')) continue;
      if (v.endsWith('px') && !allowedSpace.has(px(v))) off.push(`${el.className || el.tagName} ${p}=${v}`);
    }
    for (const p of ['rowGap','columnGap']) {
      const v = cs[p];
      if (v.endsWith('px') && !allowedSpace.has(px(v))) off.push(`${el.className || el.tagName} ${p}=${v}`);
    }
    if (!allowedFont.has(px(cs.fontSize))) off.push(`${el.className || el.tagName} font-size=${cs.fontSize}`);
    for (const p of ['color','backgroundColor','borderTopColor']) {
      const v = cs[p];
      if (v === 'rgba(0, 0, 0, 0)') continue;
      if (!allowedColour.has(v)) off.push(`${el.className || el.tagName} ${p}=${v}`);
    }
  });
  out.off_scale = [...new Set(off)];
  out.body_font = px(getComputedStyle(document.body).fontSize);
  out.scroll_w = document.documentElement.scrollWidth;
  out.inner_w = window.innerWidth;
  out.fonts = ['16px "Inter"', '600 16px "Inter"', '16px "JetBrains Mono"']
      .map(f => document.fonts.check(f));
  out.fonts_loaded = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight);
  return out;
}
"""


def rgb(hexv: str) -> str:
    r, g, b = (int(hexv[i : i + 2], 16) for i in (1, 3, 5))
    return f"rgb({r}, {g}, {b})"


def browser_checks() -> dict:
    scale = list(TOKENS["space"].values())
    lines = list(TOKENS["line"].values())
    fonts = list(TOKENS["font_size"].values())
    colours = [rgb(v) for v in TOKENS["color"].values() if len(v) == 7]
    colours += [rgb(v) for v in TOKENS["series"].values()]
    results: dict = {"pages": {}, "blocked": []}
    targets = [p[0] for p in PAGES]
    targets = [t for t in targets if t != "results"] + [
        "results#no-results",
        "results#infra-only",
        "results#evidence",
        "results#invalid",
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chromium_path())
        for w, h in [(1920, 1080), (1366, 768), (1024, 768)]:
            ctx = browser.new_context(viewport={"width": w, "height": h})
            ctx.route(
                "**/*",
                lambda route: (
                    route.continue_()
                    if route.request.url.startswith("file:")
                    else (results["blocked"].append(route.request.url), route.abort())
                ),
            )
            page = ctx.new_page()
            for t in targets:
                base, _, state = t.partition("#")
                page.goto("about:blank")
                page.goto(
                    (MOCKUP / f"{base}.html").as_uri() + (f"#{state}" if state else "")
                )
                page.evaluate("document.fonts.ready")
                r = page.evaluate(JS_PAGE, [NOT_DATA, scale, lines, fonts, colours])
                results["pages"].setdefault(t, {})[f"{w}x{h}"] = r
            ctx.close()
        browser.close()
    return results


def summarise(static: dict, br: dict) -> tuple[list[str], bool]:
    lines, all_ok = [], True

    def line(name: str, ok: bool, detail: str = "") -> None:
        nonlocal all_ok
        all_ok = all_ok and ok
        lines.append(
            f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" - {detail}" if detail else "")
        )

    for k, v in static.items():
        hits = v.get("hits", [])
        line(k, v["ok"], "; ".join(hits[:5]) if hits else "")
    line(
        "no external requests (all pages, 3 sizes)",
        not br["blocked"],
        f"{len(br['blocked'])} blocked",
    )
    banner, terms, unmarked, unbadged, offs, fonts, scroll, body = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    for page, sizes in br["pages"].items():
        for size, r in sizes.items():
            if (r["title"], r["subtitle"], r["status"]) != (
                TITLE,
                SUBTITLE,
                STATUS_LINE,
            ):
                banner.append(f"{page}@{size}")
            for pat in FORBIDDEN:
                # "AI" is matched case-sensitively ("ai" occurs inside words).
                m = re.search(pat, r["text"], 0 if "AI" in pat else re.IGNORECASE)
                if m:
                    terms.append(f"{page}: '{m.group()}'")
            if EMOJI.search(r["text"]):
                terms.append(f"{page}: emoji")
            if size == "1920x1080":
                unmarked += [f"{page}: {x}" for x in r["unmarked_numbers"]]
                unbadged += [f"{page}: {x}" for x in r["unbadged"]]
                offs += [f"{page}: {x}" for x in r["off_scale"]]
            if not all(r["fonts"]):
                fonts.append(f"{page}@{size}")
            if r["scroll_w"] > r["inner_w"]:
                scroll.append(f"{page}@{size} ({r['scroll_w']}>{r['inner_w']})")
            min_body = 16 if size == "1920x1080" else 15
            if size != "1024x768" and r["body_font"] < min_body:
                body.append(f"{page}@{size}={r['body_font']}")
    line(
        "claims banner: exact title + subtitle + status line on every page",
        not banner,
        ", ".join(sorted(set(banner))[:6]),
    )
    line(
        "no forbidden words or emoji (title exempt with banner)",
        not terms,
        ", ".join(sorted(set(terms))[:8]),
    )
    line(
        "every number sits in a MOCK-marked block",
        not unmarked,
        "; ".join(unmarked[:8]),
    )
    line(
        "every chart/KPI/table has a badge or MOCK tag in its header",
        not unbadged,
        "; ".join(unbadged[:6]),
    )
    line(
        "computed spacing, font sizes and colours on the token scale",
        not offs,
        "; ".join(sorted(set(offs))[:10]),
    )
    line(
        "bundled fonts loaded (Inter 400/600, JetBrains Mono)",
        not fonts,
        ", ".join(fonts),
    )
    line("no horizontal scroll at 1920, 1366 and 1024", not scroll, ", ".join(scroll))
    line("body text >= 16 px at 1920 and >= 15 px at 1366", not body, ", ".join(body))
    pairs = static["contrast_tokens"]["pairs"]
    lines.append("      contrast: " + " | ".join(pairs))
    return lines, all_ok


def main() -> int:
    static = static_checks()
    br = browser_checks()
    lines, ok = summarise(static, br)
    report = "\n".join(lines)
    print(report)
    slim = {
        "ok": ok,
        "report": lines,
        "pages_checked": list(br["pages"]),
        "fonts_loaded_example": br["pages"]["index"]["1920x1080"]["fonts_loaded"],
    }
    (DESIGN / "screenshots" / "checks.json").write_text(
        json.dumps(slim, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
