"""Check the sources files of kit v3: open every cited file, read the cited line(s) and look
for the quoted words. Read-only on every source.

Checked files: SOURCES-v3.md (V..), reports/texts-sources.md (T..), reports/paper-sources.md (P..).
Labels: main (git show origin/main), package, repo, kit (folder above v3), v3, and the three
working trees jury, openbench, explore.

Usage: python check_sources_v3.py <v3 folder> <repository> <package> <worktrees root>
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

LABELS = "main|package|repo|kit|v3|jury|openbench|explore"
REF = re.compile(rf"`({LABELS}): ([^`]+?):(\d+)(?:-(\d+))?`(?: — “([^”]+)”)?")
FILES = {"V": "SOURCES-v3.md", "T": "reports/texts-sources.md", "P": "reports/paper-sources.md"}
TREES = {"jury": "feature/jury-mode", "openbench": "feature/open-benchmark", "explore": "feature/exploratory-tuners"}
FORBIDDEN = ("results/tier1-v1/test", "results/tier1-v1/tune")


def squash(text: str) -> str:
    return " ".join(text.split())


def main() -> int:
    v3, repo, package, trees = (Path(a).resolve() for a in sys.argv[1:5])
    roots = {"package": package, "repo": repo, "kit": v3.parent, "v3": v3}
    roots.update({label: trees / rel for label, rel in TREES.items()})
    cache: dict[tuple[str, str], list[str] | None] = {}

    def lines_of(label: str, rel: str) -> list[str] | None:
        key = (label, rel)
        if key not in cache:
            flat = rel.replace("\\", "/")
            if any(part in flat for part in FORBIDDEN) or flat.endswith(".env"):
                raise SystemExit(f"refused: {rel}")
            if label == "main":
                got = subprocess.run(
                    ["git", "-C", str(repo), "show", f"origin/main:{rel}"], capture_output=True, check=False
                )
                cache[key] = got.stdout.decode("utf-8").split("\n") if got.returncode == 0 else None
            else:
                path = roots[label] / rel
                cache[key] = path.read_text(encoding="utf-8").split("\n") if path.is_file() else None
        return cache[key]

    bad = 0
    defined: dict[str, list[str]] = {}
    for prefix, name in FILES.items():
        path = v3 / name
        if not path.is_file():
            print(f"(no file yet: {name})")
            continue
        text = path.read_text(encoding="utf-8")
        facts = re.findall(rf"^### ({prefix}\d\d) ", text, flags=re.M)
        defined[prefix] = facts
        total = quoted = 0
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
            chunk = squash(" ".join(lines[first - 1 : last_n]))
            if squash(quote) not in chunk:
                bad += 1
                print(f"NOT FOUND     {where}\n    wanted: {quote}\n    line:   {chunk[:220]}")
        expected = [f"{prefix}{n:02d}" for n in range(1, len(facts) + 1)]
        if facts != expected:
            bad += 1
            print(f"{name}: fact numbers are not consecutive:", facts)
        print(f"{name}: facts {len(facts)}, references {total}, with a quote {quoted}")

    # older facts: F.. in ../SOURCES.md, N.. in SOURCES-v2.md
    for prefix, path in (("F", v3.parent / "SOURCES.md"), ("N", v3 / "SOURCES-v2.md")):
        if path.is_file():
            defined[prefix] = re.findall(rf"^### ({prefix}\d\d) ", path.read_text(encoding="utf-8"), flags=re.M)

    # every fact number cited in a v3 deliverable must be defined
    skip = {"STATUS.md", "COMMITS.md", "REFRAME.md", "RESULT-SLOTS.md", *FILES.values(), "SOURCES-v2.md", "SOURCES-v3.md"}
    cited: dict[str, set[str]] = {}
    for path in sorted(v3.rglob("*.md")):
        rel = path.relative_to(v3).as_posix()
        if rel.startswith(("_tools/", "reports/", "with-result/")) or path.name in skip:
            continue
        for number in set(re.findall(r"\b[FNVTP]\d\d\b", path.read_text(encoding="utf-8"))):
            cited.setdefault(number, set()).add(rel)
    for number in sorted(cited):
        if number not in defined.get(number[0], []):
            bad += 1
            print(f"CITED BUT NOT DEFINED  {number} in {sorted(cited[number])}")
    for prefix in "VTP":
        for number in defined.get(prefix, []):
            if number not in cited:
                print(f"  note: {number} is cited in no deliverable yet")
    print(f"problems: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
