#!/usr/bin/env python3
"""Pre-print checks for the FusionMind A0 poster. Writes every result into this folder.

    python -P run_checks.py

1. PDF structure: pages, MediaBox, embedded fonts, raster images     -> pdf-structure.txt
2. Words: pdftotext + the brief's banned words and internal codes     -> poster-text.txt, words-check.txt
3. QR: decode the code in the 150 dpi PNG                             -> qr-check.txt
4. 1.5 m view: 600 px and 1/5-scale previews                          -> preview-600px.png, preview-1-5.png
5. Contrast: WCAG 2.x ratios of every colour pair the poster uses     -> contrast.txt
6. Type sizes: computed size of every text run in the rendered page  -> font-sizes.txt
"""
import html
import json
import pathlib
import re
import subprocess
import sys
import zlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
import build as B  # noqa: E402
import poster_final as PF  # noqa: E402
import render  # noqa: E402

PDF = ROOT / "FusionMind-WISPO2026-poster-A0.pdf"
PNG = ROOT / "FusionMind-WISPO2026-poster-A0-150dpi.png"
PDFTOTEXT = r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
QR_URL = "https://fusionmind-wispo.vercel.app"


def write(name, text):
    (HERE / name).write_text(text, encoding="utf-8")
    print(f"--- {name}\n{text}")


# 1 -------------------------------------------------------------------------
def pdf_structure():
    raw = PDF.read_bytes()
    chunks = [raw]
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
        try:
            chunks.append(zlib.decompress(m.group(1)))
        except zlib.error:
            pass
    allb = b"\n".join(chunks)
    pages = len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", allb))
    boxes = sorted(set(x.decode() for x in re.findall(rb"/MediaBox\s*\[\s*([^\]]*?)\s*\]", allb)))
    fonts = sorted(set(x.decode() for x in re.findall(rb"/BaseFont\s*/([^\s/\]>\[]+)", allb)))
    ff = {k: len(re.findall(k.encode() + rb"(?![0-9A-Za-z])", allb)) for k in ("/FontFile", "/FontFile2", "/FontFile3")}
    type3 = len(re.findall(rb"/Subtype\s*/Type3", allb))
    descs = len(re.findall(rb"/Type\s*/FontDescriptor", allb))
    imgs = []
    for m in re.finditer(rb"/Subtype\s*/Image", allb):
        ctx = allb[max(0, m.start() - 600): m.end() + 600]
        w = re.search(rb"/Width\s+(\d+)", ctx)
        h = re.search(rb"/Height\s+(\d+)", ctx)
        imgs.append((int(w.group(1)) if w else None, int(h.group(1)) if h else None))
    w_pt, h_pt = 841 / 25.4 * 72, 1189 / 25.4 * 72
    lines = [f"file: {PDF.name}  ({PDF.stat().st_size} bytes)",
             f"pages: {pages}",
             f"MediaBox: {boxes}   expected A0 = 0 0 {w_pt:.2f} {h_pt:.2f} pt",
             f"font descriptors: {descs}; embedded font programs: {ff}; Type3 fonts: {type3}",
             "fonts (BaseFont):"] + [f"  {f}" for f in fonts] + [
             f"raster images: {len(imgs)} -> {imgs}",
             "expected raster images: 1 (legacy demo screenshot, 1350 x 560 px); everything else is vector"]
    ok = (pages == 1 and len(boxes) == 1
          and all(abs(float(a) - b) < 0.6 for a, b in zip(boxes[0].split(), (0, 0, w_pt, h_pt)))
          and type3 == 0 and ff["/FontFile2"] + ff["/FontFile3"] + ff["/FontFile"] >= descs > 0)
    lines.append("RESULT: " + ("PASS" if ok else "CHECK"))
    write("pdf-structure.txt", "\n".join(lines) + "\n")


# 2 -------------------------------------------------------------------------
BANNED = [r"AI-powered", r"AI controller", r"machine learning", r"neural network", r"\blearn\w*", r"\bvalidat\w*",
          r"\brealistic\w*", r"flight.?ready", r"breakthrough", r"\bfirst\b", r"tamper.?proof", r"\bcheat\w*",
          r"both teammates"]
CODES = [r"\bG0\b", r"\bG1\b", r"\bG2b?\b", r"\bM2\b", r"\bM6-I\b", r"\bG4-I\b", r"\bC-\d+\b", r"\[S\]", r"\[F\]",
         r"\bTRD\b", r"\bADR\b", r"\bDEV\b", r"tier1", r"T-TUN"]
RESTRICTED = [r"\bAI\b", r"intelligen\w*", r"optimi[sz]\w*"]
REVIEW = [r"\bwin\w*", r"\bwon\b", r"outperform\w*", r"\bsuperior\b", r"\bbeats?\b", r"\bbetter\b", r"\bhypothes\w*",
          r"\bthrust\b", r"\bengine\w*", r"\bplasma\b", r"\breactor\b", r"\bnozzle\b", r"\bfusion\b"]


def words():
    out = HERE / "poster-text.txt"
    subprocess.run([PDFTOTEXT, "-enc", "UTF-8", str(PDF), str(out)], check=True)
    txt = out.read_text(encoding="utf-8")
    joined = re.sub(r"(\w)-\n(\w)", r"\1\2", txt)          # undo hyphenation at line ends
    joined = re.sub(r"\s+", " ", joined)
    # pdftotext interleaves the logo-slot labels with the title lines, so each set line is removed on its own
    sub = re.sub(r"\s+", " ", B.SUBTITLE)
    rest = joined
    found_title = sum(1 for line in PF.TITLE_LINES if line in rest)
    found_sub = rest.count(sub)
    for line in PF.TITLE_LINES:
        rest = rest.replace(line, " ", 1)
    rest = rest.replace(sub, " ", 1)

    def hits(pats, text, flags=re.I):
        res = []
        for p in pats:
            for m in re.finditer(p, text, flags):
                res.append((p, text[max(0, m.start() - 45): m.end() + 45]))
        return res

    lines = [f"registered title: {found_title} of {len(PF.TITLE_LINES)} set lines found verbatim; subtitle found verbatim: {found_sub} time(s)",
             "(title and subtitle are exempt: brief lines 49-50 and 127; they were removed once before the search)", ""]
    total = 0
    for name, pats, fl in (("banned words", BANNED, re.I), ("internal codes", CODES, 0),
                           ("AI / intelligent / optimization outside title+subtitle", RESTRICTED, re.I)):
        h = hits(pats, rest, fl)
        total += len(h)
        lines.append(f"{name}: {len(h)} hit(s)")
        lines += [f"   {p!r}: ...{c}..." for p, c in h]
    lines.append("")
    lines.append(f"RESULT (banned + codes + restricted): {total} hit(s) -> " + ("PASS" if total == 0 else "FAIL"))
    lines.append("")
    lines.append("For manual review (allowed only as negations, scope statements or the unfair-ways table):")
    for p, c in hits(REVIEW, rest):
        lines.append(f"   {p!r}: ...{c}...")
    write("words-check.txt", "\n".join(lines) + "\n")


# 3 -------------------------------------------------------------------------
def qr():
    import cv2
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(PNG).convert("L")
    W, H = im.size
    crop = im.crop((int(W * 0.70), int(H * 0.86), W, H))
    det = cv2.QRCodeDetector()
    res = []
    for scale in (1.0, 0.5, 0.25):
        c = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS) if scale != 1 else crop
        val, pts, _ = det.detectAndDecode(np.array(c))
        res.append((scale, val))
    size_mm = 74.0
    code_mm = size_mm * 37 / 45
    lines = [f"PNG {PNG.name}: {W} x {H} px",
             *[f"decode at scale {s}: {v!r}" for s, v in res],
             f"expected: {QR_URL!r}",
             f"printed size: {size_mm:.1f} mm square with the 4-module quiet zone; code itself {code_mm:.1f} mm (37 of 45 modules)",
             f"module size: {size_mm / 45:.2f} mm",
             "RESULT: " + ("PASS" if all(v == QR_URL for _, v in res) and code_mm >= 60 else "CHECK")]
    write("qr-check.txt", "\n".join(lines) + "\n")


# 4 -------------------------------------------------------------------------
def previews():
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(PNG).convert("RGB")
    W, H = im.size
    im.resize((600, round(H * 600 / W)), Image.LANCZOS).save(HERE / "preview-600px.png")
    im.resize((round(W / 5), round(H / 5)), Image.LANCZOS).save(HERE / "preview-1-5.png")
    print("--- previews written: preview-600px.png, preview-1-5.png")


# 5 -------------------------------------------------------------------------
def _lum(hexc):
    hexc = hexc.lstrip("#")
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4  # noqa: E731
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def contrast():
    p = dict(B.LIGHT)
    pairs = [  # (use, fg, bg, minimum: 4.5 normal text, 3.0 large text / graphics)
        ("body text, headings, table text", p["ink"], p["paper"], 4.5),
        ("secondary text, captions, figure labels, affiliations", p["ink2"], p["paper"], 4.5),
        ("separators, placeholder logo text", p["mute"], p["paper"], 4.5),
        ("accent text: main line, section numbers, check numbers, 'Now'", p["accent"], p["paper"], 4.5),
        ("pending text: 'experiments pending', status cells, Figure 3 steps", p["pend"], p["paper"], 4.5),
        ("'Legacy demo · illustrative · not evidence' tag", p["pend"], p["pendFill"], 4.5),
        ("PID box title in Figure 1", p["ink"], p["tint"], 4.5),
        ("PID box text in Figure 1", p["ink2"], p["tint"], 4.5),
        ("QR modules on white", "#000000", "#FFFFFF", 3.0),
        ("graphic: Figure 3 pending circles and dashes", p["pendLine"], p["paper"], 3.0),
        ("graphic: accent bars, CE points, Figure 3 'Now' line", p["accent"], p["paper"], 3.0),
        ("graphic: template separator bars", "#1B1D22", p["paper"], 3.0),
        ("graphic: grey 'later round' points in Figure 2", p["mute"], p["paper"], 3.0),
    ]
    lines = [f"{'use':70} {'fg':8} {'bg':8} ratio  need  result"]
    ok = True
    for use, fg, bg, need in pairs:
        r = ratio(fg, bg)
        ok &= r >= need
        lines.append(f"{use:70} {fg:8} {bg:8} {r:5.2f}  {need:4.1f}  {'AA' if r >= need else 'FAIL'}")
    lines.append("decorative hairlines (#B8BFCA, #D8DCE2) carry no information; WCAG 1.4.11 does not apply to them")
    lines.append("the legacy demo screenshot is an unchanged raster from the team package; its internal labels are not counted")
    lines.append("RESULT: " + ("PASS (WCAG 2.x AA)" if ok else "FAIL"))
    write("contrast.txt", "\n".join(lines) + "\n")


# 6 -------------------------------------------------------------------------
FONT_JS = r"""<script>
(async () => {
  await document.fonts.ready;
  const out = [];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) {
    const t = n.nodeValue.replace(/\s+/g, ' ').trim();
    if (!t) continue;
    const el = n.parentElement;
    if (!el || el.closest('style,script,title')) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    let px = parseFloat(cs.fontSize);
    if (el instanceof SVGElement) { const m = (el.closest('text') || el).getScreenCTM(); px *= Math.hypot(m.a, m.b); }
    const sec = el.closest('[data-m]');
    const cls = (el.closest('[class]') || el).getAttribute('class') || '';
    out.push({pt: Math.round(px * 0.75 * 10) / 10, t: t.slice(0, 48), sec: sec ? sec.dataset.m : (el.closest('header') ? 'header' : 'other'),
              tag: el.tagName.toLowerCase(), cls: cls.slice(0, 24), svg: el instanceof SVGElement});
  }
  document.body.setAttribute('data-fonts', JSON.stringify(out));
})();
</script></body>"""


def font_sizes():
    page = (SRC / "poster.html").read_text(encoding="utf-8")
    tmp = SRC / "_fontaudit.html"
    tmp.write_text(page.replace("</body>", FONT_JS, 1), encoding="utf-8")
    try:
        r = subprocess.run(render._base() + ["--force-device-scale-factor=1", "--dump-dom", render.url("_fontaudit")],
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
    finally:
        tmp.unlink()
    m = re.search(r'data-fonts="([^"]*)"', r.stdout)
    runs = json.loads(html.unescape(m.group(1)))
    groups = {}
    for x in runs:
        key = (x["pt"], x["sec"], "svg" if x["svg"] else x["cls"] or x["tag"])
        g = groups.setdefault(key, [])
        if len(g) < 2:
            g.append(x["t"])
    lines = [f"{len(runs)} text runs; smallest {min(x['pt'] for x in runs)} pt, largest {max(x['pt'] for x in runs)} pt", "",
             f"{'pt':>6}  {'section':8} {'element':26} sample"]
    for (ptv, sec, el), samples in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        lines.append(f"{ptv:6.1f}  {sec:8} {el:26} {' | '.join(samples)}")
    write("font-sizes.txt", "\n".join(lines) + "\n")


if __name__ == "__main__":
    steps = sys.argv[1:] or ["pdf", "words", "qr", "previews", "contrast", "fonts"]
    for s in steps:
        {"pdf": pdf_structure, "words": words, "qr": qr, "previews": previews, "contrast": contrast,
         "fonts": font_sizes}[s]()
