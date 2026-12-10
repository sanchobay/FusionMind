# feature/stand-final: report (2026-12-10)

Branch `feature/stand-final` from `wispo/integration` (`8499bab`). Commit and push only to this branch
(Sanzhar's permission for this session). Nothing pushed to `main`, nothing merged, nothing deployed (QR site,
Streamlit). `src/fusionmind`, `configs`, `protocol`, `results` and tune/test data were not touched or read.
No number was invented: the only comparison numbers below are dev numbers already in `docs/dev-analysis/`.

| Part | Commit | What |
|---|---|---|
| 1. Result page | `756699e` | `wispo/results/RESULT-PAGE.md`: placeholders and their source in `summary.json`, EN/RU template, ready lines for rules 1–6 of the ADR-007 proposal (incl. "practical equivalence in tracking") and for a run not finished. `build_site.py`: `RESULT = None` → "not run yet"; once filled, the outcome is recomputed with `decide()` and a mismatch stops the build. |
| 2. QR site and cleanup | `0937227` | `qr-site/index.html` rebuilt (not deployed): roles and AI-tools line from TEAM.toml, "not run yet" box, "Open the lab" → https://fusionmind-lab.streamlit.app; banned words: none. Personal e-mails removed from 2 files (still in Git history). Screenshots `wispo/results/qr-site-result-pending-{desktop,phone}.png`. |
| 3. Step 4 "Check your own" | `c6ffab9` | `check_csv` (`src/fusionmind_judge/check.py`), dev adapter, CLI `check`, 3 examples, lab step 4, `docs/CHECK-YOUR-OWN.md`, `wispo/check/DEV-SELF-CHECK.md`, 55 new tests, screenshots. |
| 4. Stand | this commit | `wispo/stand/CHEATSHEET.md`, `wispo/stand/JURY-QA.md`, this report; offline check of `run_lab.py`. |

## Checks

After part 2: ruff check — All checks passed; ruff format — 116 files already formatted; pytest tests — 585 passed;
pytest dashboard/tests — 313 passed.
After part 3: ruff check — All checks passed; ruff format — 122 files already formatted; pytest tests — 626 passed
(+41); pytest dashboard/tests — 327 passed (+14). `git diff origin/main -- src/fusionmind configs protocol results`: empty.
Existing tests unchanged.

Offline (part 4): `dashboard/run_lab.py` in a network namespace without internet: health ok, page 200, fonts 200
`font/woff2`, all four steps run (step 3 certificate made, step 4 example checked). In Chromium with every
non-localhost request blocked: steps 1–4 ok, 0 external requests, Barlow and Martian Mono loaded, no page errors.

## What the judge said about the dev data (dev split · preliminary · not evidence)

- All 29 runs: **caught**, rule "one seed, fixed in advance": grid has 5 runs, cem 24 (a sensitivity study, not one
  comparison). Equal budget kept (all 1,000). Separate check cases kept; overlap with tuning cases **not checkable
  from the logs** (they do not list tuning cases); with the tuning cases from the written design: no overlap.
- The pair fixed in advance (`cem-b0-s20261201` vs `grid-b0`): **fair**; the decision rule gives exactly the logged
  row 1 of `docs/dev-analysis/comparisons.csv` (a code agreement check, not a result).
- Not checkable from any file: when a seed was chosen.
Details: `wispo/check/DEV-SELF-CHECK.md`.

## Screenshots

- Lab step 4: `wispo/judge/screens/lab-v2-step4-fair.png`, `lab-v2-step4-budget.png`, `lab-v2-step4-peek.png`.
  CAUGHT in the dark theme: `lab-v2-step4-dark-budget.png`, `lab-v2-step4-dark-peek.png`. A caught file gets a red screen (pale in light, muted in dark); FAIR keeps the green one.
- QR site: `wispo/results/qr-site-result-pending-desktop.png`, `qr-site-result-pending-phone.png`.

## Open for people

- Akhmad's role in TEAM.toml is a placeholder, so the site shows none for him.
- Personal e-mails remain in Git history; method A of `wispo/cleanup/PUBLISH.md` (snapshot without history) covers that.
- The ADR-007 Part B values used in RESULT-PAGE.md are proposed; if the freeze changes them, change the page first.
- Human decisions: unchanged — pending human sign-off.
