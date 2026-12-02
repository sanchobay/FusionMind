# dashboard/design — A1 design pack (Gate A)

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
