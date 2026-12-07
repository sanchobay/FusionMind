# dashboard/design

**Round 4 (2026-12-07): clarity.** The real app keeps direction B "Bench instrument"; the rocket is gone, the bench has a thrust gauge and a Mars example, every screen is in plain words.

| Path | What it is |
|---|---|
| `final/REVIEW.md` | Review of the running app. Round 4 on top (what changed, wording before and after, the gauge decision, the three critique passes, remaining defects, score); the round-3 review below it. |
| `final/check_app.py`, `final/check-results.json` | The check of the running app (Playwright, tools venv) and its last output. `final/parity_cases.py` makes random cases for the browser-vs-Python comparison. |
| `final/round3/` | Round-3 evidence, kept as history: screenshots and the video of the removed flight view, that round's check and detector results. Round 4 delivers no pictures and no video. |
| `variants/b-instrument/` | The picked direction from round 2 (static HTML). The app's tokens come from it. |
| `DECISIONS.md` D-031..D-041 (round 3), D-042..D-056 (round 4); `UI_RULES.md` (last two sections); `GAPS_FOR_SANZHAR.md` items 10 to 21 | What the two rounds decided, how the rules read for the app, and the questions for Sanzhar. |
| `../EXPLAIN-RU.md` | Eight lines in Russian on how to show the dashboard to the jury. |

The rest of this file describes the A1 mockup pack, kept as history.

## A1 design pack (Gate A)

**Open the mockup:** double-click `mockup/index.html`. It works offline (`file://`), uses no JavaScript, and loads fonts from `mockup/fonts/`.

Every number in it is synthetic and is labelled **MOCK**. It is a design, not a result.

| Path | What it is |
|---|---|
| `mockup/*.html` | One page per dashboard page. Results has four states, opened by link: `results.html#no-results`, `#infra-only`, `#evidence` and `#invalid`. The two explainers are placeholders pending ADR-014. `states.html` is the kit-state gallery. |
| `tokens.json` → `tokens.css` | The only place with colours and px values. `tokens.css` is generated from `tokens.json`. |
| `mockup/components.css` | All components; uses `var(--…)` only. |
| `DECISIONS.md`, `UI_RULES.md`, `CONTRADICTIONS.md`, `GAPS_FOR_SANZHAR.md` | Decision log, rules, conflicts with the repo documents, and questions for the science owner. |
| `maps/*.md` | Component map: each mockup element → the kit part to build in A2, with its props and build class (native / native + CSS / kit HTML). |
| `screenshots/` | `<page>-1920x1080.png` and `-1366x768.png` (full page), plus `*-fold.png` (the first screen at 1366×768) and `checks.json`. |
| `SCORE.md` | Honest score per page, the gaps, and the check output. |
| `tools/` | `build_mockup.py` (writes the HTML and `tokens.css`; stdlib only), `mock_charts.py` (synthetic SVG charts), `shoot.py` and `check_mockup.py` (Playwright, run from `C:\Projects\fm-tools\venv`, not part of the repo lock). |

**Regenerate:** run `python dashboard/design/tools/build_mockup.py`, then `shoot.py` and `check_mockup.py` with the tools venv.

**Do not edit** `tokens.css` or the HTML by hand. Edit `tokens.json`, `components.css` or the generator instead.
