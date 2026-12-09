# Dashboard jury mode: M6-I delivery review and the live-demo checklist (WIS-14, item 5)

8 and 9 December 2026. Worktree `C:\Projects\FusionMind-wt\feature\jury-mode` (branch `feature/jury-mode`, HEAD `eb1f04e`, nothing committed). Only `dashboard/` was changed. Brief: `v4\_tools\briefs\dashboard.md`, revised by the lead's canon of 8 December, 23:55 (base package `sanzhar-2026-12-08b`).

## Summary

- Round 1 (8 December, M6-I review): the jury view has no result screen at any time, its status line always ends "experiments pending", no Mars picture, the Overview opens with the team's main line and a small "Assumptions and claims" panel; the bench axis reads "output, dimensionless" and "replay" is now "play again" (D-066 to D-069).
- Round 2 (9 December, canon): "Try to cheat" now follows Sanzhar's `Live-demo-review-checklist.md` step by step (D-070). Row-by-row check: `v4\reports\live-demo-checklist.md` (items 1 to 5 done; 6 and 7 for people).
- The practice label is now "development practice run · illustrative · not evidence" everywhere (was "DEV · …"), per `Proposed-offline-wording.md`.
- Dashboard tests 268 passed; ruff clean; browser check 34 of 34. Both films re-recorded into `v4\demo\`; `Fallback-try-to-cheat.png` shows the mismatch.
- For Sanzhar: `v4\dashboard-for-sanzhar\RUN.md` (Mac launch) and `REHEARSAL.md` (rehearsal record); `v4\FOR-SANZHAR-offline-demo-fixes.md` cut to the two points his wording sheet does not cover.

## 1. Try to cheat after the canon (D-070)

One orange key; on screen the key labels are lowercase (CSS). Each press does the next step; the list "the check, step by step" beside the display shows each answer.

| # | Key | Screen answer | Lamp |
|---|---|---|---|
| 1 | check an unchanged copy | "Unchanged practice copy: matches the reference." | Unchanged copy · matches |
| 2 | add one newline to the episode file | heading "Change detected in a practice file"; "Edited practice copy: episode file fingerprint mismatch."; then the checklist's sentence: "This checker compares the file’s SHA-256 fingerprint with a value in a trusted manifest. The edited copy has a different fingerprint."; row "Episode file: in practice copy 2, one newline added at the end. Fingerprint recorded 3c58…96a4, found 3b19…111b." | One newline added · mismatch |
| 3 | make the episode file unreadable | "Verification could not finish: the episode file cannot be read." / "The check stops with this error. It does not report a match." | Episode file unreadable · could not finish |
| 4 | remove the episode file | "Verification could not finish: the episode file is missing." (same second line) | Episode file missing · could not finish |
| 5 | restore the copy from the original | "Restored practice copy: matches the reference." / "Saved files: only read, unchanged. The temporary folder is deleted." | Copy restored · matches |
| - | start again | back to the start screen | |

Start screen: "Copies of the practice run are checked against this reference, one step at a time." with the reference `manifest.json 38de…6f35`, "the same as in the project's history". Every step shows the reference "kept apart, unchanged". Under the screen at every step: "Scope: the listed files and the chosen manifest. The check cannot establish who changed the file, authenticate an untrusted manifest or prevent edits. The example is practice data and provides no comparison result." The terminal gets one "[try to cheat]" line per step with full fingerprints (the rehearsal record). On Windows the unreadable file is a folder put in its place; on a Mac its read permission is removed; the screen names which.

Removed: the WIS-13 number-editing step (case keys, text field, "change it for me", "run the file check", the SEALED/REJECTED stamp). The canon allowed keeping it on top of the checklist path; I removed it to keep one key and a plain screen.

"Legacy demo · illustrative · not evidence" does not apply: it labels the V0.1 legacy demo charts, which the dashboard does not show.

## 2. Files changed (all in `dashboard/`)

Round 2: `backend/tamper.py` (`Demonstration`, `check_files`, terminal record), `backend/claims.py` (checklist and wording-sheet sentences, new label), `views/tamper_check.py` (rewritten), `ui/art.py` (drawing of the copy and the reference, wide and stacked), `ui/assets/kit.css`, `screens.css`, `streamlit.css`, `bench.html` (label), `design/final/check_app.py` (five steps per state), tests (`test_tamper.py`, `test_app_smoke.py`, `test_jury_mode.py`, `test_result_slot.py` comment), docs (`README.md`, `EXPLAIN-RU.md` item 6, `DECISIONS.md` D-070, `GAPS_FOR_SANZHAR.md` item 20). Round 1 files: see `v4\COMMITS.md` section 3. In all: 37 files (34 changed, 3 new), `34 files changed, 3032 insertions(+), 855 deletions(-)`.

Tests replaced (rule 5, for review): the WIS-13 tests of the number-editing step are replaced by tests of the five steps: order and answers with the terminal record, copies and reference apart, a half-done demonstration deleted, a vanished folder is an error not an answer, agreement with the core's `verify_payloads`, an unusable reference stops the check, speed, no result words and the scope on the screen.

## 3. Checks

All under the shared lock (owners `dash-20980`, then `film4-<PID>` for the films), interpreter `C:\Projects\FusionMind\.venv\Scripts\python.exe`, `PYTHONDONTWRITEBYTECODE=1`.

- `python -m pytest dashboard/tests -p no:cacheprovider -q`, once after all code changes: **268 passed in 11.31s** (8 December: 284; the number-editing tests were replaced by fewer, broader ones).
- `python -m ruff check --no-cache dashboard`: **All checks passed!**; `python -m ruff format --check --no-cache dashboard`: **44 files already formatted**.
- `check_app.py`, full run (390 to 1920 px, light and dark, keyboard, reduced motion): **34 of 34 passed**; Try to cheat in 72 states; 0 requests to another host; lowest contrast 4.69:1; smallest text 12 px. Report `v4\_tools\build\dashboard\check-app-run3.json`, shots `shots-run3\`. Earlier partial runs on Try to cheat: `check-app-tamper-1.json`, `check-app-tamper-2.json` (16 of 16 each).
- Screenshots looked at: Try to cheat at 390, 1366 and 1920 px in every step. Fixes from them: fingerprints no longer break mid-hash; on a phone the reference is drawn under the copy so labels stay 12 px or more; the long label wraps instead of overflowing.
- No `fusionmind-try-to-cheat-*` folder left in `%TEMP%` after the tests, the checks and the films; the saved run under `results/` unchanged (git status of the worktree identical before and after each film).

## 4. Films

Recorded with `v4\_tools\build\dashboard\film\record.ps1` and `record_cheat.py` (a wrapper over `v4\_tools\record_jury.py`, which is not changed; new Try to cheat take). Jury view, 1920x1080, light, no audio, headless Chromium, other hosts blocked.

- `v4\demo\Fallback-try-to-cheat.mp4`: 30.0 s, 0.91 MB. Presses at 3.4, 8.5, 17.5, 21.4 and 25.4 s; ends on "start again". Still `Fallback-try-to-cheat.png` at 12.3 s: "Change detected in a practice file", episode file mismatch, summary matches.
- `v4\demo\Fallback-bench.mp4`: 26.0 s, 0.75 MB, legacy controller alone, no run; 0 blocked requests. Still `Fallback-bench.png`: the bench as it opens, with the new label.
- Word check (`film\*-wordcheck.txt`): no "DEV", "sealed", "rejected", "accepted", "replay", "better", "winner" or "thrust" on the cheat film. "experiments pending" (nameplate) is expected. On the bench film the Overview's method text names grid search and cross-entropy search and the bench seal reads "not sealed"; both were there before and are not results.
- `v4\demo\README.md` (Russian) lists the times and screen lines. `v4\demo\TRY-TO-CHEAT-30s.md` (the lead's) was not touched and still describes the old number-editing flow.

## 5. Open points

For people (checklist items 6 and 7): rehearsal on the show machine offline, naming the reviewer and how the reviewer trusts the reference manifest, the Form 06 timed dry run, playing the HTML, PDF and MP4 backups offline. Sheet: `v4\dashboard-for-sanzhar\REHEARSAL.md`.

For decision:
1. **The 30-second script** (lead): five steps in 30 s is tight. Steps 1 and 2 carry the message; steps 3 to 5 can be shown quickly or left to a question.
2. **One explanation sentence** (Sanzhar): the screen uses the checklist's "Say:" sentence; his wording sheet proposes a slightly different one for the HTML card.
3. **What a jury sees after the final test** and **the panel's wording**: unchanged from round 1 (Elzhan, Sanzhar).
4. **Commit** (Elzhan): `v4\COMMITS.md` section 3 (37 files, all in `dashboard/`), then Sanzhar follows `RUN.md`.
