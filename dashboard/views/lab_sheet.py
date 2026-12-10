"""Drawings on the certificate sheet of step 4 (views/lab_check.py): no colours here.

- the error per case of the two methods, one row of dots each (the cases the method was
  tuned on, when the judge found them, are marked);
- for a fair file, where the difference likely lies against the margin of "no difference";
- a print of the seal (a symmetric pattern from the hash, not a QR code) and a round seal.

Everything is drawn from the visitor's file and the judge's result; nothing is computed
that the judge does not already report, except the middle case of each row of dots.
"""

from __future__ import annotations

import hashlib
import statistics
from html import escape

from fusionmind_judge import check as judge

LEFT, RIGHT = 120, 16  # room for the method names; the plot is between


def strips(text: str, result: judge.CheckResult) -> dict[str, list[tuple[float, bool]]]:
    """Per method: (error, tuned on this case) for each case the file scores it on."""
    try:
        rows = judge.read_rows(text)
    except judge.CsvError:
        return {}
    marked: set[int] = set()
    for rule in result.rules:
        if rule.key != "cases":
            continue
        for f in rule.findings:
            for part in f.lines.removeprefix("rows ").split(", "):
                low, _, high = part.replace("–", "-").partition("-")
                if low.strip().isdigit():
                    marked |= set(range(int(low), int(high or low) + 1))
    out = {}
    for m in result.methods:
        mine = [r for r in rows if r.method == m and r.error is not None]
        scored = [r for r in mine if r.split == judge.CHECK] or mine
        out[m] = [(r.error, r.line in marked) for r in scored]
    return out if all(out.values()) else {}


def strip_svg(
    data: dict[str, list[tuple[float, bool]]], width: int = 640, row: int = 80
) -> str:
    names = list(data)
    values = [e for m in names for e, _ in data[m]]
    lo, hi = min(values), max(values)
    pad = (hi - lo) * 0.06 or 0.5
    lo, hi = lo - pad, hi + pad
    plot = width - LEFT - RIGHT

    def x(v: float) -> float:
        return LEFT + (v - lo) / (hi - lo) * plot

    parts = []
    for k, m in enumerate(names):
        y0 = 8 + k * row
        base = y0 + row - 12
        pts = data[m]
        marked = sum(1 for _, bad in pts if bad)
        note = (
            f'<text class="sh-note" x="0" y="{y0 + row / 2 + 12:.0f}">{marked} tuning cases</text>'
            if marked
            else f'<text class="sh-n" x="0" y="{y0 + row / 2 + 12:.0f}">{len(pts)} cases</text>'
        )
        parts.append(
            f'<text class="sh-m" x="0" y="{y0 + row / 2 - 6:.0f}">{escape(m)}</text>{note}'
            f'<line class="sh-base" x1="{LEFT}" x2="{width - RIGHT}" y1="{base}" y2="{base}"/>'
        )
        for j, (e, bad) in enumerate(pts):
            jitter = int(hashlib.md5(f"{m}{j}".encode()).hexdigest()[:4], 16) / 65535
            cy = y0 + 6 + jitter * (row - 24)
            cls = "sh-dot is-marked" if bad else "sh-dot"
            parts.append(
                f'<circle class="{cls}" cx="{x(e):.1f}" cy="{cy:.1f}" r="{3.2 if bad else 2.6}"/>'
            )
        mid = statistics.median(e for e, _ in pts)
        parts.append(
            f'<line class="sh-mid" x1="{x(mid):.1f}" x2="{x(mid):.1f}" y1="{y0}" y2="{base}"/>'
        )
    bottom = 8 + len(names) * row
    step = 0.5 if hi - lo < 4 else 1.0
    t = (int(lo / step) + 1) * step
    while t <= hi:
        parts.append(
            f'<text class="sh-t" x="{x(t):.1f}" y="{bottom + 6}" text-anchor="middle">{t:g}</text>'
        )
        t += step
    return (
        f'<svg class="sh-chart" viewBox="0 0 {width} {bottom + 14}" role="img" '
        f'aria-label="Error per case of {escape(" and ".join(names))}; lower is better">{"".join(parts)}</svg>'
    )


def diff_svg(outcome: judge.Outcome, a: str, b: str, width: int = 640) -> str:
    """Where the difference (a minus b) likely lies, against the band that counts as none."""
    if not isinstance(outcome.median, float) or not outcome.interval:
        return ""
    low, high = outcome.interval
    margin = outcome.margin
    span = max(margin * 1.6, abs(low) * 1.1, abs(high) * 1.1)
    plot = width - LEFT - RIGHT

    def x(v: float) -> float:
        return LEFT + (v + span) / (2 * span) * plot

    return (
        f'<svg class="sh-diff" viewBox="0 0 {width} 46" role="img" aria-label="{escape(a)} minus {escape(b)}: '
        f'likely between {low:+.3f} and {high:+.3f}; within {margin:g} counts as no difference">'
        '<text class="sh-m" x="0" y="21">Difference</text>'
        f'<rect class="sh-band" x="{x(-margin):.1f}" y="6" width="{x(margin) - x(-margin):.1f}" height="20"/>'
        f'<line class="sh-zero" x1="{x(0):.1f}" x2="{x(0):.1f}" y1="2" y2="30"/>'
        f'<rect class="sh-ci" x="{x(low):.1f}" y="12" width="{max(x(high) - x(low), 2):.1f}" height="8"/>'
        f'<circle class="sh-ci-mid" cx="{x(outcome.median):.1f}" cy="16" r="4"/>'
        f'<text class="sh-t" x="{x(-margin):.1f}" y="44" text-anchor="middle">{-margin:g}</text>'
        f'<text class="sh-t" x="{x(0):.1f}" y="44" text-anchor="middle">0</text>'
        f'<text class="sh-t" x="{x(margin):.1f}" y="44" text-anchor="middle">+{margin:g}</text>'
        "</svg>"
    )


def print_svg(seal: str, n: int = 11) -> str:
    """A symmetric pattern from the hash: the same seal always gives the same print. Not a QR code."""
    bits = bin(int(seal, 16))[2:].zfill(256)
    half = (n + 1) // 2
    cells = [
        f'<rect x="{cc}" y="{r}" width="1" height="1"/>'
        for r in range(n)
        for c in range(half)
        if bits[(r * half + c) % 256] == "1"
        for cc in sorted({c, n - 1 - c})
    ]
    return (
        f'<svg class="sh-print" viewBox="-1 -1 {n + 2} {n + 2}" role="img" '
        f'aria-label="Print of the seal">{"".join(cells)}</svg>'
    )


def seal_svg(seal: str, word: str) -> str:
    """A round seal: the judge's name and the start of the hash around the verdict word."""
    ring = f"FUSIONMIND JUDGE • {seal[:24].upper()} • "
    pid = f"sh-ring-{seal[:8]}"
    return (
        f'<svg class="sh-seal" viewBox="0 0 160 160" role="img" aria-label="Seal: {escape(word)}">'
        f'<defs><path id="{pid}" d="M80,80 m-62,0 a62,62 0 1,1 124,0 a62,62 0 1,1 -124,0"/></defs>'
        '<circle class="sh-seal-o" cx="80" cy="80" r="76"/><circle class="sh-seal-i" cx="80" cy="80" r="50"/>'
        f'<text class="sh-seal-ring"><textPath href="#{pid}" textLength="388">{escape(ring)}</textPath></text>'
        f'<text class="sh-seal-word" x="80" y="88" text-anchor="middle">{escape(word)}</text></svg>'
    )
