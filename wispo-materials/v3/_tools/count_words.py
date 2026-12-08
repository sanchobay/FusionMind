"""Count spoken words in a speech file.

Spoken text = lines that start with "> " (Markdown quote). Everything else
(headings, cues in brackets, notes) is not counted.
Prints the total, the time at 130 words per minute and the count per block.
"""

import re
import sys
from pathlib import Path

WPM = 130
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")


def spoken_blocks(text: str) -> list[tuple[str, int]]:
    blocks: list[tuple[str, int]] = []
    heading = "(start)"
    count = 0
    for line in text.splitlines():
        if line.startswith("#"):
            if count:
                blocks.append((heading, count))
            heading = line.lstrip("# ").strip()
            count = 0
        elif line.startswith(">"):
            count += len(WORD.findall(line[1:]))
    if count:
        blocks.append((heading, count))
    return blocks


def main(paths: list[str]) -> None:
    for path in paths:
        blocks = spoken_blocks(Path(path).read_text(encoding="utf-8"))
        total = sum(n for _, n in blocks)
        seconds = round(total * 60 / WPM)
        print(f"{Path(path).name}: {total} words, {seconds // 60}:{seconds % 60:02d} at {WPM} wpm")
        for heading, n in blocks:
            print(f"   {n:4d}  {heading}")


if __name__ == "__main__":
    main(sys.argv[1:])
