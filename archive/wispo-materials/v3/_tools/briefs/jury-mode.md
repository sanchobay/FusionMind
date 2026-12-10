# Brief: dashboard "jury mode" (agent name: `jury`)

Worktree (yours, the only place you edit code): `C:\Projects\FusionMind-wt\feature\jury-mode`
Branch: `feature/jury-mode`, created from `feature/m6-dashboard` at `eb1f04e`. Scratch: `C:\Projects\FusionMind-presentation\v3\_tools\build\jury\`.
Report: `C:\Projects\FusionMind-presentation\v3\reports\jury.md`.

First read `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` fully. It is binding.

## Goal

Make the existing Streamlit dashboard (`dashboard/`) safe and good to show to a jury: plain, honest,
no comparison of the two searches before the real result exists, and with one memorable live moment:
a juror tries to cheat by changing one value in a saved result file, and the file check catches it.

You only change files under `dashboard/`. Build on what is there: revise, hide, extend. Do not rebuild.

## Read first (in this order)

1. `C:\Projects\FusionMind-prompts\design\HANDOFF.md` (state of the dashboard; do NOT edit it).
2. In the worktree: `dashboard/README.md`, `dashboard/design/UI_RULES.md`, `dashboard/design/DECISIONS.md`,
   `dashboard/design/GAPS_FOR_SANZHAR.md`, `dashboard/EXPLAIN-RU.md`, then the code:
   `dashboard/backend/claims.py`, `tamper.py`, `results.py`, `verdict.py`, `bench.py`, `tuning.py`,
   `dashboard/views/*.py`, `dashboard/ui/page.py`, `dashboard/ui/assets/bench.html`, `bench.js`, `sim.js`,
   and `dashboard/tests/`.
3. `C:\Projects\FusionMind-prompts\review\INTEGRATION-PLAN.md` (the gap list with file and line numbers,
   and the risks: the bench checks itself against Python and blocks on any text mismatch; tests pin wording).
4. `C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07\04-Dashboard-handoff\Integration.md`
   (the science owner's rules for a public mode; 19 lines).

## What to build

### 1. Jury mode is the default
One explicit switch in one place (for example `dashboard/backend/mode.py`). Default: jury mode ON.
The old developer view may stay reachable only through an explicit environment variable, and a test must
prove that the default is jury mode. Hide, do not delete.

### 2. Words on screen
- Replace "thrust" with "output" EVERYWHERE a visitor can see it (gauge name, captions, verdict
  sentences, the Mars example, JS strings, SVG text, tooltips, aria labels). "engine thrust" becomes
  "output". Put "thrust" back on the list of words that must not appear on screen and test it.
- Remove every `MOCK` tag and the marker `[wording pending Sanzhar]`.
- Status line, exactly (the same one is on the slides and the handout):
  `Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending`
  When, and only when, a verified final result is loaded (section 5), the last two items become:
  `controller tuners implemented and evaluated on unseen cases`.
  Remove `finals deliverable: Tier 1 only` (an internal code).
- Next to every chart or number that comes from practice data: `dev split · illustrative · not evidence`.
  The "Make it harder" sliders change the conditions, so their label is
  `what-if · illustrative · not evidence`.
- No internal codes and no insider words on screen (see AGENT-RULES section 5). Grep the rendered text.
- Progress rows on the Overview, in this wording (the slides use the same):
  `Test bench built` (on) · `Rules written, not signed` (half) · `Final comparison not run` (off).
  With a verified final result: `Final comparison run, once, on unseen cases` (on). Do not claim that the
  team has accepted or signed anything.

### 3. The bench ("Break the controller"): an illustration, not a comparison
- No comparative verdict and no numbers that compare two controllers. No table of scores side by side.
- Controllers a visitor can pick in jury mode: `Legacy controller (unchanged)` and `Your own settings`.
  The two "Computer search" controllers (grid, CEM tuned on practice data) are not offered in jury mode:
  on practice data they would read as an answer to the research question.
- After a run, one plain sentence about what happened in THAT run, computed from the real numbers
  (for example whether the output reached the target and stayed there, and after how many steps).
  One controller, no "better than".
- The Mars example stays as a live illustration: the caption
  `Illustrative example. The mission is not simulated; only the controller's response is real.`
  is always visible on it, and it shows no who-is-better numbers (remove lines of the kind
  "B wasted 3.1× as much thrust"). 
- The bench verifies its browser calculation against Python and blocks on a mismatch; verdict text lives
  both in `backend/verdict.py` and in `ui/assets/bench.js`. Change both sides together and keep that
  self-check working.

### 4. "Try to cheat" (the Tamper check screen) — the main new thing
A juror must be able to do this alone in under 30 seconds, in two or three clicks:
1. The screen shows a sealed demo copy of the saved practice run (a temporary copy, as `tamper.py`
   already makes; never the real `results/` folder; keep the existing refusal to edit anything under
   `results/`).
2. The juror picks ONE saved value (a small table of a few saved numbers is enough) and types any other
   number, or uses a one-click "change it for me".
3. They press one button. The project's own file check runs on the edited copy (the same check as
   `python -m fusionmind.cli verify --summary <dir>`; `tamper.py` already calls it) and the screen says, in
   plain words: rejected, which file no longer matches its fingerprint, what was changed (old value →
   new value), and how long the check took.
4. One control puts the sealed copy back. Checking the unchanged copy says "accepted".
Also:
- Keep the honest limit sentence that is already on the screen (someone who also rewrites the summary and
  the fingerprints passes this check; the project's change history would still show the edit).
- If it is cheap, add the load checks the science owner asked for (`Integration.md` line 11): manifest
  schema version "3", split "dev", split id 0, `code_dirty` false, folder name equals run id.
- The title and one sentence must tell a non-specialist what to do. Suggested title: `Try to cheat`.
  Suggested first line: `What you're looking at: a saved practice run, sealed with fingerprints. Change one number and see if the check notices.`
- No who-is-better number anywhere on this screen. The values offered for editing are raw saved values of
  single practice runs; do not show two controllers' scores side by side in a way that reads as a ranking
  (showing the cases of ONE controller is the simplest way).

### 5. The slot for the real result (off now)
- While no verified final result exists: no "Results" item in the top bar, `?screen=results` opens the
  Overview, no comparative verdict anywhere, and opening the Overview does not touch tune or test paths
  more than the existing loader needs to decide "no result yet".
- When exactly one final-test run exists and passes the existing verification in `backend/results.py`,
  the result screen appears by itself (that is the "switch": the file, not a setting). It shows ONLY the
  primary comparison, in plain words, about tracking error only:
  - numbers read from the run's `summary.json`, entry `comparisons` with `block == "E-P"`,
    `variant == "0"`, `contrast == ["C", "B2"]`, metric `iae`: `n`, `median_delta`, `ci95` (two ends, each
    may be the string `"-unbounded"` / `"+unbounded"`), `failures.left_only_failed` (cross-entropy only),
    `failures.right_only_failed` (grid only), `failures.both_failed`. Negative `median_delta` favours
    cross-entropy search. Distinguish missing, failed and N/A; never infer a paired difference from pooled
    medians.
  - one outcome sentence, chosen by this rule, tested in the listed order (c = cross-entropy-only
    failures, b = grid-only failures, j = both failed, n = cases, L and U = the ends of the 95% interval,
    margin = 0.5, cap = 5% of n):
    1. c + j > cap or b + j > cap → `unclear` (name which search exceeded the failure cap);
    2. L or U missing or unbounded → `unclear`;
    3. U < −margin and c ≤ b → `cross-entropy search gave lower tracking error`;
    4. L > +margin and b ≤ c → `grid search gave lower tracking error`;
    5. L > −margin and U < +margin → `no practical difference in tracking error`;
    6. otherwise → `unclear`.
    Keep margin and cap as two named constants in one place with the comment: "from the team's rule
    proposal of 2 December 2026; check against the signed rules before the result is shown". These exact
    outcome sentences are also used on the slides; keep them word for word:
    - `Cross-entropy search gave lower tracking error than the equal-budget grid search.`
    - `The equal-budget grid search gave lower tracking error than cross-entropy search.`
    - `No practical difference in tracking error between the two searches.`
    - `The test does not settle the question.`
  - under the sentence: the numbers (median paired difference, 95% interval, cases, failed runs for each
    search), and the line `One final test, on unseen cases. Tracking error only.`
- You cannot and must not look for a real final-test folder. Test this slot only with fixture folders that
  your tests build in pytest's temporary directory, using the production field names. There is a labelled
  synthetic example of the summary format in the package
  (`04-Dashboard-handoff\SYNTHETIC\SYNTHETIC-DEMO-DATA-summary.json`): read it for the field names only;
  the dashboard must never load it.
- Read how `backend/results.py` and `views/results.py` already model this (states, verification) and
  adapt them; do not write a second loader.

### 6. Tests, lint, visual check
- `dashboard/tests` must stay green; add tests for: default mode, banned words including "thrust",
  no `MOCK`/`pending Sanzhar` in rendered text, status line in both states, bench offers only the two
  controllers and prints no comparison, Mars caption present, the cheat flow (edit → rejected, untouched
  → accepted, reset, refusal under `results/`, speed well under 30 s), result slot off without a result,
  result slot with a fixture for each of the four outcomes plus a failing verification.
- Where an existing dashboard test pins old wording, update it to the new wording and list every such
  test in your report (name, what changed, why). Do not weaken what a test protects.
- Run from the worktree root: dashboard tests (`-m pytest dashboard/tests -p no:cacheprovider -q`),
  the core tests of this branch once at the end (`-m pytest -p no:cacheprovider -q`, about 4 minutes,
  with the lock), `ruff check --no-cache .` and `ruff format --check --no-cache .`. Report real counts.
- Visual check with the running app at 1366×768 and 1920×1080 (take the lock for the whole
  server-plus-browser session, release it after):
  - start: `C:\Projects\FusionMind\.venv\Scripts\python.exe dashboard\run.py --port 8502 --headless`
    from the worktree with `PYTHONPATH=<worktree>;<worktree>\src` (never without `--headless`: it would
    open the owner's browser). Health: `curl.exe -s -m 3 http://localhost:8502/_stcore/health`.
    If port 8502 is taken, use another free port; never stop someone else's server. Restart the server
    after any change under `dashboard/ui`, `dashboard/backend`, `dashboard/views` (assets are cached).
    Stop only the process you started, by PID.
  - Playwright lives in another venv: `C:\Projects\fm-tools\venv\Scripts\python.exe` (headless Chromium;
    run with `-I -B`). Save screenshots to your scratch folder and LOOK at every one with the Read tool.
  - The existing checker `dashboard/design/final/check_app.py` expects the app on port 8501 unless it has
    an option; if you run it, give it `--out <scratch file>` (its default overwrites a tracked file).
    Update it only as far as the new wording needs.
  - Review the screens with the three skills: `design-critique`, `ux-writing`, `web-design-guidelines`
    (Skill tool; if it is not available to you, read
    `C:\Projects\FusionMind\.claude\skills\<name>\SKILL.md` and apply it). Fix what they find.
    Also try two laptop sizes that are not in the checker's table (about 1366×650 and 1536×740).
- Update the docs briefly: `dashboard/README.md` (what jury mode is, how to run, the cheat flow, how the
  result slot switches on), `dashboard/EXPLAIN-RU.md` (short plain Russian for the owner), append to
  `dashboard/design/DECISIONS.md` and note in `dashboard/design/GAPS_FOR_SANZHAR.md` which items this
  closes and which still need the science owner (the Mars picture conflicts with the project's rule
  against vehicle imagery: the owner decided to keep it as an illustration; say so plainly).

## Order of work and stop rule
1. Words, labels, status line, progress rows, hide Results and the comparison (sections 1, 2, 3, 5 "off").
2. Try to cheat (section 4).
3. Result slot "on" with fixtures (section 5).
4. Visual check and the three skill reviews; docs; report.
Commit nothing. If time runs out, a smaller, fully tested state beats a larger broken one: say exactly
what is missing. Write the report even if you stop early.
