"""Check SOURCES-v2.md: open every cited file, read the cited line(s) and look
for the quoted words. Read-only on every source.

Same method as scratch/tools/check_sources.py of version 1. The label `kit`
is the folder above v2 (version 1), `main` is read with `git show origin/main`.

Usage: python check_sources_v2.py <v2 folder> <repository> <package>
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REF = re.compile(
    r"`(main|package|repo|kit): ([^`]+?):(\d+)(?:-(\d+))?`(?: — “([^”]+)”)?"
)


def squash(text: str) -> str:
    return " ".join(text.split())


def main() -> int:
    v2, repo, package = (Path(a).resolve() for a in sys.argv[1:4])
    roots = {"package": package, "repo": repo, "kit": v2.parent}
    cache: dict[tuple[str, str], list[str] | None] = {}

    def lines_of(label: str, rel: str) -> list[str] | None:
        key = (label, rel)
        if key not in cache:
            flat = rel.replace("\\", "/")
            if "results/tier1-v1/test" in flat or flat.endswith(".env"):
                raise SystemExit(f"refused: {rel}")
            if label == "main":
                got = subprocess.run(
                    ["git", "-C", str(repo), "show", f"origin/main:{rel}"],
                    capture_output=True,
                )
                cache[key] = got.stdout.decode("utf-8").split("\n") if got.returncode == 0 else None
            else:
                path = roots[label] / rel
                cache[key] = path.read_text(encoding="utf-8").split("\n") if path.is_file() else None
        return cache[key]

    text = (v2 / "SOURCES-v2.md").read_text(encoding="utf-8")
    facts = re.findall(r"^### (N\d\d) ", text, flags=re.M)
    total = bad = quoted = 0
    for m in REF.finditer(text):
        label, rel, first, last, quote = m.group(1), m.group(2), int(m.group(3)), m.group(4), m.group(5)
        last_n = int(last) if last else first
        total += 1
        lines = lines_of(label, rel)
        where = f"{label}: {rel}:{first}" + (f"-{last_n}" if last else "")
        if lines is None:
            bad += 1
            print(f"MISSING FILE  {where}")
            continue
        if last_n > len(lines):
            bad += 1
            print(f"NO SUCH LINE  {where} (file has {len(lines)} lines)")
            continue
        if quote is None:
            continue
        quoted += 1
        chunk = squash(" ".join(lines[first - 1:last_n]))
        if squash(quote) not in chunk:
            bad += 1
            print(f"NOT FOUND     {where}\n    wanted: {quote}\n    line:   {chunk[:220]}")
    expected = [f"N{n:02d}" for n in range(1, len(facts) + 1)]
    if facts != expected:
        bad += 1
        print("fact numbers are not consecutive:", facts)

    # every N number cited in a v2 deliverable must exist here, and the other way round
    cited: dict[str, list[str]] = {}
    for path in sorted(v2.rglob("*.md")):
        if "_tools" in path.parts or path.name in ("SOURCES-v2.md", "STATUS.md"):
            continue
        for n in set(re.findall(r"\bN\d\d\b", path.read_text(encoding="utf-8"))):
            cited.setdefault(n, []).append(path.relative_to(v2).as_posix())
    for n in sorted(cited):
        if n not in facts:
            bad += 1
            print(f"CITED BUT NOT DEFINED  {n} in {cited[n]}")
    for n in facts:
        print(f"  {n} cited in: {', '.join(sorted(cited.get(n, []))) or 'no deliverable (see its own Used in line)'}")

    print(f"facts: {len(facts)}, references: {total}, with a quote: {quoted}, problems: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
