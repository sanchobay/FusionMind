# Backend review (round 3)

Reviewer: Claude, 2026-12-06. Scope: everything under `dashboard/` that is not design material: `app.py`, `run.py`, `backend/`, `views/`, `ui/`, `tests/`. The code came from `m6-dashboard.patch` (written by the manager bot). I read every file and now own it. The core (`src/`), configs, protocol, results and CI were not changed.

## Verdict

The backend was sound where it matters: it calls the core only through its public API, it runs the dev split only, and the tamper demo never writes outside a temporary folder. I kept that code. I fixed four real defects, removed the A1 page layer that direction B replaces, and added the one new backend module the bench needs.

## What I checked, and the result

| Question | Result | Where |
|---|---|---|
| Simulation wrapper correct? | Yes. A fresh controller per run (PID is stateful), core constructors validate every what-if value, metrics come from the core's `measure`. | `backend/episodes.py`, `backend/whatif.py` |
| Dev split only? | Yes. `require_dev` refuses any other key; the core's `sample_episode` and `PIDObjective` refuse too. A test fails if any dashboard file names a protected operation or builds a tune/test path. | `backend/episodes.py`, `tests/test_guards.py` |
| Four result states right? | Yes. NO_RESULTS (no run), INFRA_ONLY (fallback tag, no run), EVIDENCE (exactly one run, all checks pass), INVALID (any failure, or more than one run). No number is shown outside EVIDENCE. | `backend/results.py`, `views/results.py` |
| Eight checks right? | Yes, in this order, stopping at the first failure: manifest format, split is test, code not dirty, lock hashes present, marked as evidence, attempt started and completed in the journal, file hashes match, summary recomputes from the episodes. Two crash paths fixed (below). | `backend/results.py` |
| Tamper only on a temporary copy? | Yes. The committed dev run is copied into `tempfile.TemporaryDirectory`; `edit_cell` and `cover_tracks` refuse any path under `results/`; the outcome reports "committed files unchanged" and "temporary copy deleted" from real checks. | `backend/tamper.py` |
| Does anything read `results/tier1-v1/test`? | Only the results loader, by design: showing the one committed held-out run is its job. The folder does not exist today, so nothing is read. Tests can no longer reach it (below). See the open question. | `backend/results.py`, `tests/conftest.py` |
| Network? | None. No HTTP client is imported. `subprocess` is used twice, for read-only `git` (`rev-parse` for a tag, `status --porcelain` for one folder). On the running app: 0 requests to another host. | `backend/results.py`, `backend/tamper.py` |
| New runtime dependencies? | None. Streamlit, NumPy and the standard library only. Playwright stays outside the project (`C:\Projects\fm-tools\venv`). | — |

## Defects fixed

1. **A damaged attempts journal crashed the Results screen.** A cut-off or non-JSON line in `ATTEMPTS.jsonl` raised out of the loader instead of failing check 6. Now it is a failed check with the message "ATTEMPTS.jsonl cannot be read", so the state is INVALID and no number is shown. Tests added.
2. **A manifest that is valid JSON but not an object crashed the loader** (`AttributeError`). Now check 1 fails. Test added.
3. **Tests could read a held-out run once one exists.** Three tests called the loader on the real `results/` folder. `tests/conftest.py` now has an always-on fixture: if `results/<suite>/test` exists, a call that would read it gets the NO_RESULTS view instead, and only the folder's existence is checked. `views/overview.py` now calls the loader through the module, so the fixture also covers it.
4. **Patch base mismatch.** The patch was made on a newer core. `tests/conftest.py` read `runtime.POLICY`, which this branch's core does not export; it now falls back to the literal policy name. A helper in `test_results_loader.py` picked a file instead of the run folder on Windows (listing order); fixed.

Smaller corrections:
- The status line was stale ("optimization-based tuning: not yet implemented"). It is now one constant with the round-3 placeholder wording and the "[wording pending Sanzhar]" mark (`backend/claims.py`).
- The banned-word list had phrases only. `FORBIDDEN_WORDS` adds the single words of UI_RULES R-08; a test scans everything a visitor can read.
- `run.py` carried literal colours for Streamlit's theme flags. They now come from `ui/tokens.py`, the only place with colours.

## Kept as it was

`backend/episodes.py`, `backend/whatif.py`, `backend/tuning.py`, `backend/tamper.py`, `backend/paths.py` and the loader's logic in `backend/results.py`; `tests/test_simulation_backend.py`, `tests/test_tamper.py` and the loader tests.

## Added

- `backend/bench.py`: the data for the bench. Four dev step samples, the four controllers with their real gains, five faders bounded by the what-if ranges, and 28 reference runs made by `whatif.run_whatif`. The browser copy of the simulator must reproduce these runs exactly before it may show a number. `tests/test_bench.py` checks the reference runs against the backend bit for bit.
- `ui/` (tokens, theme, kit, drawings, page frame) and the four views of direction B.

## Removed

The A1 page layer that direction B replaces: `ui/svg.py`, `ui/svgimg.py`, the old `ui/streamlit.css`, `views/common.py`, `views/simulation.py`, `views/controller_settings.py`, `views/optimization.py`, `qa/shoot_app.py`.

## Left alone, on purpose

- `backend/assumptions.py` (the assumptions table from the typed config) and `tuning.mean_iae` / `tuning.best_so_far` are not used by the four screens. They are correct and covered by tests, and a method page may need them, so they stay.
- `tamper.cover_tracks` levels 1 and 2 (a forger who also rewrites the summary and the hashes) are not offered on screen. Level 2 passes the file check, which is true and is said on the Tamper check screen in one sentence.
- `whatif.run_whatif` does not catch the core's error for a non-finite command. The fader ranges and gain bounds cannot produce one (the actuator limits keep the plant bounded); if a future range could, the app would fail at start rather than show a wrong trace.
- The loader runs `git rev-parse` on each render of Overview and Results. It is quick and keeps the state current; not cached.

## Tests

| Suite | Before | Now |
|---|---|---|
| `pytest dashboard/tests` | 48 passed | 72 passed (2026-12-06 22:25, after the last change to the app) |
| Core suite (`pytest`) | 296 passed | 296 passed (2026-12-06 22:29; the core code was not touched) |

The dashboard tests are not part of the core suite's `testpaths`, so the two numbers do not overlap.

## Open question

**Who may make the dashboard read the held-out run?** Today the loader reads `results/<suite>/test` whenever a run is there, for anyone who starts the app, including an agent. AGENTS.md says that folder needs human permission. Recommendation: keep the loader as it is (the Results screen exists to show that run, and hiding a committed result behind a switch would make the screen say "no result yet" when one exists), and add one sentence to AGENTS.md: "starting the dashboard after G4 shows the committed held-out run; agents do not start it without a person's request".

## Round 4 addendum (clarity)

The round-3 review above still holds. Round 4 changed words and the bench's display; in the backend it added one module and a few fields. The core (`src/`), the protocol, the optimizers and the configs were not touched.

**Added**

- `backend/verdict.py`: the sentence the bench shows after a run, computed from that run's numbers. The first sentence compares the total error (IAE): under 10% apart is "About the same", a failed run loses, two failed runs have no winner. The second sentence, when there is something to say, compares the swing past the new target and whether each run settled, and opens with "Before the disturbance, " when the run had one (the overshoot is measured before it). A swing the table prints as 0.0% reads "did not swing past"; one under half a percent beside a real one reads "barely swung past", with no ratio. `wasted()` gives the one relative line of the Mars example from the same two totals. The thresholds are three named constants at the top of the file.
- The browser has a line-by-line copy of that rule (`ui/assets/sim.js`). It is held to the Python one three ways: 84 reference sentences in the page's own self-check on every load, the parity sweep of `check_app.py` (720 sentences), and `tests/test_verdict.py`, which runs both on more than a thousand made-up score pairs and requires that every branch of the rule is reached.

**Changed**

- `backend/bench.py`: each reference case carries `pushed` (whether a disturbance was applied inside the scored window) and the verdict for every ordered pair of its controllers; each fader carries its one-line hint. `run_case` is still the only place a bench run is computed in Python.
- `backend/episodes.py`: a practice run has a plain name ("practice run 1"), used wherever the screen names it.
- `backend/claims.py`: the plain names of the controllers ("Legacy controller (unchanged)", "Classic formula", "Computer search (grid)", "Computer search (CEM)", "Your own settings"), the captions and "What you're looking at" sentences, and `plain_reason()`: a failure reason of the core is shown through a plain form, or as "Failed check: " with the check's plain label, never raw.

**Checked**

- `tests/test_bench.py::test_without_a_disturbance_the_bench_gives_the_saved_practice_runs`: with the disturbance fader at zero the bench returns the saved numbers of the practice run. That is why Tamper check can say that its 11.5517 is the same run "as saved (no added disturbance)".
- No number on any screen is typed in: the verdict, the bars of the Mars example and the score table read the same run object. `tests/test_verdict.py::test_reference_verdicts_follow_the_run_numbers` and the checker's "verdict line = the numbers of that run" hold that.

**Tests after round 4** (2026-12-07 03:13)

| Suite | Round 3 | Round 4 |
|---|---|---|
| `pytest dashboard/tests` | 72 passed | 133 passed |
| Core suite (`pytest`) | 296 passed | 296 passed (core untouched) |

**Still open:** the question above (who may make the dashboard read the held-out run) is unchanged. `backend/assumptions.py` and the two tuning helpers are still unused by the four screens.
