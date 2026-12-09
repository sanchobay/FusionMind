# FusionMind M6 dashboard

Offline Streamlit app on top of the public `fusionmind` API. It never changes the core
and never runs protected (tune/test) work. Its look is direction B "Bench instrument"
(`design/DECISIONS.md` D-031..D-041). Round 4 (D-042..D-056) made it plain to read: no
vehicle drawings, a thrust gauge, a verdict line, plain words. A short guide in Russian for
showing it to the jury is in `EXPLAIN-RU.md`.

Run from the repository root, after the usual `.venv` setup:

    .venv\Scripts\python.exe dashboard/run.py            # or dashboard/run_dashboard.ps1 / .sh

Then open http://localhost:8501. A screen and a theme can be opened by address:
`?screen=overview|break|results|tamper&theme=light|dark`.

Tests: `.venv\Scripts\python.exe -m pytest dashboard/tests` (not yet in CI `testpaths`;
see `design/GAPS_FOR_SANZHAR.md` item 1).

## The four screens

Every screen opens with its name and one sentence, "What you're looking at: ...".

- **Overview**: three lines (the system, the test, why it matters), where the study stands,
  the loop under test in plain labels, one orange key to the bench.
- **Break the controller**: the bench. A scope and two thrust dials (A solid, B dashed) driven
  by the same simulator output, two controller pickers, five "make it harder" faders, one orange
  key. Each press runs a practice run for both controllers on identical inputs, states a verdict
  computed from that run ("B did better: ...", "About the same: ...") and ends sealed (the input
  fingerprint is recomputed and compared). A second display, "Example: a mission to Mars", flies
  one craft on the same run: illustration only, relative figures only. Every number is tagged
  "MOCK · practice data, not the final result".
- **Results**: one of four states (NO_RESULTS, INFRA_ONLY, EVIDENCE, INVALID) with the eight
  checks as lamps, then the method in four lines. No number outside EVIDENCE; without a run,
  one line says what will appear here and when.
- **Tamper check**: one key alters one number in a temporary copy of the saved practice run;
  the check rejects it and the seal turns red. Reset restores the start.

## Layout

- `app.py`: page frame, top bar, one screen, nameplate. `run.py`: launcher (offline flags).
- `backend/`: no Streamlit here.
  - `episodes.py`: dev-only simulation wrapper. `whatif.py`: the stress changes.
  - `tuning.py`: grid search vs CEM at an equal budget, dev in-sample.
  - `bench.py`: data for the bench, including reference runs the browser must reproduce.
  - `verdict.py`: the verdict sentence of a run and the relative line of the Mars example.
  - `results.py`: the four Results states and the eight checks. `tamper.py`: tamper demo on a temporary copy.
  - `claims.py`: title, status line, captions, plain names, banned wording. `assumptions.py`: parameter table (unused today).
- `ui/`: the kit.
  - `tokens.py`: the only place with colours; fonts and scales. `theme.py`: builds the page CSS and the bench document.
  - `kit.py`: lamps, MOCK tag, seal stamp, nameplate. `art.py`: the line drawings. `page.py`: top bar and state.
  - `assets/`: `kit.css`, `screens.css`, `streamlit.css`, `motion.css`; the bench (`bench.html`, `bench.css`,
    `bench.js`) and `sim.js`, the browser copy of the core simulator.
- `views/`: one thin module per screen; `registry.py` lists them.
- `static/`: bundled fonts (Barlow, Martian Mono, SIL OFL with licence texts) and the favicon.
- `tests/`: backend, bench payload, verdict rules, app smoke tests (wording included), static guards.
- `design/`: decisions, UI rules, gaps for Sanzhar, the earlier mockup and variants, and
  `final/` (live-app check script, its results, the review; `final/round3/` keeps the round-3
  pictures and video of the removed flight view).

## How the bench stays honest

The faders run in the browser, so no value has to return to Python and no custom component is
needed. `ui/assets/sim.js` is a line-by-line copy of the core's recurrence, the what-if rules,
the metrics, the verdict rules and the input hash. On every load it repeats the reference runs
made by `backend/bench.py` with the real simulator and shows numbers only if every trace, every
input fingerprint and every verdict sentence is identical; otherwise the bench is blocked and
says so. `tests/test_bench.py` keeps the reference runs equal to the backend's output and
`tests/test_verdict.py` runs the browser copy in Node when Node is installed.

## Checking the running app

Playwright is kept outside the project's lock file (`C:\Projects\fm-tools\venv`). With the app
running on port 8501:

    C:\Projects\fm-tools\venv\Scripts\python.exe dashboard/design/final/check_app.py

At 390, 1024, 1280, 1366, 1440 and 1920 wide (1280x720 stands for windows that must scroll), in both themes, it measures console errors, requests to
another host, overflow, one viewport on desktop sizes, target sizes, contrast, text size, MOCK
labels, banned wording and study jargon (none outside "advanced"), one h1 and one "What you're
looking at" sentence per screen; on the bench that no block of the display runs over its
neighbour (the hardest case with the longest names included), the verdict against the run's
numbers, the gauge against the simulator output, the Mars example (no label over another, no
mission figure), keyboard use and reduced motion. It writes `design/final/check-results.json`. `--shots DIR` saves
screenshots for the reviewer's eyes; there is no video.

## Switches

- `FM_DEMO_STATES=1` plus `?demo=infra|invalid|evidence`: design preview of the other Results
  states, stamped as a preview, with placeholders instead of digits. Off by default.
