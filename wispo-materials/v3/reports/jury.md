# Report: task WIS-13, jury mode of the dashboard (helpers `jury`, then `jury-2`)

One report for the whole task. Helper `jury` built the jury mode and stopped at 17:12 (budget). Helper `jury-2` finished it by 18:38 on 2026-12-08: visual check in a real browser, fixes, the result screen with made-up runs, docs, app checker, core suite, compatibility with main. Nothing is committed. Nothing outside `dashboard/` was changed in the worktree.

Worktree: `C:\Projects\FusionMind-wt\feature\jury-mode` (branch `feature/jury-mode`, base `eb1f04e` on `feature/m6-dashboard`).

## 1. Done

- **Jury view is the default** (`dashboard/backend/mode.py`, `mode.jury()`). The developer view (two controllers on the bench, search-tuned controllers, score table, Results in every state) needs `FM_DASHBOARD_MODE=developer` before the app starts. Nothing was deleted.
- **Words.** "Thrust" is "output" on every screen and is banned again. No MOCK tags, no "[wording pending Sanzhar]", no "finals deliverable: Tier 1 only". Practice numbers carry `dev split · illustrative · not evidence`, the "make it harder" sliders `what-if · illustrative · not evidence`. Status line: `Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending` (with a verified result: `... · controller tuners implemented and evaluated on unseen cases`).
- **Bench.** One controller at a time (`Legacy controller (unchanged)` or `Your own settings`), one sentence per run from the core's own numbers, no comparison, no table. The Mars example stays as an illustration with its caption always on it.
- **Try to cheat.** Pick one of four saved numbers of a sealed practice copy, type any number or press "change it for me", press "run the file check": rejected, which file no longer matches its fingerprint, old and new value, time taken, saved files only read. "Put the sealed copy back", then the check accepts. The limit of the check is printed under the screen.
- **Result slot.** Off until exactly one final-test run passes the loader's eight checks and holds the main comparison; then one of four fixed sentences, the median paired difference, its 95% interval, the cases, the failed runs of each search, and `One final test, on unseen cases. Tracking error only.` (`results.decide`, `MARGIN = 0.5`, `FAILURE_CAP = 0.05`).
- **Fixed by `jury-2` after looking at the screens** (decisions D-062 to D-065 in `dashboard/design/DECISIONS.md`):
  - Try to cheat shows the saved numbers to four decimals ("11.5517"), not fifteen; the answer shows every digit of the old value only when four decimals would hide the change ("11.551686857358668 changed to 11.5517"). New test for that.
  - The text field of Try to cheat was unreadable in the dark theme (light text on a light slot): Streamlit 1.67 no longer has the element the kit's CSS named. Fixed in `ui/assets/streamlit.css`.
  - The result screen, seen for the first time in a browser: a long interval ran over the cell beside it. The interval now gets the widest column, wraps only before "to", and no cell grows past its column; numbers stay 28 px on a large screen.
  - Overview in a window under 700 px tall: the loop schematic no longer grows to about 260 px; the page scrolls there (a fit would cost the schematic or labels under 10 px).
  - Found by the app checker: the Overview ran 10 px past a 1440x900 window (its three lines are now set as in a short window there); the text field's input was 42 px tall, under the 44 px target (now 44); the checker's own keyboard check of Try to cheat named the same missing element as the CSS and stopped with an error (fixed).
  - "Only read, and unchanged. The copy was deleted." (was in the present perfect).
- **Three reviews** (design-critique, ux-writing, web-design-guidelines, read from the project's skills) applied to the jury view as a juror sees it for one minute: the fixes above came out of them and out of the screenshots; what was left is listed in section 4. The code already meets the interface guidelines checked (visible focus rings, `role="status"` on answers, reduced motion, `color-scheme`, `translate="no"` on the brand, tabular figures and a true minus sign, labels on every field).
- **Docs.** `dashboard/README.md` (start command, two views, Try to cheat, result slot, app checker), `dashboard/EXPLAIN-RU.md` (rewritten in plain Russian), `dashboard/design/DECISIONS.md` (D-057 to D-065), `dashboard/design/GAPS_FOR_SANZHAR.md` (what the jury mode closes; new items 22 Mars picture, 23 seven commits behind main, 24 MARGIN and FAILURE_CAP).

## 2. Files

From `git status --porcelain --untracked-files=all` at 18:36 (36 entries, all under `dashboard/`):

```
M  dashboard/EXPLAIN-RU.md
M  dashboard/README.md
M  dashboard/app.py
M  dashboard/backend/bench.py
M  dashboard/backend/claims.py
M  dashboard/backend/episodes.py
A  dashboard/backend/mode.py
M  dashboard/backend/results.py
M  dashboard/backend/tamper.py
M  dashboard/backend/verdict.py
M  dashboard/design/DECISIONS.md
M  dashboard/design/GAPS_FOR_SANZHAR.md
M  dashboard/design/final/check_app.py
M  dashboard/tests/conftest.py
M  dashboard/tests/test_app_smoke.py
M  dashboard/tests/test_bench.py
A  dashboard/tests/test_jury_mode.py
A  dashboard/tests/test_result_slot.py
M  dashboard/tests/test_tamper.py
M  dashboard/tests/test_verdict.py
M  dashboard/ui/art.py
M  dashboard/ui/assets/bench.css
M  dashboard/ui/assets/bench.html
M  dashboard/ui/assets/bench.js
M  dashboard/ui/assets/kit.css
M  dashboard/ui/assets/screens.css
M  dashboard/ui/assets/sim.js
M  dashboard/ui/assets/streamlit.css
M  dashboard/ui/kit.py
M  dashboard/ui/page.py
M  dashboard/ui/theme.py
M  dashboard/views/break_it.py
M  dashboard/views/overview.py
M  dashboard/views/registry.py
M  dashboard/views/results.py
M  dashboard/views/tamper_check.py
```

`A` = new, untracked (`??` in git status). Changed by `jury-2` on top of `jury`'s work: `EXPLAIN-RU.md`, `README.md`, `design/DECISIONS.md`, `design/GAPS_FOR_SANZHAR.md`, `design/final/check_app.py` (one selector), `tests/test_app_smoke.py` (section 5), `ui/assets/screens.css`, `ui/assets/streamlit.css`, `views/results.py`, `views/tamper_check.py`.

Scratch, outside the repository (not to be committed): `C:\Projects\FusionMind-presentation\v3\_tools\build\jury\` (helper `jury`) and `...\build\jury2\` (helper `jury-2`: `shots2.py`, `serve.ps1`, `session.ps1`, `madeup_app.py`, `probe_field.py`, `compat.ps1`, logs, screenshots, the export of main).

## 3. Engineering verification (only what was run and seen)

Run from the worktree root with the core venv, `PYTHONPATH=<worktree>;<worktree>\src`, `PYTHONDONTWRITEBYTECODE=1`, at 18:30 after the last code edit, and again at 18:37 after the last edit of a doc (same lines both times):

- `python -m pytest dashboard/tests -p no:cacheprovider -q` -> `271 passed in 9.06s`
- `python -m ruff check --no-cache .` -> `All checks passed!`; `python -m ruff format --check --no-cache .` -> `81 files already formatted`
- `python -m ruff check --no-cache dashboard` -> `All checks passed!`; `python -m ruff format --check --no-cache dashboard` -> `44 files already formatted`
- History: 133 passed on the base branch before any edit (`jury`); 270 after `jury`'s work; 271 after `jury-2`'s (one new test). One intermediate run failed: `test_guards.py::test_no_vehicle_drawing_is_left` found the word "launch" in a CSS comment I had written; the comment was reworded, then `271 passed in 9.59s`.

Core suite, once, under the lock (owner `jury2-suite`), with the lead's `run_suite.ps1`, after the last code edit and with no browser or Streamlit of mine running, log `...\jury2\suite.log`:

- `296 passed in 306.35s (0:05:06)`
- `tree: C:\Projects\FusionMind-wt\feature\jury-mode | tests: default (pyproject testpaths) | exit 0 | started 18:30:30 | ended 18:35:37`

Compatibility with main, after the last edit (`compat.ps1`, 18:37; scratch export of `origin/main` at `6de9fde0bd65f35bea85bdb8e4c25ff208b14b67`, made with read-only `git archive`; this worktree's `dashboard/` copied over it, tracked and new files; `PYTHONPATH=<export>;<export>\src`; log `...\jury2\compat.log`):

- `pytest dashboard/tests -p no:cacheprovider -q` -> `271 passed in 14.33s`
- `ruff check --no-cache .` -> `All checks passed!`; `ruff format --check --no-cache .` -> `82 files already formatted`
- So the dashboard needs no change for main's core. What still differs is the core's verification policy (v1 here, v2 on main): see section 4.

App checker (`dashboard/design/final/check_app.py`, jury view on port 8502, under the lock, never with its default `--out`):

- Full run, 18:10 to 18:23, `--base http://localhost:8502 --out ...\jury2\pass2\check-results.json` (390, 1024, 1280, 1366, 1440, 1920; light and dark; all screens). Sweep: 23 of 25 checks passed, among them console errors 0, no request to another host, no horizontal overflow, nameplate word for word, banned wording absent, no extra keys, the practice label on every number, `Try to cheat: a changed number is rejected, the sealed copy is accepted`, text contrast (WCAG AA), smallest text >= 12 px, bench simulator = Python backend, `jury view: one controller on the bench, two on offer, nothing ranked`, sentence under the display = the numbers of that run, no block of the display over its neighbour, output gauge = simulator output, Mars example labels and captions. Two failed:
  `FAIL one viewport at 1366x768, 1440x900, 1920x1080 | overview-1440-light/start: 910 > 900; overview-1440-dark/start: 910 > 900`
  `FAIL targets >= 44 px | tamper-390-light/start: [' 354x42']; tamper-390-light/broken: [' 354x42']; tamper-390-light/accepted: [' 354x42']`
  Then five keyboard checks passed and the checker itself stopped with an error in its Try to cheat keyboard check (`Page.evaluate: TypeError: Failed to execute 'getComputedStyle' on 'Window': parameter 1 is not of type 'Element'.`, line 1181): it looked for `[data-baseweb="input"]`, which Streamlit 1.67 no longer has (the cause of D-064). So that run wrote no JSON and did not reach the reduced-motion checks; its lines are in `...\jury2\check.log`.
- Fixed: the Overview at 1440x900 (D-063), the input's height, now 44 px (D-064), the checker's selector (both names, as in the CSS).
- Re-run on what the fixes touched, 18:25 to 18:28, `--sizes 390,1366,1440 --screens overview,tamper --out ...\jury2\pass3\check-results-after-fixes.json`, light and dark, with the keyboard and reduced-motion checks: `26 of 26 checks passed; 0 failed`, `check_app exit code: 0`. No fix touched the bench, whose checks passed in the full run.
- After that, a browser pass on the same two screens (`pass3\`): Overview and every Try to cheat state at 1440x900 and 1366x768, light and dark, 32 states, all `fits`, `PROBLEMS: 0`, `console messages: 0`. Looked at: the Overview at 1440x900 and 1366x768 and the typed field at both sizes in both themes.

Browser pass 2, after the fixes D-062 to D-065 and before the checker's findings (`shots2.py`, headless Chromium from the Playwright venv, jury view on port 8502, under the lock, 17:48 to 18:10):

- Jury view, 96 states: Overview, the bench (start, a run of the legacy controller, the Mars example, own settings at the hardest sliders) and Try to cheat (sealed, number typed, rejected, put back, accepted, not a number, changed for me), at 1366x768, 1366x650, 1536x740 and 1920x1080, light and dark. All 72 states at 1366x768, 1536x740 and 1920x1080 fit one viewport, for example `cheat-3-rejected-1366x768-dark: page 768/768 fits, width ok` and `bench-4-own-hardest-1920x1080-light: page 1080/1080 fits, width ok`. All 24 states at 1366x650 scroll: Overview `785/650`, bench `764/650` (`824/650` at the hardest sliders), Try to cheat `674/650` to `720/650`. No block runs over its neighbour (probe of every cell, fact row and lamp: no OVERFLOW line).
- Bench self-check in the browser, all 8 loads: `{'check': True, 'runs': 14, 'same': 14, 'lines': 14, 'linesSame': 14, 'solo': True}`.
- Typing a number and pressing the orange key once, without Enter, gave the answer at every size and theme.
- Console: `console messages: 72 (0 not warnings)` (Chromium's "Unrecognized feature" notes and the iframe sandbox note, 9 per bench load).
- Word scan of the rendered text (thrust, mock, project codes, "first", "verified", "better", "winner", "!" and more): found only `accepted` ("The file check accepted the copy.") and `signed` ("Rules written, not signed").
- Result screen through the scratch wrapper `madeup_app.py` (made-up runs under `...\build\jury2\madeup-runs\`, run code `MADEUP`; the wrapper points the app's loader there; nothing was created or copied under any `results/` folder, and no real final-test folder was looked for): 7 made-up outcomes (the four sentences, failures above the cap, the widest values ±150, a search failing in half the cases) at the same four sizes, light and dark, 56 states. No overflow. Fit one viewport: every outcome at 1920x1080; every outcome at 1366x768 except the last (`788/768`); every outcome at 1536x740 except the two widest (`749/740`, `768/740`). All scroll at 1366x650. Console: 0 messages. Word scan: only `better`, from "Lower is better." in "How the test works".
- The developer view was opened once (pass 1, the four screens at 1366x768 light, `FM_DASHBOARD_MODE=developer`): bench with A and B, the "About the same" line and the score table, Try to cheat as in the jury view, Results "No final result yet." with eight checks "not run". Nothing off.

Screenshots, all in `C:\Projects\FusionMind-presentation\v3\_tools\build\jury2\` (scratch; the made-up ones are named `madeup-...png` and are never a result):

- Looked at with my own eyes, after the fixes (`pass2\`): every Overview, bench and Try to cheat state at 1366x768 in light (12 images, full size) and in dark (2 full size, 10 on contact sheets); the rejected state at 1366x650, 1536x740 and 1920x1080 in both themes; Overview and the bench after a run at 1536x740 and 1920x1080 in both themes, and Overview at 1366x650; the made-up result screen at 1366x768 (all seven outcomes, light; the two widest, dark) and at 1920x1080 (the two widest, light and dark). Before the fixes (`pass1\`): the images that showed the problems fixed in D-063 to D-065, and the developer view.
- Taken and not looked at one by one: the remaining bench and Overview images at 1366x650 (the measurements above cover them). Pass 2 re-took them before the lead's budget rule reached me; no fix touched the bench.

## 4. Not done / known limits / risks

Not done:

- Point 6 of the brief, the fallback film: skipped on the lead's budget rule of 17:41.
- The full app-checker run was not repeated after its three findings were fixed; the re-run covered the two screens the fixes touched (Overview, Try to cheat) at 390, 1366 and 1440, plus all keyboard and reduced-motion checks (lead's budget rule). Every finding of the checker is fixed.
- The result screen scrolls in two extreme made-up cases: by 20 px at 1366x768 when one search fails in half the cases ("no finite value", "unbounded to unbounded"), and by 9 and 28 px at 1536x740 for the widest values (±150). Ordinary outcomes fit. Not changed: a fix would need shorter small print in the cells, which is wording for the owner.

Risks and limits:

- **This branch is 7 commits behind main.** Its core expects the verification policy `fusionmind-verification-v1`; main writes `fusionmind-verification-v2`. A real final-test run written by main's code would be rejected here and the result screen would stay off (it fails closed) until the branch is rebased on main or merged. The dashboard itself works on main's core (section 3, compatibility).
- **`MARGIN = 0.5` and `FAILURE_CAP = 0.05`** come from the team's unsigned rule proposal of 2 December 2026. They must be checked against the signed rules before a result is shown (GAPS item 24).
- **The margin is printed** in the small print of the interval ("within ±0.5 counts as no practical difference"). The agent's choice; remove it if unwanted.
- A sound final-test record without the main comparison counts as rejected (no result screen).
- **The Mars picture** draws one small craft, against the rule on vehicle imagery (R-09, D-043). Kept as an illustration with its caption always on it, on the owner's decision; Sanzhar may object (GAPS item 22).
- **A window under 700 px tall** (a maximised browser on a 1366x768 laptop, about 1366x650): Overview, bench and Try to cheat scroll; what a juror needs is above the fold (D-063). From 1366x768 up all three fit one viewport (measured, section 3).
- `dashboard/design/final/check-results.json` (tracked) still holds the old checker's output from round 4; this run's output is in scratch (`--out`), as the brief requires.
- The banned-word guard (`tests/test_guards.py`) reads CSS comments too: a comment cannot contain "launch" (it failed once on a comment of mine; reworded).
- The screenshot pass after the fixes (pass 2) was started at 17:48, before the lead's budget rule reached me (17:50), so it re-took the bench, which no fix touched. After the rule, only states touched by a fix were looked at in detail.

Review findings not fixed (the three reviews: design-critique, ux-writing, web-design-guidelines; each is minor for a juror who has one minute):

- Keys are set in lower case ("run the file check") by the kit's panel style from earlier rounds; ux-writing's default is sentence case. Left as the owner's style.
- "That is not a number, so nothing was changed." names no next step; the field with "type any other number" sits right under it, and another sentence would add text. Left.
- The Try to cheat field gives phones no number keyboard (`inputmode`): Streamlit's text input has no such option. The booth runs on a desktop. Left.
- Bench, hardest case: the trace can cross the label "thin line: before your change"; the label's halo keeps it legible. The bench was not touched.
- The nameplate's registered title and subtitle stay the one hard part for a non-specialist (GAPS item 19).

## 5. Existing tests changed (dashboard only)

No test was skipped, deleted or weakened. Each change follows a behaviour the jury mode changes.

By `jury`, in tests that existed on the base branch:

- `test_app_smoke.py`: `_assert_plain` (the mandatory label `dev split · illustrative · not evidence` is exempt from the jargon ban; "held-out" is banned everywhere, since the old status line that held it is gone); `test_screen_renders_with_nameplate` (the three screens on offer, the exact status line instead of the removed `claims.STATUS`); `test_screen_and_theme_keys` (`nav-tamper`; `nav-results` does not exist without a result); `test_every_screen_opens_with_its_name_and_what_it_shows` and `test_no_study_jargon_in_what_a_visitor_reads` (screens on offer; developer-view twins keep all four covered); `test_bench_frame_is_self_contained_and_labelled` ("output", the two new labels, two names; the four-name check moved to the new `test_developer_bench_names_all_four_controllers`); `test_the_mars_result_line_has_a_row_of_its_own` (developer view, where that line still exists); `test_bench_has_one_orange_key_and_no_extra_keys` (5 keys in the jury view, the 7-key check kept as a developer twin); `test_results_today_shows_no_number`, `test_results_demo_is_off_without_the_flag`, `test_results_demo_states_carry_no_numbers` (developer view; "File checks run: 0 of 8", "design preview · not a result"); `test_results_evidence_from_a_verified_run` (through the real app with a made-up run; stamp "sealed · file checks passed"); `test_tamper_one_action_breaks_the_seal_and_resets` replaced by `test_cheat_two_clicks_break_the_seal_and_one_puts_it_back` (new flow and keys; still proves break, plain reason, unchanged saved files, reset); `test_verifier_messages_are_said_in_plain_words` (extended only).
- `test_bench.py`: `test_payload_is_dev_only_and_serialisable`, `test_reference_runs_are_what_the_backend_computes` (both views; "practice case N"); `test_hard_settings_break_the_untuned_gains_more_than_the_tuned` (developer payload: a visitor's payload has no search-tuned controller).
- `test_verdict.py`: "thrust" to "output" in the expected strings of four tests; `test_wasted_thrust_is_a_ratio_of_the_two_total_errors` renamed `test_wasted_output_...`; `test_reference_verdicts_follow_the_run_numbers` and `test_verdict_text_is_plain` read the developer payload for the paired sentences (the second also checks the single-run sentences); `test_browser_copy_gives_the_same_sentences` runs for both views.
- `conftest.py`: `build_synthetic_test_run` takes an optional `craft`; new fixtures `final_run`, `developer_view`, and an autouse fixture that clears `FM_DASHBOARD_MODE`.

By `jury-2`, in two Try to cheat tests that `jury` wrote for this branch (D-062, four decimals; and the tense fix):

- `test_app_smoke.py::test_cheat_two_clicks_break_the_seal_and_one_puts_it_back`: expects the saved numbers as shown ("case 1 11.5517 picked"), the answer "Practice case 1, tracking error: 11.5517 changed to ..." and "Only read, and unchanged. The copy was deleted."; it now also asserts that the fifteen-digit value is not on the screen.
- `test_app_smoke.py::test_cheat_takes_a_typed_number_for_the_picked_case`: "10.5241 changed to 5.2" (was the fifteen-digit old value).
- New: `test_app_smoke.py::test_cheat_shows_every_digit_when_four_decimals_would_hide_the_change` (typing "11.5517" for case 1 is rejected and the answer shows "11.551686857358668 changed to 11.5517"; typing the saved value digit for digit is accepted, "Changed Nothing.").

## 6. Proposed commit (not made)

```
git add dashboard/EXPLAIN-RU.md dashboard/README.md dashboard/app.py dashboard/backend/bench.py dashboard/backend/claims.py dashboard/backend/episodes.py dashboard/backend/mode.py dashboard/backend/results.py dashboard/backend/tamper.py dashboard/backend/verdict.py dashboard/design/DECISIONS.md dashboard/design/GAPS_FOR_SANZHAR.md dashboard/design/final/check_app.py dashboard/tests/conftest.py dashboard/tests/test_app_smoke.py dashboard/tests/test_bench.py dashboard/tests/test_jury_mode.py dashboard/tests/test_result_slot.py dashboard/tests/test_tamper.py dashboard/tests/test_verdict.py dashboard/ui/art.py dashboard/ui/assets/bench.css dashboard/ui/assets/bench.html dashboard/ui/assets/bench.js dashboard/ui/assets/kit.css dashboard/ui/assets/screens.css dashboard/ui/assets/sim.js dashboard/ui/assets/streamlit.css dashboard/ui/kit.py dashboard/ui/page.py dashboard/ui/theme.py dashboard/views/break_it.py dashboard/views/overview.py dashboard/views/registry.py dashboard/views/results.py dashboard/views/tamper_check.py
```

These are all 36 entries of `git status` (33 modified, 3 new); nothing else is in the worktree. `dashboard/design/final/check-results.json` (tracked) is unchanged: the checker wrote to scratch with `--out`.

```
feat(dashboard): jury mode (one controller, try to cheat, result slot off until a verified run)

Jury view is the default; the developer view needs FM_DASHBOARD_MODE=developer.
Bench: one controller, one sentence per run, no comparison. Try to cheat: change
one saved number in a sealed copy, the file check rejects it. The result screen
appears only when one final-test run passes every check and holds the primary
comparison. "thrust" is "output"; MOCK tags and pending markers removed.
Docs: README, EXPLAIN-RU, DECISIONS D-057..D-065, GAPS items 22-24.

Co-authored-by: Claude <noreply@anthropic.com>
```

## 7. Proposed PR text

Jury mode for the dashboard (WIS-13). The default view is safe to show a jury: one controller on the bench, no comparison of the two searches before a verified final result exists, plain wording, the mandatory labels on practice data. New screen "Try to cheat": a visitor changes one saved number in a sealed practice copy and the project's own file check rejects it. The result screen switches on only when one final-test run passes the existing eight checks; it shows the main comparison, tracking error only, with MARGIN and FAILURE_CAP from the unsigned proposal of 2 December 2026 (to be checked against the signed rules). The developer view keeps the round-4 screens behind `FM_DASHBOARD_MODE=developer`.
Checks: dashboard tests 271 passed; ruff check and format clean; core suite 296 passed; `check_app.py` 26 of 26 on the screens touched after its findings were fixed; dashboard tests and ruff also pass on main's core (scratch export).
Protected-period rule touched: none. The dashboard reads `results/tier1-v1/dev` (the bench; Try to cheat changes only a temporary copy) and looks for a final-test run only through the existing loader, now on every page run; it adds no call to evaluate, tune or replay anything.
Implemented by: Claude (AI agent), on the owner's brief WIS-13 of 2026-12-08
Independent review by: pending

## 8. Human decisions

unchanged, pending human sign-off
