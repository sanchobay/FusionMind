# Report of helper `explore` (task WIS-13, brief `exploratory.md`), 2026-12-08

Worktree `C:\Projects\FusionMind-wt\feature\exploratory-tuners`, branch `feature/exploratory-tuners`,
HEAD `6de9fde` (unchanged). Nothing is committed or staged. Not blocked.

## 1. Done

- New sibling package `src/fusionmind_exploratory/` and three new test files. No existing file is changed.
- **Search** (`bayes.py`, 207 lines): `BayesSearch`, a frozen dataclass with `name = "exploratory_bayes"`
  and the core contract `tune(objective, bounds, budget_candidates, seed) -> TuningResult`. Every
  candidate goes through the core's `CandidateBudget`; the selection is the core's own tie rule.
  Gaussian process with a Matern 5/2 kernel, one length scale taken from (0.1, 0.2, 0.4, 0.8) by marginal
  likelihood, Cholesky with jitter (tried at 1, 10, 100, 1000 times the jitter), standardised scores,
  expected improvement on 256 seeded random candidates plus 24 points near the lowest score. One
  evaluation per step, exactly the budget. numpy only (`math.erfc` for the normal distribution).
- **Models** (`plants.py`): `SecondOrderPlant(beta)` and, since everything else was green,
  `SoftLimitPlant(scale)`. Both follow the core `Plant` protocol and run in the core runner through its
  `plant=` argument, so no new runner was needed.
- **Illustration** (`illustrate.py`, `__main__.py`): `python -m fusionmind_exploratory --out <folder>
  [--budget 48] [--seed 1]`. Dev split only, through the core's guarded sampler and objective. Four files,
  each with the label `exploratory · dev split · not evidence` (top comment line of each CSV, leading
  field of each JSON, and the line printed before anything else).
- **README** inside the package (one page), with `[reference to be added by the paper author]`.
- **Tests**: 94 new (44 search, 36 models, 14 illustration).
- The real run is in `C:\Projects\FusionMind-presentation\v3\_tools\build\explore\illustration\`.
  Read the CSV files with `pandas.read_csv(path, comment="#")`.

## 2. Files

From `git status --porcelain --untracked-files=all` (all untracked, shown here as added):

```
A src/fusionmind_exploratory/README.md
A src/fusionmind_exploratory/__init__.py
A src/fusionmind_exploratory/__main__.py
A src/fusionmind_exploratory/bayes.py
A src/fusionmind_exploratory/illustrate.py
A src/fusionmind_exploratory/plants.py
A tests/test_exploratory_bayes.py
A tests/test_exploratory_illustration.py
A tests/test_exploratory_plants.py
```

No `M` line. `git diff --stat` and `git diff --cached --stat` print nothing.

## 3. Engineering verification

All commands from the worktree root, with `PYTHONPATH=<worktree>\src`, `PYTHONDONTWRITEBYTECODE=1`,
interpreter `C:\Projects\FusionMind\.venv\Scripts\python.exe` (written `PY` below).

| Command | Actual result |
|---|---|
| `PY -m pytest -p no:cacheprovider -q tests/test_exploratory_bayes.py` | `44 passed in 0.53s` |
| `PY -m pytest -p no:cacheprovider -q tests/test_exploratory_plants.py` | `36 passed in 0.60s` |
| `PY -m pytest -p no:cacheprovider -q tests/test_exploratory_illustration.py` | `14 passed in 0.80s` |
| the three files together | `94 passed in 1.65s` |
| full suite, once, under the lock: `PY -m pytest -p no:cacheprovider -q` | `425 passed in 250.90s (0:04:10)`, exit code 0 (331 existing + 94 new) |
| lock | `ACQUIRED by explore` at 16:42:08, `RELEASED by explore` after the run (16:46:19) |
| `PY -m ruff check --no-cache .` | `All checks passed!` |
| `PY -m ruff format --check --no-cache .` | `46 files already formatted` |
| `PY -m fusionmind_exploratory --out <...>\build\explore\illustration --budget 48 --seed 1` | exit code 0, `real 0m0.405s`, output below |
| the same command into a scratch folder, twice more, then `cmp` with the kept files | all four files identical |
| `PY -m fusionmind_exploratory --out <worktree>\results\exploratory-refused` (both streams into one file) | exit code 2; label line, then `the illustration never writes inside a repository's results folder`; nothing created |
| `git status --porcelain --untracked-files=all` | the nine `??` lines of section 2, nothing else |
| `git diff --stat` | empty |
| `git status --porcelain --untracked-files=all -- src/fusionmind pyproject.toml requirements-lock.txt` | empty (the new package is outside the three frozen-code paths) |
| search for `__pycache__`, `.pytest_cache`, `.ruff_cache`, `*.pyc` in the worktree | none |

Order of events, stated plainly: the full suite ran once, as asked. After it I made one small change:
the label print in `__main__.py` got `flush=True` (with a shared pipe the refusal message could appear
before the label), and one of the new tests got a few lines that check this in a child process. After
that change I re-ran the three new test files and both ruff checks (the results in the table are from
after the change) and re-ran the illustration (identical bytes). I did not run the full suite a second
time. No file outside my nine files mentions `fusionmind_exploratory` (checked with grep), so the 331
existing tests do not depend on that change.

Printed by the illustration run:

```
exploratory · dev split · not evidence
Wrote search_trace.csv, search_trace.json, model_response.csv, model_response.json to C:\Projects\FusionMind-presentation\v3\_tools\build\explore\illustration
These files illustrate practice cases only. They are not evidence.
```

Files (bytes, sha256 start): `search_trace.csv` 6196 `762994664b005b25`, `search_trace.json` 2994
`ece0f869dcabd8ab`, `model_response.csv` 26258 `c7ef3e1ccc44f61c`, `model_response.json` 3746
`6dd93d91750ba868`.

`search_trace.csv` (50 lines: label, header, 48 rows), first lines and last line:

```
# exploratory · dev split · not evidence
evaluation,chosen_by,Kp,Ki,Kd,score,lowest_score_so_far
1,initial random point,1.3283718992806162,0.5702782177955612,0.2162394190794506,14.394491552003739,14.394491552003739
2,initial random point,0.45248333025347576,0.5840755302071347,0.39818314727816656,27.976294154647068,14.394491552003739
...
9,expected improvement on the model,1.8577371608241007,0.2594255621936842,1.4959998954519842,7.09495940141883,7.09495940141883
...
48,expected improvement on the model,1.9166721600785475,0.28423759264167786,1.5,7.099438115824693,7.08432625842534
```

`search_trace.json`, first lines (it also holds budget 48, seed 1, the settings, the gain bounds, the
eight practice cases with their input hashes, `"failed_evaluations": 0`,
`"steps_without_a_model_fit": 0`):

```
{
  "label": "exploratory · dev split · not evidence",
  "what": "Trace of one exploratory search on the practice cases.",
  "note": "Illustration on practice cases only. Not evidence. One search method only. It is not part of the planned comparison of search methods.",
  "method": "exploratory Bayesian optimization with a Gaussian-process model",
  "reference": "[reference to be added by the paper author]",
```

`model_response.csv` (386 lines: label, header, 8 cases x 48 steps), first lines:

```
# exploratory · dev split · not evidence
family,sample,time,target,one_equation_model,second_order_model,soft_limit_model
step,0,0,2.0,2.0,2.0,2.0
step,0,1,2.0,2.0,2.0,1.9898157287813814
step,0,2,2.0,2.0,2.0,1.9818583447890212
step,0,3,2.0,2.0,2.0,1.9756409180686774
step,0,4,2.0,1.9986932131533215,2.0,1.9695655460513732
step,0,5,3.0,1.9966222875100386,1.9996079639459965,1.9652844833314964
```

`model_response.json`, first lines (it also holds the model equations, `beta` 0.3, `scale` 8.0, and per
case `alpha`, `K`, `delay_steps`):

```
{
  "label": "exploratory · dev split · not evidence",
  "what": "Output of the one-equation model and of two harder models for the same practice inputs under one fixed controller.",
  "note": "Illustration on practice cases only. Not evidence. This illustrates the models, not a search. All three models are simplified and dimensionless; they describe no device.",
  "file": "model_response.csv",
  ...
  "controller": {
    "kind": "PID with fixed, hand-set gains, declared in the repository",
    "Kp": 0.6,
    "Ki": 0.07,
    "Kd": 0.15,
    "derivative_filter_ratio": 10,
```

Diagnostics on synthetic test functions (seeds 0 to 79; they show how much room the test thresholds have;
not evidence, and no other search method is involved). Script kept at
`...\build\explore\scratch\exp_margins.py`:

- plain bowl, budget 40: largest distance from the minimum 0.0058 of the box width (test threshold 0.05);
- minimum outside the box, budget 24: in all 80 runs the selected point lay on the nearest edge of the
  box, within 0.023 along that edge (test threshold 0.05);
- half of the box fails: budget 30 left 4 of 80 runs farther than 0.1; budget 48 gave at most 0.075.
  The test therefore uses budget 48 and 0.15. The README states this limit.

## 4. Not done / known limits / risks

Not done:

- No commit, no stage, no push (by the rules).
- No second run of the full suite after the last small change (see section 3).
- The search was not run on the harder models. `CandidateBudget` always simulates with the core's
  one-equation model, and the brief forbids copying it. The harder models are shown under one fixed
  controller only.
- Not run on macOS (CI will). Identical logs were checked on this PC only: same process (tested), and
  separate processes (identical file bytes). The README says "on the same machine".
- No reference for the method. The README and the JSON hold `[reference to be added by the paper author]`.

Decisions I took where the brief left room, or where the code differed from the brief:

1. No new runner: the core `run_episode(inputs, controller, *, dt, plant=None)` takes any plant.
2. "Read it through the core's config loader": the core has no loader function for the controllers file.
   Its evaluator reads the file with `tomllib` and builds `PIDConfig(N=ratio, **block)`. I do the same
   (paths from `fusionmind.protocol.config_paths`, ratio from `load_tier1_config`), and a test compares the
   result with what the core's evaluator builds for `pid_fixed`. The file is not edited.
3. Practice batch for both outputs: all 8 dev cases (4 step, 4 pulse).
4. Illustrative choices of mine, marked as such in code and JSON: gain bounds Kp 0.1 to 2.5, Ki 0 to 0.6,
   Kd 0 to 1.5 (the bounds of the dashboard demo; the project has not fixed its bounds), `beta` 0.3,
   `scale` 8.0, and the search settings (8 initial points, 256 candidates, the four length scales,
   jitter 1e-6).
5. "Perturb it deterministically" is done as: take the next candidate in the ranked order whose gains were
   not tried yet. A repeat can happen only when every candidate of a step was already tried (tested with a
   box of 8 representable settings).
6. The fallback is recorded in the core's `iteration` column of the candidate log: 0 initial random point,
   1 chosen with the model, 2 random point after a failed model fit. This column means something else for
   the core tuners. No fallback occurred in the illustration run (`steps_without_a_model_fit` is 0); a
   test forces one.
7. A budget below `initial_points` (default 8) is refused before any evaluation. A caller with a smaller
   budget must build `BayesSearch(initial_points=...)`.
8. A failed candidate enters the model as: highest finite score so far plus the spread of the finite
   scores (or plus that score's size, at least 1, when all are equal). Documented in `_targets`.
9. `beta = 1` repeats the one-equation model one step later up to rounding (tested at 1e-12; the lag that
   receives the command is bit-exact). `x2 + 1.0*(x1 - x2)` is not always bit-exact.
10. The illustration tests are in a third file, `tests/test_exploratory_illustration.py`.
11. The JSON files do not name the internal suite code; they hold file hashes instead.

Risks:

- Protected period (AGENTS.md rule 13, IMPLEMENTATION_PLAN section 8, proposed). The run is an offline
  dev-split illustrative run (on the Allowed list). Adding new code is not on that list. No Not-allowed
  item is touched. Whether the harder models count as "Tier 2 work", and whether to merge before the
  freeze, is for a human.
- Until a human commits them, the nine files make `git status` non-empty, and protected runs need an
  empty status (AGENTS.md rule 12).
- The frozen-code paths do not cover the new package (read in `protocol.py`, and the scoped `git status`
  in section 3). I ran no protected verification.
- The soft-limit model does not start at rest under the core's starting command (stated in the JSON note,
  tested). The second-order model does.
- The numbers in the illustration files are practice numbers. The search trace must not be drawn next to
  a trace of another search method.
- The venv on this PC imports `fusionmind` from `C:\Projects\FusionMind\src`. Until the branch is in that
  checkout, `python -m fusionmind_exploratory` needs `PYTHONPATH` set to the worktree's `src`. CI installs
  with `pip install -e .`, and `pyproject.toml` finds packages under `src`, so no change was needed there.

## 5. Existing tests you had to change

None. No existing file was changed.

## 6. Proposed commit

```
git add src/fusionmind_exploratory/README.md src/fusionmind_exploratory/__init__.py src/fusionmind_exploratory/__main__.py src/fusionmind_exploratory/bayes.py src/fusionmind_exploratory/illustrate.py src/fusionmind_exploratory/plants.py tests/test_exploratory_bayes.py tests/test_exploratory_illustration.py tests/test_exploratory_plants.py
```

```
feat: add exploratory search and harder models as a sibling package

New package src/fusionmind_exploratory, outside the frozen src/fusionmind tree.
No existing file is changed.

- bayes.py: exploratory Bayesian optimization of the PID gains (Gaussian-process
  model, expected improvement), numpy only, same tune() contract and
  CandidateBudget as the core tuners.
- plants.py: second-order model and a model with a smooth input limit; both run
  in the core runner through its plant argument.
- illustrate.py, __main__.py: illustration run on the dev split only; CSV and
  JSON files labelled "exploratory · dev split · not evidence".
- README.md and 94 new tests.

Not part of the planned comparison of search methods. No tune or test split is
used.

Verification: full suite 425 passed (331 existing, 94 new); ruff check and
ruff format --check clean.

Co-authored-by: Claude <noreply@anthropic.com>
```

## 7. Proposed PR text

Title: `feat: exploratory search and harder models (sibling package, dev split only)`

1. Adds `src/fusionmind_exploratory/` and three new test files. No existing file is changed; nothing under `src/fusionmind/`, `configs/`, `protocol/`, `results/` or in `pyproject.toml` is touched.
2. `bayes.py`: an exploratory Bayesian-optimization tuner (Gaussian-process model, expected improvement, numpy only) with the same `tune(objective, bounds, budget_candidates, seed) -> TuningResult` contract as `GridSearch` and `CEM`; every candidate goes through `CandidateBudget`.
3. `plants.py`: a second-order model and a model with a smooth input limit, run by the core runner unchanged.
4. `python -m fusionmind_exploratory`: a short run on the dev split only. Every file carries the label `exploratory · dev split · not evidence`. It is not part of the planned comparison and says nothing about which search method is better.
5. Verification: full suite 425 passed (331 existing + 94 new); `ruff check .` and `ruff format --check .` clean. Not run on macOS locally.
6. Protected period (AGENTS.md rule 13, IMPLEMENTATION_PLAN section 8, proposed): the run is an offline dev-split illustrative run, which is on the Allowed list; adding new code is not on that list; no Not-allowed item is touched (no tune or test run, no edit to `results/`, `protocol/`, frozen configs or evaluated code). Whether the harder models count as "Tier 2 work", and whether to merge before the freeze, are human decisions.
7. Implemented by: Claude (AI agent), on the owner's brief WIS-13 of 2026-12-08
8. Independent review by: pending

## 8. Human decisions

unchanged, pending human sign-off
