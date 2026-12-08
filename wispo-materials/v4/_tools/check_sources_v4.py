"""Check the sources of kit v4 (read-only on every source).

1. In slides/slide-sources.md: every `File.md:N` followed by words in “quotes” must have those words on line N
   of that file in the science owner's package. References without words must point to an existing line.
2. In handout/Handout-text.md: every `File.md:N` reference must point to an existing line.
3. Every number in the visible text of the slides, the handout and the QR site must be one of the numbers
   listed in slide-sources.md (or a team code, a slide or step number, an equation index, a film length).

Usage: python check_sources_v4.py <v4 folder>
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

# canon b: the science owner's package b of 8 December; the old package only where b says nothing
NEW = Path(r"C:\Projects\FusionMind-presentation\sanzhar-2026-12-08b")
REVIEW = NEW / "big" / "FusionMind-Final-Team-Review"
OLD = Path(
    r"C:\Projects\FusionMind-presentation\sanzhar-2026-12-08\FusionMind-Team-Only-Handoff-2026-12-08"
    r"\WISPO-December-08-baseline"
)
FILES = {
    # package b
    "Manuscript.html": REVIEW / "03-Manuscript" / "source" / "Manuscript.html",
    "Abstract.md": REVIEW / "04-Abstract-250-words" / "source" / "Abstract.md",
    "Proposed-offline-wording.md": REVIEW / "Proposed-offline-wording.md",
    "Verification-report.md": REVIEW / "Verification-report.md",
    "Jury-Q29-Q30-EN-RU.md": REVIEW / "Jury-Q29-Q30-EN-RU.md",
    "AI-use-disclosure.md": REVIEW / "AI-use-disclosure.md",
    "Live-demo-review-checklist.md": REVIEW / "Live-demo-review-checklist.md",
    "TEAM-ROSTER.md": NEW / "small" / "Publication-v3" / "TEAM-ROSTER.md",
    # old package (files that package b does not carry)
    "Manuscript.md": OLD / "01-Jury-materials" / "Manuscript.md",
    "Speaker-notes.md": OLD / "01-Jury-materials" / "Speaker-notes.md",
    "Jury-Q-and-A.md": OLD / "01-Jury-materials" / "Jury-Q-and-A.md",
    "Engineering-evidence.md": OLD / "04-Team-only" / "December-07-Team-review" / "Engineering-evidence.md",
    "G4-I-review.md": OLD / "04-Team-only" / "December-07-Team-review" / "G4-I-review.md",
}
QUOTED = re.compile(r"`([\w.-]+\.(?:md|html)):(\d+)`[^“\n]*?“([^”]+)”")
PLAIN = re.compile(r"\b([\w-]+\.(?:md|html)):(\d+)\b")
# contexts that hold digits but are not facts
NOT_FACTS = re.compile(
    r"KAZ-WISPO-\d{4}-\d{4}|WISPO \d{4}|\w\[k(?:\+1)?\]|\bA4\b|Dec 10|\d+ seconds|\b\d{1,2} / \d{1,2}\b"
)


def squash(text: str) -> str:
    return " ".join(text.split())


def main() -> int:
    v4 = Path(sys.argv[1]).resolve()
    cache: dict[str, list[str]] = {}
    bad = 0

    def lines(name: str) -> list[str] | None:
        if name not in FILES:
            return None
        if name not in cache:
            cache[name] = FILES[name].read_text(encoding="utf-8").split("\n")
        return cache[name]

    sources = (v4 / "slides" / "slide-sources.md").read_text(encoding="utf-8")
    quoted = 0
    for m in QUOTED.finditer(sources):
        name, n, words = m.group(1), int(m.group(2)), m.group(3).replace("\\|", "|")  # pipes escaped in tables
        got = lines(name)
        if got is None or n > len(got):
            bad += 1
            print(f"NO SUCH LINE  {name}:{n}")
            continue
        quoted += 1
        if squash(words) not in squash(got[n - 1]):
            bad += 1
            print(f"NOT FOUND     {name}:{n}\n    wanted: {words}\n    line:   {squash(got[n - 1])[:240]}")
    plain = 0
    for text in (sources, (v4 / "handout" / "Handout-text.md").read_text(encoding="utf-8")):
        for m in PLAIN.finditer(text):
            name, n = m.group(1), int(m.group(2))
            got = lines(name)
            if got is None:
                continue
            plain += 1
            if n > len(got):
                bad += 1
                print(f"NO SUCH LINE  {name}:{n}")
    print(f"references checked: {plain}, with words found on the line: {quoted}")

    # numbers in what the audience sees
    table = sources.split("## Slide by slide")[0]
    allowed = set(re.findall(r"^\| (\d+)\b", table, flags=re.M))
    visible = {
        "slides": "\n".join(x[2:] for x in (v4 / "slides" / "slide-text.md").read_text(encoding="utf-8").splitlines()
                            if x.startswith("- ")),
        "handout": "\n".join(x.split(" | ")[1] for x in (v4 / "handout" / "Handout-text.md").read_text(encoding="utf-8")
                             .split("## Sources")[0].splitlines() if x.startswith("| ") and x.count(" | ") >= 2),
        "site": html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<style>.*?</style>", " ",
                                     (v4 / "qr-site" / "index.html").read_text(encoding="utf-8"), flags=re.S))),
    }
    for where, text in visible.items():
        text = NOT_FACTS.sub(" ", text)
        found = sorted(set(re.findall(r"\b\d+(?:\.\d+)?\b", text)), key=lambda s: float(s))
        extra = [x for x in found if x not in allowed and not (where == "handout" and x in {"1", "2", "3", "4"})]
        print(f"numbers on the {where}: {', '.join(found) or 'none'}")
        if extra:
            bad += 1
            print(f"   NO SOURCE for: {', '.join(extra)}")
    print(f"problems: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
