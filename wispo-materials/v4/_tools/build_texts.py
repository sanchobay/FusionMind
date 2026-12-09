"""Render the text templates of kit v3 for one state, and write the side-by-side result slots.

Usage:
    python build_texts.py render --templates <folder> --state <state> --out <kit folder>
                                 [--accept-stated-outcome]
    python build_texts.py slots  --templates <folder> --slide-texts <folder> --out <RESULT-SLOTS.md>
    <state>: pending | preview:<outcome> | the path of result-slots/RESULT.toml

`render` writes each template to its place in the kit folder (speech/, qa/, demo/, drill/).
`slots` reads the templates and, for the slides, the files <slide-texts>/text-<state>/slide-text.md
that build_deck_v3.py wrote for every state, and lays the variants side by side.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import kit

WPM = 130
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
# template (relative to the template folder) -> place in the kit
PLACES = {
    "Speech-3min.md": "speech/Speech-3min.md",
    "Speech-1min.md": "speech/Speech-1min.md",
    "Speech-RU-crib.md": "speech/Speech-RU-crib.md",
    "Jury-QA.md": "qa/Jury-QA.md",
    "TRY-TO-CHEAT-30s.md": "demo/TRY-TO-CHEAT-30s.md",
    "drill/DRILL-10min.md": "drill/DRILL-10min.md",
    "drill/DRILL-20min.md": "drill/DRILL-20min.md",
    "drill/MOCK-JUDGE-PROMPT.md": "drill/MOCK-JUDGE-PROMPT.md",
    "drill/RUBRIC.md": "drill/RUBRIC.md",
}
SLOT_TITLES = {
    "Speech-3min.md": "Speech, 3 minutes",
    "Speech-1min.md": "Speech, 1 minute",
    "Jury-QA.md": "Answers to the jury",
    "Speech-RU-crib.md": "Russian crib",
    "TRY-TO-CHEAT-30s.md": "Try to cheat, 30 seconds",
    "Paper.md": "Paper",
    "drill/MOCK-JUDGE-PROMPT.md": "Drill: fact sheet of the mock judge",
    "drill/DRILL-10min.md": "Drill, 10 minutes",
    "drill/DRILL-20min.md": "Drill, 20 minutes",
    "drill/RUBRIC.md": "Drill: rubric",
}
SKIP_HEADINGS = ("Sources",)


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


def render_all(templates: Path, state: kit.State, out: Path) -> None:
    counts: dict[str, int] = {}
    rendered: dict[str, str] = {}
    for name in PLACES:
        source = templates / name
        if not source.exists():
            print(f"   (no template yet: {name})")
            continue
        rendered[name] = kit.render(source.read_text(encoding="utf-8"), state)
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
        left = [p for p in kit.PLACEHOLDERS if p in text] if state.note != "placeholders" else []
        if left:
            print(f"   WARNING {name}: placeholders left in the text: {', '.join(left)}")
        if "@WORDS@" in text or "@COUNTS@" in text:
            print(f"   WARNING {name}: a count marker was not replaced")
        target = out / PLACES[name]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
        extra = f" · {counts[name]} spoken words, {clock(counts[name])}" if name in counts else ""
        print(f"   {PLACES[name]}{extra}")


# ---------------------------------------------------------------- side-by-side slots
def _cell(text: str) -> str:
    lines = [line.removeprefix("> ") for line in text.splitlines()]
    return "<br>".join(line.replace("|", "/") for line in lines if line.strip()) or "(nothing)"


def _slide_texts(folder: Path) -> dict[str, dict[int, list[str]]]:
    found: dict[str, dict[int, list[str]]] = {}
    for state in kit.STATES:
        path = folder / f"text-{state}" / "slide-text.md"
        if not path.exists():
            continue
        slides: dict[int, list[str]] = {}
        number = 0
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"## Slide (\d+)", line)
            if match:
                number = int(match.group(1))
                slides[number] = []
            elif line.startswith("- ") and number:
                slides[number].append(line[2:])
        found[state] = slides
    return found


# What the jury view of the dashboard says (branch feature/jury-mode, worktree
# C:\Projects\FusionMind-wt\feature\jury-mode, not committed). Copied as text: the kit does not
# import the dashboard. Every line is quoted with its file and line in SOURCES-v3.md, fact V09.
DASHBOARD_SENTENCES = {
    "ce-better": "Cross-entropy search gave lower tracking error than the equal-budget grid search.",
    "grid-better": "The equal-budget grid search gave lower tracking error than cross-entropy search.",
    "no-difference": "No practical difference in tracking error between the two searches.",
    "unclear": "The test does not settle the question.",
}
DASHBOARD_REASONS = {
    "cap-both": "Both searches failed in more than 5% of the cases.",
    "cap-c": "Cross-entropy search failed in more than 5% of the cases.",
    "cap-b": "The grid search failed in more than 5% of the cases.",
    "unbounded": "The 95% interval of the difference has no finite end.",
    "more-failures": "The interval lies on one side, but the failed runs point the other way.",
    "crosses": "The 95% interval of the difference lies partly inside ±0.5 and partly outside.",
}
REASON_STEPS = {
    "cap-both": "1, both searches failed too often",
    "cap-c": "1, cross-entropy search failed too often",
    "cap-b": "1, the grid search failed too often",
    "unbounded": "2, an end of the interval is not a number",
    "more-failures": "6, the failed runs point the other way",
    "crosses": "6, the interval crosses the margin",
}
DASHBOARD_CHECKS = (
    "Record is in the current format",
    "Test used the unseen cases",
    "Code matches a saved version",
    "Record names the fixed rules and settings",
    "Record is marked as the final test",
    "Attempt is recorded, start to finish",
    "Files match their fingerprints",
    "Summary matches the single runs",
)


def _dashboard_section() -> list[str]:
    """How the result reaches the dashboard, and what it says next to the kit."""
    lines = [
        "## The dashboard",
        "",
        "The dashboard does not read `RESULT.toml`. Its result screen has one switch: the final-test run itself.",
        "",
        "- Where it looks: in the `results\\` folder of the checkout it is started from, for",
        "  `results\\tier1-v1\\test\\<run id>\\` (`manifest.json`, `episodes.csv`, `summary.json`) and the",
        "  journal `results\\tier1-v1\\test\\ATTEMPTS.jsonl`. So it must be started from a checkout that holds",
        "  the committed final-test run and the jury-mode code.",
        "- When the screen \"Results\" appears: exactly one such run passes all eight file checks and its",
        "  `summary.json` holds the main comparison (the entry named in the table of placeholders above).",
        "  The checks run in this order; after a failure the rest do not run:",
    ]
    lines += [f"  {i}. {name}" for i, name in enumerate(DASHBOARD_CHECKS, start=1)]
    lines += [
        "- What changes then: the menu gets \"Results\"; the status line ends in \"controller tuners",
        "  implemented and evaluated on unseen cases\" instead of \"experiments pending\"; the last row of the",
        "  Overview reads \"Final comparison run, once, on unseen cases\" instead of \"Final comparison not run\".",
        "- If a check fails: no result screen and no number; the last row of the Overview reads",
        "  \"Final comparison: the saved record failed a file check\".",
        "- No setting, flag or file of the kit switches the result screen on.",
        "",
        "| State | Kit (slide 9, speeches, handout, paper) | Dashboard, screen \"Results\" |",
        "|---|---|---|",
        "| No result yet | \"experiments pending\" | no screen \"Results\"; \"Final comparison not run\" |",
    ]
    for name in kit.OUTCOMES:
        ours, theirs = kit.OUTCOME_SENTENCES[name], DASHBOARD_SENTENCES[name]
        shown = "the same words" if ours == theirs else theirs
        if name == "unclear":
            ours += " Then one reason line (table below)."
            shown += "; then its own reason line (table below)"
        lines.append(f"| {kit.STATE_TITLES[name]} | {ours} | {shown} |")
    lines += [
        "",
        "Under the sentence the dashboard always adds: \"One final test, on unseen cases. Tracking error only.\"",
        "",
        "| Number on the dashboard | Placeholder of the kit |",
        "|---|---|",
        "| Median paired difference | `[IAE diff]` |",
        "| 95% interval | `[CI low]` to `[CI high]` |",
        "| Cases | `[n cases]` |",
        "| Failed runs: cross-entropy search · grid search | `[failures C]` · `[failures B]`; the line \"both failed in the same case\" is `[both failed]` |",
        "| the seal \"run …\": the last part of the run's name | `[run id]` (the whole name) |",
        "",
        "The dashboard shows each number with its sign and three decimals. Type the numbers into",
        "`RESULT.toml` the same way, so the slide and the screen read the same.",
        "",
        "When the test is unclear, the reason line says the same thing in other words:",
        "",
        "| Rule step | Kit | Dashboard |",
        "|---|---|---|",
    ]
    lines += [
        f"| {REASON_STEPS[key]} | {kit.UNCLEAR_REASONS[key]} | {DASHBOARD_REASONS[key]} |"
        for key in REASON_STEPS
    ]
    lines += [
        "",
        "Margin and failure cap: the kit takes them from `RESULT.toml` (`margin`, `failure_cap_fraction`);",
        "the dashboard has them in its code (`dashboard\\backend\\results.py`: `MARGIN = 0.5`,",
        "`FAILURE_CAP = 0.05`). Both come from the unsigned proposal of 2 December 2026. If the signed rules",
        "differ, change both before the result is shown.",
        "",
        "Before the result is shown, compare the two:",
        "",
        "1. The outcome that `INSERT-RESULT.cmd` prints (\"outcome: ...\") is the sentence on the screen \"Results\".",
        "2. The numbers in `RESULT.toml` are the numbers on that screen.",
        "",
        "If they differ, show neither and find out why. The jury-mode branch is 7 commits behind `main`: a",
        "final-test run written by `main`'s code fails a file check there until the branch is moved onto",
        "`main` (`v3\\COMMITS.md`, section 3).",
        "",
        "Sources: `v3\\SOURCES-v3.md`, V09 (every line of the dashboard quoted above, with its file and line).",
        "",
    ]
    return lines


def write_slots(templates: Path, slide_texts: Path, out: Path) -> None:
    lines = [
        "# Result slots: what changes when the final test is run (kit v3)",
        "",
        "Коротко: после финального теста впиши числа в `RESULT.toml`, запусти `INSERT-RESULT.cmd`, готовый комплект",
        "появится в `v3\\with-result\\`. Ниже по-английски: что изменится в слайдах, речах, листовке и работе при каждом",
        "исходе, и как результат появляется в дашборде (дашборд `RESULT.toml` не читает).",
        "",
        "This file is generated by `_tools/build_texts.py slots`. Do not edit it by hand: edit the templates",
        "in `_tools/templates/` or the slide builder `_tools/build_deck_v3.py`.",
        "",
        "## The states",
        "",
        "| State | Sentence shown to the jury |",
        "|---|---|",
        "| No result yet | (none: the kit says \"experiments pending\") |",
    ]
    lines += [f"| {kit.STATE_TITLES[name]} | {kit.OUTCOME_SENTENCES[name]} |" for name in kit.OUTCOMES]
    lines += [
        "",
        "The brief asked for three outcomes. The team's rule has four: the grid search can also come out",
        "ahead. The rule is the proposal of 2 December 2026, package file",
        "`05-G2-team-only/Recovered-approval-and-C20-attestation.txt`, lines 21 to 32. It is tested in this",
        "order (c = runs where only cross-entropy search failed, b = only the grid search failed, j = both",
        "failed, n = cases, L and U = the ends of the 95% interval of the median difference, cross-entropy",
        "minus grid):",
        "",
        "1. c + j above 5% of n, or b + j above 5% of n: unclear.",
        "2. L or U missing or without a finite end: unclear.",
        "3. U below −0.5 and c not above b: cross-entropy search better.",
        "4. L above +0.5 and b not above c: grid search better.",
        "5. L above −0.5 and U below +0.5: no practical difference.",
        "6. Anything else: unclear.",
        "",
        "## The placeholders",
        "",
        "| Placeholder | Meaning | Name in the rule (package file, lines 22 to 29) | Field of the run's `summary.json` (comparison `E-P`, variant `\"0\"`, contrast `[\"C\", \"B2\"]`, `metrics.iae`) |",
        "|---|---|---|---|",
        "| `[n cases]` | number of unseen cases | n | `n` |",
        "| `[IAE diff]` | median difference in tracking error, cross-entropy minus grid | the lower median of C − B2 | `median_delta` |",
        "| `[CI low]`, `[CI high]` | the two ends of the 95% interval | L, U | `ci95` |",
        "| `[failures C]` | runs where cross-entropy search failed | c + j | `failures.left_only_failed` + `failures.both_failed` |",
        "| `[failures B]` | runs where the grid search failed | b + j | `failures.right_only_failed` + `failures.both_failed` |",
        "| `[only C failed]`, `[only B failed]`, `[both failed]` | the three failure counts | c, b, j | `failures.*` |",
        "| `[date of test]`, `[run id]` | when the final test ran, and the name of its run folder | (none) | typed by hand |",
        "| `[margin]`, `[failure cap]` | the rule's margin (0.5) and the largest allowed number of failed runs (5% of the cases) | 0.5; 20 of 400 | from the rule |",
        "| `[unclear reason]` | one plain sentence saying why the test is unclear | the step that gave \"inconclusive\" | chosen by the rule |",
        "",
        "C and B are the letters of the rule text (C: cross-entropy search, B: the grid search). They never",
        "appear in the text for the jury.",
        "",
        "## How to insert the numbers",
        "",
        "1. Fill in `RESULT.toml` in this folder (it says where each number comes from).",
        "2. Run `INSERT-RESULT.cmd` in this folder.",
        "3. The filled kit appears in `v3\\with-result\\`. The kit without a result stays in `v3\\` as it is.",
        "4. Before anything is shown, compare the kit with the dashboard's result screen (next section).",
        "",
        "The script works out which outcome the numbers give by the rule above and stops if that is not the",
        "outcome written in `RESULT.toml`. It also stops if the rules were not signed before the test.",
        "",
    ]
    lines += _dashboard_section()

    slides = _slide_texts(slide_texts)
    if "pending" in slides:
        lines += ["## Slides", ""]
        lines += ["Pictures of the changed slides for every outcome, with the placeholders in place: `slides\\`.", ""]
        for number in sorted(slides["pending"]):
            variants = {state: slides[state].get(number, []) for state in slides}
            if len({tuple(v) for v in variants.values()}) == 1:
                continue
            # only the lines that differ between the states; the rest of the slide is the same
            common = set.intersection(*(set(v) for v in variants.values()))
            lines += [f"### Slide {number}", "", "| State | Text that changes on the slide |", "|---|---|"]
            seen: dict[tuple, list[str]] = {}
            for state in kit.STATES:
                if state in variants:
                    own = tuple(t for t in variants[state] if t not in common)
                    seen.setdefault(own, []).append(kit.STATE_TITLES[state])
            for texts, names in seen.items():
                shown = "<br>".join(t.replace("|", "/") for t in texts) or "(nothing extra)"
                lines.append(f"| {', '.join(names)} | {shown} |")
            lines.append("")

    for name, title in SLOT_TITLES.items():
        source = templates / name
        if not source.exists():
            continue
        regions = [r for r in kit.slot_regions(source.read_text(encoding="utf-8")) if r[0] not in SKIP_HEADINGS]
        if not regions:
            continue
        lines += [f"## {title}", "", f"Template: `_tools/templates/{name}`.", ""]
        used: dict[str, int] = {}
        for heading, shown in regions:
            # Two regions under one heading of the template (a note, then the text itself): number the later ones.
            used[heading] = used.get(heading, 0) + 1
            label = heading if used[heading] == 1 else f"{heading}, part {used[heading]}"
            lines += [f"### {label}", "", "| State | Text |", "|---|---|"]
            seen: dict[str, list[str]] = {}
            for state in kit.STATES:
                seen.setdefault(shown[state], []).append(kit.STATE_TITLES[state])
            for text, names in seen.items():
                lines.append(f"| {', '.join(names)} | {_cell(text)} |")
            lines.append("")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print(f"   written: {out}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("render", "slots"))
    parser.add_argument("--templates", required=True)
    parser.add_argument("--state", default="pending")
    parser.add_argument("--out", required=True)
    parser.add_argument("--slide-texts", default="")
    parser.add_argument("--accept-stated-outcome", action="store_true")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.action == "render":
            state = kit.state_from_arg(args.state, args.accept_stated_outcome)
            print(f"texts for the state: {state.outcome} {state.note}".rstrip())
            render_all(Path(args.templates), state, Path(args.out))
        else:
            write_slots(Path(args.templates), Path(args.slide_texts), Path(args.out))
    except kit.ResultError as error:
        print("RESULT FILE PROBLEM:", error)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
