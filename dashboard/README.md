# FusionMind dashboard

Offline Streamlit app on top of the public `fusionmind` API. It never changes the core
and never runs protected (tune/test) work. Its look is direction B "Bench instrument"
(`design/DECISIONS.md` D-031..D-041). Round 4 (D-042..D-056) made it plain to read. The jury
mode (D-057..D-065) makes it safe to show to a jury: one controller on the bench, no result
screen and no comparison of the two searches, and a "Try to cheat" screen. A short guide in
Russian for showing it is in `EXPLAIN-RU.md`.

Run from the repository root, after the usual `.venv` setup:

    .venv\Scripts\python.exe dashboard/run.py            # or dashboard/run_dashboard.ps1 / .sh

Then open http://localhost:8501. A screen and a theme can be opened by address:
`?screen=overview|break|tamper&theme=light|dark`. `?screen=results` opens the result screen
in the developer view only; in the jury view it opens the Overview, as any unknown screen does.

Tests: `.venv\Scripts\python.exe -m pytest dashboard/tests -p no:cacheprovider` (not in CI
`testpaths`; see `design/GAPS_FOR_SANZHAR.md` item 1).

## Two views, one switch

- **Jury view (the default).** What a visitor sees. Nothing needs to be set.
- **Developer view.** Set `FM_DASHBOARD_MODE=developer` before the app starts. It keeps the
  earlier bench (two channels, the two search-tuned controllers of the practice data, the
  paired sentence, the score table and the Mars example) and the Results screen in every
  state. It is for work
  on the code, never for a visitor: on practice data a comparison of the two searches would
  read as an answer to the research question.

The switch is `backend/mode.py` (`mode.jury()`); `tests/test_jury_mode.py` proves that the
default is the jury view.

## The screens of the jury view

Every screen opens with its name and one sentence, "What you're looking at: ...". The bottom
line is the status line, word for word as on the slides and the handout:
`Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending`.

- **Overview**: opens with the team's main line, word for word: "A fair, checkable way to
  compare two methods of tuning a controller, shown on a one-equation model." Then three lines
  (the system, the test, why it matters), where the study stands (`Test bench built`,
  `Rules written, not signed`, `Final comparison not run`), one orange key to the bench, the
  loop under test in plain labels and a small panel, "Assumptions and claims" (`claims.LIMITS`):
  one dimensionless quantity, no plasma, reactor or engine; what is claimed and what is not;
  exact repeats checked on one computer only; the safeguards of the unseen cases rest on
  procedure.
- **Break the controller**: the bench. One controller at a time: `Legacy controller (unchanged)`
  or `Your own settings`. A scope (axis "output, dimensionless") and an output gauge driven by
  the simulator, five "make it harder" faders (label `what-if · illustrative · not evidence`),
  one orange key. After a run, one sentence about that run, computed from its own numbers (did
  the output reach the target, after how many steps, did it stay), and a "play again" key. No
  second controller, no table, no comparison, no picture of a mission. Practice numbers carry
  `development practice run · illustrative · not evidence`.
- **Try to cheat**: see below.
- **Result screen**: none, verified result or not; see "The result slot".

## Try to cheat

The file check of the science owner's live-demo checklist ("File integrity demonstration
review", 8 December 2026), in its order, one orange key per step (`backend/tamper.Demonstration`):

1. "Check an unchanged copy": a fresh copy of the practice run's two listed files
   (`episodes.csv`, `summary.json`) matches the reference: "Unchanged practice copy: matches the
   reference."
2. "Add one newline to the episode file": a second copy, one newline appended to its
   `episodes.csv`: "Change detected in a practice file", "Edited practice copy: episode file
   fingerprint mismatch.", the fingerprint recorded and the one found, and the checklist's
   sentence, word for word (`claims.CHECK_SAY`).
3. "Make the episode file unreadable" and 4. "Remove the episode file": "Verification could not
   finish: the episode file cannot be read." / "... is missing." No match is reported.
5. "Restore the copy from the original": "Restored practice copy: matches the reference." The
   temporary folder is deleted. "Start again" goes back to the start.

The reference is the practice run's `manifest.json`, copied once into the temporary folder,
apart from the copies, and never written again; every step shows its fingerprint and that it is
unchanged, and the start shows whether the saved run is the same as in the project's history
(read-only `git status`). The check compares the SHA-256 fingerprint of each file the reference
lists with the value there (the core's `validate_manifest` and `digest`, as in
`provenance.verify_payloads`, but with the manifest kept apart and every file reported). The
saved run under `results/` is only read, to make the copies; its files are fingerprinted at the
start and after every step. Each step prints one line to the terminal (folder, each file's state
and SHA-256, the reference's SHA-256): the record for a rehearsal. An unreadable file is made by
removing read permission (macOS, Linux); where that does not stop a read (Windows), a folder
takes the file's place. A demonstration left half-way (page reloaded or closed) leaves its
folder, practice copies only, in the system's temporary folder. The scope of the check is under
the display, always: `claims.CHECK_SCOPE`.

## The result slot

The result screen is in the developer view only. There the file is the switch, not a setting:
the screen shows a result by itself when exactly one final-test run exists under
`results/<suite>/test/`, passes the loader's eight checks (`backend/results.py`) and holds the
primary comparison (block E-P, contrast cross-entropy search against the equal-budget grid
search, tracking error). Then the last row of "where the study stands" reads `Final comparison
run, once, on unseen cases`, and the developer view's status line ends `controller tuners
implemented and evaluated on unseen cases`. The jury view never shows that screen or any
result: its Overview row says the comparison was run and "Its result is not shown in this
view.", and its status line keeps `experiments pending`. A record that fails a check is never
shown; the Overview then says `Final comparison: the saved record failed a file check`.

The screen shows one of four fixed sentences, chosen by `results.decide` from the run's
`summary.json` (median paired difference, its 95% interval, failed runs of each search), the
numbers behind it, and `One final test, on unseen cases. Tracking error only.` `MARGIN` and
`FAILURE_CAP` in `backend/results.py` come from the team's rule proposal of 2 December 2026:
check them against the signed rules before a result is shown. Tests build made-up runs in
pytest's temporary folder only (`tests/test_result_slot.py`); the app never looks for one.

## Layout

- `app.py`: page frame, top bar, one screen, nameplate. `run.py`: launcher (offline flags).
- `backend/`: no Streamlit here.
  - `mode.py`: the one switch between the jury view and the developer view.
  - `episodes.py`: dev-only simulation wrapper. `whatif.py`: the stress changes.
  - `tuning.py`: grid search vs cross-entropy search at an equal budget, dev in-sample (developer view).
  - `bench.py`: data for the bench, including reference runs the browser must reproduce.
  - `verdict.py`: the sentence about a run (and, in the developer view, the paired sentence).
  - `results.py`: the results loader, its eight checks and the decision rule of the result screen.
    `tamper.py`: the file check of Try to cheat, step by step in a temporary folder.
  - `claims.py`: title, status line, labels, outcome sentences, plain names, banned wording.
- `ui/`: the kit.
  - `tokens.py`: the only place with colours; fonts and scales. `theme.py`: builds the page CSS and the bench document.
  - `kit.py`: lamps, labels, seal stamp, nameplate. `art.py`: the line drawings. `page.py`: top bar and state.
  - `assets/`: `kit.css`, `screens.css`, `streamlit.css`, `motion.css`; the bench (`bench.html`, `bench.css`,
    `bench.js`) and `sim.js`, the browser copy of the core simulator.
- `views/`: one thin module per screen; `registry.py` lists them.
- `static/`: bundled fonts (Barlow, Martian Mono, SIL OFL with licence texts) and the favicon.
- `tests/`: backend, bench payload, sentence rules, app smoke tests (wording included), static
  guards, the jury view, the result slot.
- `design/`: decisions, UI rules, gaps for Sanzhar, the earlier mockup and variants, and
  `final/` (live-app check script, its results from round 4, the review; `final/round3/` keeps
  the round-3 pictures and video of the removed flight view).

## How the bench stays honest

The faders run in the browser, so no value has to return to Python and no custom component is
needed. `ui/assets/sim.js` is a line-by-line copy of the core's recurrence, the what-if rules,
the metrics, the sentence rules and the input hash. On every load it repeats the reference runs
made by `backend/bench.py` with the real simulator and shows numbers only if every trace, every
input fingerprint and every sentence is identical; otherwise the bench is blocked and says so.
`tests/test_bench.py` keeps the reference runs equal to the backend's output and
`tests/test_verdict.py` runs the browser copy in Node when Node is installed.

## Checking the running app

Playwright is kept outside the project's lock file (`C:\Projects\fm-tools\venv`). With the app
running (here on port 8502):

    C:\Projects\fm-tools\venv\Scripts\python.exe dashboard/design/final/check_app.py --base http://localhost:8502 --out <a scratch file>

Always give `--out`: its default overwrites the tracked `design/final/check-results.json`.
At 390, 1024, 1280, 1366, 1440 and 1920 wide (1280x720 stands for windows that must scroll), in
both themes, it measures console errors, requests to another host, overflow, one viewport on
desktop sizes, target sizes, contrast, text size, the practice labels, banned wording and study
jargon, one h1 and one "What you're looking at" sentence per screen; on the bench that no block
of the display runs over its neighbour, the sentence against the run's numbers, the gauge
against the simulator output, the dimensionless axis, and the Mars example (developer view; in
the jury view, that the bench has none); on Try to cheat the five steps in order, with the
canon sentences and the scope; keyboard use and reduced motion. It reads from the
running app which view it is. `--shots DIR` saves screenshots for the reviewer's eyes.

## Switches

- `FM_DASHBOARD_MODE=developer`: the developer view (see above). Default: the jury view.
- `FM_DEMO_STATES=1` plus `?demo=infra|invalid|evidence`, developer view only: design preview of
  the other Results states, stamped as a preview, with placeholders instead of digits.
