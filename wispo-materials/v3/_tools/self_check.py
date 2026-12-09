"""Self-check of version 2 before it is marked done. Reads only, prints a report.

What it looks at:
  1. version 1 is untouched (hashes against _tools/v1-hashes-before.txt, and the
     scratch venv against the numbers noted before the work started);
  2. the words that the jury reads or hears: the deck itself (slides and notes),
     both speeches, the handout, the changed answers, the lines for the films and
     the reference answers of the drill;
  3. in those words: the project's banned wording, internal codes, a count of
     matched pairs, every number, every open slot;
  4. word counts of the spoken lines;
  5. what the films show on screen (the pages' own text, not ours).

A hit is not always an error: a juror's trap question may hold a banned word and
the answer may refuse it. Every hit is printed with its surroundings to be read.

Usage: python self_check.py <v2 folder> [report file]
"""
from __future__ import annotations

import hashlib
import html
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path

WPM = 130
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
TITLE = ("FusionMind: AI-Driven Optimization and Intelligent Control of Fusion "
         "Propulsion Systems for Deep Space Exploration")
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."
VENV_BEFORE = {"files": 3329, "bytes": 66374346, "newest": "2026-12-08T00:23:14", "pycache": 155}

# docs/TRD.md:394-401 (the table of statements that must not be made)
TRD_BANNED = {
    "AI-powered": r"AI[- ]powered",
    "AI controller": r"AI controller",
    "machine learning": r"machine learning",
    "neural network": r"neural network",
    "the AI learns": r"the AI learns",
    "validated": r"\bvalidat\w*",
    "realistic": r"\brealistic\w*",
    "flight-ready": r"flight[- ]ready",
    "breakthrough": r"breakthrough",
    "first": r"\bfirst\b",
    "fusion engine simulator": r"fusion engine simulator",
    "control a real fusion device": r"control a real fusion",
}
# rules of the kit itself (BRIEF.md, SANZHAR-BRIEF-RU.md)
KIT_BANNED = {
    "thrust": r"\bthrust\b",
    "Mars": r"\bMars\b",
    "pre-registered": r"pre-?registered",
    "tamper-evident / tamper-proof": r"tamper[- ](evident|proof)",
    "first-order": r"first-order",
    "gate or milestone code": r"\b(G[0-4][a-z]?(-[EI])?|M[1-7](-[EI])?)\b",
    "document or test code": r"\b(TRD|ADR(-\d+)?|BRD|T-[A-Z]{2,4}-\d+|Tier [12])\b",
    "held-out": r"held-out",
    "CEM": r"\bCEM\b",
    "exclamation mark": r"!",
}
TO_READ = {
    "AI / intelligent / optimization outside the title": r"\bAI\b|\bintelligen\w*|\boptimi[sz]\w*",
    "simulate": r"\bsimulat\w*",
    "pairs": r"\bpairs?\b|3/3|\bthree (paired|synthetic|repeated|runs)",
    "better / won / wins / beat": r"\b(better|best|won|wins?|winner|beats?|faster|outperform\w*|improv\w*)\b",
    "prove / guarantee": r"\b(proves?|proved|proof|guarantee\w*|novel|unique)\b",
}
NUMBER = re.compile(r"\d+(?:[.,:/]\d+)*")
SLOT = re.compile(r"\[[^\]\n]{1,60}\]")


def squash(text: str) -> str:
    return " ".join(text.split())


def words(text: str) -> int:
    return len(WORD.findall(text))


# ---------------------------------------------------------------- version 1
def check_v1(v2: Path) -> int:
    kit = v2.parent
    venv = kit / "scratch" / "venv"
    before: dict[str, str] = {}
    for line in (v2 / "_tools" / "v1-hashes-before.txt").read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            digest, rel = line.split("  ", 1)
            before[rel.strip()] = digest.strip().upper()
    now: dict[str, str] = {}
    for path in kit.rglob("*"):
        if not path.is_file() or v2 in path.parents or venv in path.parents:
            continue
        rel = str(path.relative_to(kit))
        now[rel] = hashlib.sha256(path.read_bytes()).hexdigest().upper()
    changed = sorted(r for r in before if r in now and now[r] != before[r])
    missing = sorted(r for r in before if r not in now)
    new = sorted(r for r in now if r not in before)
    print(f"files of version 1: {len(before)} before, {len(now)} now; "
          f"changed {len(changed)}, missing {len(missing)}, new {len(new)}")
    for label, items in (("CHANGED", changed), ("MISSING", missing), ("NEW", new)):
        for rel in items:
            print(f"   {label}  {rel}")
    files = [p for p in venv.rglob("*") if p.is_file()]
    state = {
        "files": len(files),
        "bytes": sum(p.stat().st_size for p in files),
        "newest": datetime.fromtimestamp(max(p.stat().st_mtime for p in files)).strftime("%Y-%m-%dT%H:%M:%S"),
        "pycache": sum(1 for p in venv.rglob("__pycache__") if p.is_dir()),
    }
    same = state == VENV_BEFORE
    print(f"scratch venv of version 1: {state}")
    print(f"   same as before the work: {same}")
    return len(changed) + len(missing) + len(new) + (0 if same else 1)


# ---------------------------------------------------------------- the texts
def paragraphs(xml: str) -> list[str]:
    out = []
    for body in re.findall(r"<a:p\b[^>]*>(.*?)</a:p>", xml, flags=re.S):
        text = html.unescape("".join(re.findall(r"<a:t>(.*?)</a:t>", body, flags=re.S))).strip()
        if text:
            out.append(text)
    return out


def deck_texts(pptx: Path) -> tuple[dict[int, list[str]], dict[int, list[str]]]:
    slides: dict[int, list[str]] = {}
    notes: dict[int, list[str]] = {}
    with zipfile.ZipFile(pptx) as z:
        names = z.namelist()
        for name in names:
            m = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", name)
            if m:
                slides[int(m.group(1))] = paragraphs(z.read(name).decode("utf-8"))
        for name in names:
            m = re.fullmatch(r"ppt/notesSlides/notesSlide(\d+)\.xml", name)
            if not m:
                continue
            rels = z.read(f"ppt/notesSlides/_rels/notesSlide{m.group(1)}.xml.rels").decode("utf-8")
            target = re.search(r"slides/slide(\d+)\.xml", rels)
            if target:
                notes[int(target.group(1))] = paragraphs(z.read(name).decode("utf-8"))
    return slides, notes


def quoted(path: Path) -> list[tuple[str, str]]:
    """Spoken lines of a Markdown file: those that start with '>'."""
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith(">"):
            out.append((f"{path.name}:{n}", line[1:].strip()))
    return out


def html_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<(style|script)\b.*?</\1>", " ", text, flags=re.S)
    text = re.sub(r"</(p|div|li|h\d|td|th|tr|section|header|footer|text|figcaption)>", " ¶ ", text)
    text = re.sub(r"<[^>]+>", "", text)
    return squash(html.unescape(text))


def gather(v2: Path) -> dict[str, list[tuple[str, str]]]:
    src: dict[str, list[tuple[str, str]]] = {}
    slides, notes = deck_texts(v2 / "slides" / "FusionMind-WISPO-v2.pptx")
    src["deck: slides"] = [(f"slide {n}", t) for n in sorted(slides) for t in slides[n]]
    src["deck: speaker notes"] = [(f"notes {n}", t) for n in sorted(notes) for t in notes[n]]
    src["speech 1 min"] = quoted(v2 / "speech" / "Speech-1min.md")
    src["speech 3 min"] = quoted(v2 / "speech" / "Speech-3min.md")
    src["handout"] = [("handout.html", html_text(v2 / "_tools" / "build" / "handout.html"))]
    qa = v2 / "qa" / "QA-additions.md"
    rows = []
    for n, line in enumerate(qa.read_text(encoding="utf-8").splitlines(), 1):
        cells = [c.strip() for c in line.split("|")]
        if line.startswith("|") and len(cells) >= 5 and not set(cells[1]) <= set("-: ") and cells[1] != "Вопрос" \
                and not re.fullmatch(r"[A-Z0-9, ]+", cells[2] or "x"):
            rows.append((f"{qa.name}:{n} question", cells[1]))
            rows.append((f"{qa.name}:{n} answer", cells[2]))
    src["changed and new answers"] = quoted(qa) + rows
    src["lines for the films"] = quoted(v2 / "video" / "VIDEO-NOTES.md")
    judge = v2 / "drill" / "MOCK-JUDGE-PROMPT.md"
    refs, sheet, on = [], [], False
    for n, line in enumerate(judge.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            on = line.startswith("## Fact sheet")
        elif on and line.strip():
            sheet.append((f"{judge.name}:{n}", line.strip()))
        if "Reference" in line and ":" in line:
            refs.append((f"{judge.name}:{n}", line.split(":", 1)[1].strip()))
    src["drill: reference answers"] = refs
    src["drill: fact sheet"] = sheet
    old_qa = v2.parent / "qa" / "Jury-QA.md"
    src["version 1 answers still in use"] = quoted(old_qa)
    return src


def scan(src: dict[str, list[tuple[str, str]]], patterns: dict[str, str], strip_title: bool) -> int:
    hits = 0
    for name, items in src.items():
        for where, text in items:
            body = text.replace(TITLE, " ").replace(SUBTITLE, " ") if strip_title else text
            for label, pattern in patterns.items():
                for m in re.finditer(pattern, body, flags=re.I if label not in ("Mars", "CEM", "gate or milestone code", "document or test code") else 0):
                    hits += 1
                    a, b = max(0, m.start() - 70), min(len(body), m.end() + 70)
                    print(f"   [{label}] {name} · {where}: …{squash(body[a:b])}…")
    return hits


def main() -> int:
    v2 = Path(sys.argv[1]).resolve()
    problems = 0
    if len(sys.argv) > 2:  # the report goes to a file, in UTF-8 whatever the console is
        sys.stdout = open(sys.argv[2], "w", encoding="utf-8", newline="\n")
    else:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("== 1. Version 1 untouched")
    problems += check_v1(v2)

    src = gather(v2)
    print("\n== 2. Texts that were read")
    for name, items in src.items():
        print(f"   {name}: {len(items)} pieces, {sum(words(t) for _, t in items)} words")

    print("\n== 3. Banned wording of the project (docs/TRD.md:394-401), title and subtitle left out")
    n = scan(src, TRD_BANNED, strip_title=True)
    print(f"   hits: {n}")
    print("\n== 4. Rules of the kit: thrust, Mars, internal codes, strong words, exclamation marks")
    n = scan(src, KIT_BANNED, strip_title=True)
    print(f"   hits: {n}")
    print("\n== 5. To be read by eye: AI and optimization outside the title, simulate, pairs, better, prove")
    n = scan(src, TO_READ, strip_title=True)
    print(f"   hits: {n}")

    print("\n== 6. Every number in those texts")
    for name, items in src.items():
        found: dict[str, int] = {}
        for _, text in items:
            body = text.replace(TITLE, " ").replace(SUBTITLE, " ")
            for m in NUMBER.finditer(body):
                found[m.group(0)] = found.get(m.group(0), 0) + 1
        print(f"   {name}: " + (", ".join(f"{k}×{v}" for k, v in sorted(found.items())) or "none"))

    print("\n== 7. Open slots")
    for name, items in src.items():
        slots = sorted({m.group(0) for _, text in items for m in SLOT.finditer(text)})
        if slots:
            print(f"   {name}: {', '.join(slots)}")

    print("\n== 8. Spoken words")
    for label, rel in (("1 minute", "speech/Speech-1min.md"), ("3 minutes", "speech/Speech-3min.md")):
        total = sum(words(t) for _, t in quoted(v2 / rel))
        seconds = round(total * 60 / WPM)
        print(f"   {label}: {total} words, {seconds // 60}:{seconds % 60:02d} at {WPM} words per minute")
    heading, count = "", 0
    for line in (v2 / "video" / "VIDEO-NOTES.md").read_text(encoding="utf-8").splitlines() + ["**end**"]:
        if line.startswith(("**", "#", "Если спросят")):
            if count:
                print(f"   film line, {heading}: {count} words, {count * 60 / WPM:.1f} s")
            heading, count = squash(line.strip("*# "))[:60], 0
        elif line.startswith(">"):
            count += words(line[1:])

    print("\n== 9. The deck against slides/slide-text.md")
    slides, notes = deck_texts(v2 / "slides" / "FusionMind-WISPO-v2.pptx")
    listed: dict[int, list[str]] = {}
    current = 0
    for line in (v2 / "slides" / "slide-text.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## Slide"):
            current = int(line.split()[-1])
            listed[current] = []
        elif line.startswith("- ") and not line.startswith("- [screenshot"):
            listed[current].append(line[2:].strip())
    for n in sorted(slides):
        on_slide = squash(" ".join(slides[n]))
        absent = [t for t in listed.get(n, []) if squash(t) not in on_slide]
        extra = [t for t in slides[n] if not any(squash(t) in squash(x) or squash(x) in squash(t) for x in listed.get(n, []))]
        note = squash(" ".join(notes.get(n, [])))
        print(f"   slide {n}: {len(slides[n])} texts in the deck, {len(listed.get(n, []))} listed; "
              f"listed but not in the deck: {absent or 'none'}; in the deck only: {extra or 'none'}; notes: {words(note)} words")
        problems += len(absent)
    speech = squash(" ".join(t for _, t in quoted(v2 / "speech" / "Speech-3min.md")))
    all_notes = squash(" ".join(squash(" ".join(notes.get(n, []))) for n in sorted(notes)))
    spoken_missing = [t for _, t in quoted(v2 / "speech" / "Speech-3min.md") if squash(t) not in all_notes]
    print(f"   spoken lines of the 3-minute speech missing from the notes: {len(spoken_missing)}")
    for t in spoken_missing:
        print(f"      {t[:100]}")

    print("\n== 10. What the films show on screen (the pages' own words)")
    screens = v2 / "_tools" / "build" / "video"
    for path in sorted(screens.glob("*-screens.txt")):
        text = path.read_text(encoding="utf-8").replace(TITLE, " ").replace(SUBTITLE, " ")
        found = []
        for label, pattern in {**TRD_BANNED, **KIT_BANNED, "pairs": TO_READ["pairs"], "slot": r"\[[^\]\n]{1,60}\]"}.items():
            flags = re.I if label not in ("Mars", "CEM", "gate or milestone code", "document or test code") else 0
            got = sorted({m.group(0) for m in re.finditer(pattern, text, flags=flags)})
            if got:
                found.append(f"{label}: {', '.join(got)}")
        print(f"   {path.name}: " + ("; ".join(found) or "nothing"))

    print(f"\nproblems counted by the script: {problems} (hits above are read by eye)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
