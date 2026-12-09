"""Wording scan for version 4 of the kit (rules of TASK-WIS14 added to those of version 3).

Reads text files (Markdown, HTML, TXT, PY, TOML) and reports, with file and line:
  1. the project's banned wording (docs/TRD.md:394-401), with the registered title and subtitle left out;
  2. the rules of the kit: internal codes, strong words, exclamation marks, "thrust";
  3. words a person has to read in context (not errors by themselves).

A hit is not always an error: a juror's trap question may hold a banned word, and a list of
"words not to say" holds them on purpose. Every hit is read by a person.

Usage: python scan_words.py [--report FILE] [--only banned] <file or folder> [...]
Exit code: 0 when groups 1 and 2 have no hits, 1 otherwise.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

TITLE = (
    "FusionMind: AI-Driven Optimization and Intelligent Control of Fusion "
    "Propulsion Systems for Deep Space Exploration"
)
SUBTITLE = "A reduced-order, fusion-propulsion-inspired control and optimization study."
SUFFIXES = {".md", ".html", ".htm", ".txt", ".toml", ".tex"}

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
# rules of the kit (TASK-WIS13.md: no internal codes in public materials; BRIEF.md; SANZHAR-BRIEF-RU.md)
KIT_BANNED = {
    "thrust": r"\bthrust\b",
    "tamper-evident / tamper-proof": r"tamper[- ]?(evident|proof)",
    "cannot be cheated": r"cannot be cheated|can't be cheated|impossible to cheat",
    "gate or milestone code": r"\b(G[0-4][a-z]?(-[EI])?|M[1-7](-[EI])?)\b",
    "document or test code": r"\b(TRD|ADR(-\d+)?|BRD|T-[A-Z]{2,4}-\d+|Tier [12]|tier1(-v1)?|C20|E-P)\b",
    "method code": r"\b(B1|B2|C_nom|c_nom|legacy_ffp|pid_fixed)\b",
    "method C as a name": r"\b(method|tuner|search|optimi[sz]er|contrast) C\b|\bC (vs\.?|versus|minus|−) ",
    "held-out": r"held-out",
    "CEM": r"\bCEM\b",
    "MOCK / wording pending": r"\bMOCK\b(?!-JUDGE)|wording pending",  # the drill file MOCK-JUDGE-PROMPT.md is a name, not a tag
    "exclamation mark": r"!(?!\[)(?!-)(?!=)",
    # TASK-WIS14: the team is three people, no result before WISPO, no codes of the package
    "assumption or future-work code": r"\[[SF]\]",
    "C-NN code": r"\bC-\d\d\b",
    "both teammates": r"both teammates|два участника|оба участника",
    "date slot": r"\[date\b",
    "result slot": r"\[(IAE diff|CI low|CI high|margin|n cases|failures [BC]|outcome|unclear reason|date of test)\]",
    "winner / replay": r"\b(winner|replay\w*)\b",
    "protected period": r"protected period",
}
TO_READ = {
    "AI / intelligent outside the title": r"\bAI\b|\bintelligen\w*",
    "simulate": r"\bsimulat\w*",
    "Mars / mission": r"\bMars\b|\bmission\b",
    "pre-registered": r"pre-?regist\w*",
    "better / won / wins / beat": r"\b(better|best|won|wins?|winner|beats?|faster|outperform\w*|improv\w*|superior)\b",
    "prove / guarantee": r"\b(proves?|proved|proof|guarantee\w*|novel|unique)\b",
    "dev split": r"dev split",
    "three paired runs (canon wording of the package, check the number)": r"\bthree (pairs|paired|synthetic)|\b3 pairs\b",
    "slot": r"\[[^\]\n]{1,60}\](?!\()",
}


def clean(line: str) -> str:
    return line.replace(TITLE, " ").replace(SUBTITLE, " ")


def files_of(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    return sorted(p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in SUFFIXES and "_tools" not in p.parts)


def scan(paths: list[Path], table: dict[str, str], flags: int = re.IGNORECASE) -> int:
    total = 0
    for label, pattern in table.items():
        # codes are case-sensitive: "m1" in a word or "first" as a code would only add noise
        rx = re.compile(pattern, 0 if "code" in label or label in ("CEM", "MOCK / wording pending") else flags)
        hits = []
        for path in paths:
            for number, line in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
                for found in rx.finditer(clean(line)):
                    start = max(0, found.start() - 45)
                    hits.append(f"      {path.name}:{number}  ...{clean(line)[start : found.end() + 45].strip()}...")
        if hits:
            total += len(hits)
            print(f"   {label}: {len(hits)}")
            for hit in hits[:12]:
                print(hit)
            if len(hits) > 12:
                print(f"      (and {len(hits) - 12} more)")
    return total


def main(argv: list[str]) -> int:
    args = list(argv)
    only_banned = False
    if "--report" in args:
        i = args.index("--report")
        sys.stdout = open(args[i + 1], "w", encoding="utf-8", newline="\n")  # noqa: SIM115
        del args[i : i + 2]
    else:
        sys.stdout.reconfigure(encoding="utf-8")
    if "--only" in args:
        i = args.index("--only")
        only_banned = args[i + 1] == "banned"
        del args[i : i + 2]
    paths: list[Path] = []
    for arg in args:
        paths += files_of(Path(arg))
    print(f"files: {len(paths)}")
    for path in paths:
        print(f"   {path}")
    print("\n== 1. Banned wording of the project (docs/TRD.md:394-401), title and subtitle left out")
    first = scan(paths, TRD_BANNED)
    print(f"   hits: {first}")
    print("\n== 2. Rules of the kit: internal codes, strong words, exclamation marks, thrust")
    second = scan(paths, KIT_BANNED)
    print(f"   hits: {second}")
    if not only_banned:
        print("\n== 3. To read in context (not errors by themselves)")
        scan(paths, TO_READ)
    print(f"\nbanned hits to look at: {first + second}")
    return 1 if first + second else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
