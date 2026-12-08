# Dashboard jury mode against the M6-I delivery review (WIS-14, item 5)

8 December 2026. Worktree `C:\Projects\FusionMind-wt\feature\jury-mode` (branch `feature/jury-mode`, HEAD `eb1f04e`,
nothing committed). Only `dashboard/` was changed. Brief: `v4\_tools\briefs\dashboard.md`.

## Summary

- The jury view now has no result screen at any time, its status line always ends with "experiments pending", it shows
  no Mars picture, the Overview opens with the team's main line word for word, and a small "Assumptions and claims"
  panel states the assumptions, what is and is not claimed, and the two limits (one computer; procedure).
- The bench axis reads "output, dimensionless"; the key after a run reads "play again" instead of "replay".
- The developer view (`FM_DASHBOARD_MODE=developer`) is unchanged: Mars example, result screen, status switch.
- Dashboard tests 284 passed; ruff clean; CHECKAPP_SHORT. Both films re-recorded into `v4\demo\` (FILMS_SHORT).
- `v4\COMMITS.md` and `v4\FOR-SANZHAR-offline-demo-fixes.md` are written.

## 1. What changed

| File (in `dashboard/`) | What | Why | Checklist line |
|---|---|---|---|
| `ui/page.py` | `available()`: the jury view offers no result screen; `evaluated()` is false in the jury view | A visitor never sees a result screen or the "evaluated" status, even with a verified final run | Form 03: "no Results tab and no comparative numbers"; integration, public mode: "Suppress the Results tab"; plan §7 M6-I |
| `app.py` | Navigation and the status line use `available()` and `evaluated()`; `?screen=results` (or any unknown address) opens the Overview | Same | Form 03: "Keep the comparison planned and 'experiments pending' visible"; G4-I: "experiments are marked pending" |
| `views/break_it.py` | The bench's own caveat keeps "Experiments pending." in the jury view | Same | Same |
| `views/overview.py`, `backend/claims.py` | The Overview's opening sentence is the main line, word for word: "A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model."; new panel "Assumptions and claims" (four short lines, text in `claims.LIMITS`); with a verified run the jury Overview says "Its result is not shown in this view." | The brief's canon line; the review asks where assumptions, claims, same-host scope and procedural limits are stated | Brief step 2 (main line); form 03: "[S] assumptions, [F] extensions, same-host scope and procedural limits on held-out access"; "Check banner, Run, Assumptions, Claims and Legacy coverage" |
| `ui/assets/screens.css` | Layout of the panel: under the loop schematic, beside it from 1340 px wide; text 14 px (16 px on large screens) | Each screen still fits one window at 1366x768 and larger (D-063) | Form 03: title, subtitle and status together (the nameplate stays in view) |
| `ui/assets/bench.html` | The Mars pane and the two display keys are only in the developer markup; the replay key reads "play again" | Generic imagery only; no "replay" | Form 03: "generic imagery and lack of implied device simulation"; G4-I: "Imagery is a generic feedback loop"; brief: no "replay" |
| `ui/assets/bench.js` | Axis label "output, dimensionless" (was "output, model units"); a display is offered only if its pane exists; "play again" | Axes dimensionless; no broken key in the jury view | T-UI-02 and integration: "Axes are dimensionless"; T-INT-07 |
| `backend/mode.py`, `views/results.py` | Docstrings only | Say what each view holds now | - |
| `design/final/check_app.py` | Follows the jury view (no Mars states there, Mars row only for the developer view, an axis check, keyboard and reduced-motion checks skip a display key that is absent); 500 ms waits between the Try-to-cheat clicks (see section 2) | The checker must test what the jury sees | Form 03 (offline launch, labels) |
| `tests/test_app_smoke.py`, `tests/test_jury_mode.py`, `tests/test_result_slot.py`, `tests/test_guards.py` | New tests: the result screen never reaches a visitor (address, keys, status, bench caveat), no Mars in the jury bench, main line word for word, the panel's text, no "replay", "winner" or a team of two; the developer view keeps its result screen and Mars caption. `test_results_evidence_from_a_verified_run` now runs in the developer view, where the result screen is, with the same assertions. Two tests of WIS-13's new files that expected the result screen and the "evaluated" status for a visitor are replaced by the opposite expectation, and their old checks moved to the developer view. `test_guards.py`: one comment | Rule 5: no test skipped or weakened; expectations change only where the jury view changes | T-UI-01, T-UI-03, T-UI-04 |
| `README.md`, `EXPLAIN-RU.md`, `design/DECISIONS.md`, `design/GAPS_FOR_SANZHAR.md` | D-066 to D-069; EXPLAIN-RU items 3, 5, 7; GAPS items 7 and 22 updated | The docs say what the screens do | - |

Unchanged on purpose: the "Try to cheat" screen (no rule required a change there); telemetry and offline launch were already
in place (`.streamlit/config.toml` has `gatherUsageStats = false`; `dashboard/run.py` passes
`--browser.gatherUsageStats false` and `--server.address localhost`; tests forbid any outside address in the assets and in
the bench document; the app check records every request that leaves localhost).

## 2. Checks and numbers

All under the shared lock (`v4\_tools\lock.ps1`, owner `dash-19092`), one at a time, interpreter
`C:\Projects\FusionMind\.venv\Scripts\python.exe`, `PYTHONDONTWRITEBYTECODE=1`.

- Dashboard tests, `python -m pytest dashboard/tests -p no:cacheprovider -q`, started 23:18:45: **284 passed in 11.84s**
  (WIS-13: 271). After this run one string in `backend/claims.py` was put in parentheses for ruff (ISC004); the value is
  the same (printed and compared). No other code changed after the test run except `check_app.py` (below).
- `python -m ruff check --no-cache dashboard`: **All checks passed!**; `python -m ruff format --check --no-cache dashboard`:
  **44 files already formatted**. After the `check_app.py` fix, the same two commands on that file: clean.
- App check, `dashboard/design/final/check_app.py --out v4\_tools\build\dashboard\check-app.json --shots ...shots`
  (all sizes 390 to 1920, light and dark, the jury screens, keyboard and reduced motion):
  - run 1, 23:19:37, 447 s: **stopped** at 1366x768, light, Try to cheat, state "accepted": the checker clicked "run the
    file check" while the page was still redrawing after "put the sealed copy back", the click was lost, and the wait for
    the answer timed out after 20 s. No row was reported (the checker reports at the end). Log:
    `v4\_tools\build\dashboard\check-app-run1-crashed.log`. The screen itself was not changed in this task and passed
    the same steps at 390, 1024 and 1280 px in that run.
  - fix in the checker only: a 500 ms wait after each redraw before the next click (two places in `enter()`, one in
    `keyboard()`).
  - run 2, CHECKAPP_RUN2.
- Screenshots looked at (light theme): Overview, bench and Try to cheat at 1920x1080 and 1366x768 (from `--shots`) and at
  1366x650 (`v4\_tools\build\dashboard\laptop-1366x650-*.png`). SHOTS_NOTE

## 3. What could not be satisfied, or was read in a particular way

1. **Tabs.** Plan §7 names "Assumptions/Claims/Legacy tabs". The brief asks for the smallest plain-text panel and no big new
   screens, so assumptions and claims are one panel on the Overview, and the legacy controller is the bench's default.
2. **"dev split · illustrative · not evidence" beside every plot.** Every chart of practice data carries it (bench, Try to
   cheat). The loop drawing on the Overview is a schematic, not data, and is labelled "the control loop under test,
   schematic"; it has no tag.
3. **After a final test.** If one verified final run is ever loaded, the jury Overview will say "Final comparison run, once,
   on unseen cases" and "Its result is not shown in this view.", while the status line keeps "experiments pending". This is
   what the brief asks ("experiments pending" on every jury screen), but the two lines would then read oddly together;
   see decision 1.
4. **Core suite and the check on main's core** were not re-run: this task changed only `dashboard/`, and the brief allows
   one test run. WIS-13's numbers (296 passed; dashboard 271 passed on main's core) are for the earlier state.

## 4. Films

FILMS_SECTION

## 5. For Elzhan and Sanzhar to decide

1. **What a jury sees after the final test** (Elzhan, Sanzhar): keep "experiments pending" and no result (as now), or open
   the result screen to visitors once the result is signed off. The code change would be small (`page.available()`), but
   it is a claims decision.
2. **The panel's wording** (Sanzhar): it paraphrases the scope section in plain words. Please confirm especially "anyone
   with the files could get round the safeguards on the unseen cases"; it is the honest procedural limit, but it is blunt.
   Text: `dashboard/backend/claims.py`, `LIMITS`.
3. **Sanzhar's offline demo:** seven text fixes in `v4\FOR-SANZHAR-offline-demo-fixes.md` ("Both teammates", G2 and G4-I
   on screen, "trusted manifest", "replay"); his file was not changed.
4. **Commit** (Elzhan): `v4\COMMITS.md`, section 3, commits WIS-13 and WIS-14 together (37 files, all in `dashboard/`).
   Whether to commit during the protected period is the team's decision; for WISPO the dashboard runs from the worktree
   either way.
