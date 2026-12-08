"""Render the text templates of kit v4: the team data of TEAM.toml goes in place of {{tokens}}.

Usage: python build_texts_v4.py --templates <folder> --out <kit folder>

Each template goes to its place in the kit (speech/, qa/, demo/, drill/). The spoken lines of the two
speeches (lines that start with "> ") are counted, with the time at 130 words per minute.
An unknown {{token}} stops the build. Bracketed values such as [role] are visible placeholders:
they are listed, not an error, until the team fills TEAM.toml.
Tokens: team_name, team_id, country, event, names, qr, ai_tools, m1, m1_place, m1_role (and m2, m3).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import team as t

WPM = 130
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
TOKEN = re.compile(r"\{\{\s*([a-z0-9_]+)\s*\}\}")
# template (relative to the template folder) -> place in the kit; Paper.md is retired (PAPER-RETIRED.md)
PLACES = {
    "Speech-3min.md": "speech/Speech-3min.md",
    "Speech-1min.md": "speech/Speech-1min.md",
    "Speech-RU-crib.md": "speech/Speech-RU-crib.md",
    "Jury-QA.md": "qa/Jury-QA.md",
    "Jury-QA-RU.md": "qa/Jury-QA-RU.md",
    "TRY-TO-CHEAT-30s.md": "demo/TRY-TO-CHEAT-30s.md",
    "drill/DRILL-10min.md": "drill/DRILL-10min.md",
    "drill/DRILL-20min.md": "drill/DRILL-20min.md",
    "drill/MOCK-JUDGE-PROMPT.md": "drill/MOCK-JUDGE-PROMPT.md",
    "drill/RUBRIC.md": "drill/RUBRIC.md",
}
PLACEHOLDERS = ("[role]", "[QR link]", "[AI tools")


def spoken_words(text: str) -> int:
    return sum(len(WORD.findall(line[1:])) for line in text.splitlines() if line.startswith(">"))


def clock(words: int) -> str:
    seconds = round(words * 60 / WPM)
    return f"{seconds // 60}:{seconds % 60:02d}"


def _slov(n: int) -> str:
    """Russian plural of "слово" after a number: 1 слово, 3 слова, 5 слов (11 to 14 always слов)."""
    if n % 10 == 1 and n % 100 != 11:
        return "слово"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return "слова"
    return "слов"


def render(text: str, tokens: dict[str, str], name: str) -> str:
    unknown = sorted({m.group(1) for m in TOKEN.finditer(text) if m.group(1) not in tokens})
    if unknown:
        raise SystemExit(f"STOPPED: {name} has unknown tokens: {', '.join(unknown)}")
    return TOKEN.sub(lambda m: tokens[m.group(1)], text)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--templates", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    templates, out = Path(args.templates), Path(args.out)
    tokens = t.load().tokens()

    rendered: dict[str, str] = {}
    for name in PLACES:
        source = templates / name
        if not source.exists():
            print(f"   (no template yet: {name})")
            continue
        rendered[name] = render(source.read_text(encoding="utf-8"), tokens, name)

    counts: dict[str, int] = {}
    for name in ("Speech-3min.md", "Speech-1min.md"):
        if name in rendered:
            counts[name] = spoken_words(rendered[name])
            line = f"**Words: {counts[name]} · Time at {WPM} words per minute: {clock(counts[name])}**"
            rendered[name] = rendered[name].replace("@WORDS@", line)
    if "Speech-RU-crib.md" in rendered:
        one, three = counts.get("Speech-1min.md", 0), counts.get("Speech-3min.md", 0)
        line = (
            f"Темп: {WPM} слов в минуту, это медленнее обычной речи. Минутная речь: {one} {_slov(one)}, {clock(one)}. "
            f"Трёхминутная: {three} {_slov(three)}, {clock(three)}."
        )
        rendered["Speech-RU-crib.md"] = rendered["Speech-RU-crib.md"].replace("@COUNTS@", line)

    for name, text in rendered.items():
        if "@WORDS@" in text or "@COUNTS@" in text:
            print(f"   WARNING {name}: a count marker was not replaced")
        left = [p for p in PLACEHOLDERS if p in text]
        target = out / PLACES[name]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
        extra = f" · {counts[name]} spoken words, {clock(counts[name])}" if name in counts else ""
        note = f" · placeholders for the team: {', '.join(left)}" if left else ""
        print(f"   {PLACES[name]}{extra}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
