# Brief: exploratory third search and a harder model (agent name: `explore`)

Worktree (yours, the only place you edit code): `C:\Projects\FusionMind-wt\feature\exploratory-tuners`
Branch: `feature/exploratory-tuners`, created from `origin/main` at `6de9fde`. Scratch: `C:\Projects\FusionMind-presentation\v3\_tools\build\explore\`.
Report: `C:\Projects\FusionMind-presentation\v3\reports\explore.md`.

First read `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` fully. It is binding.

## Goal

Two exploratory additions, clearly separated from the planned comparison of grid search and
cross-entropy search, for illustration only:

1. a third search method: a small Bayesian-optimization tuner (a Gaussian-process model of the score plus
   an "expected improvement" rule that picks the next settings to try), numpy only;
2. a harder model than the project's one-equation model: second order plus delay (and, if time allows, a
   mild nonlinearity).

Nothing here may produce or suggest an answer to "which search is better". Every output is labelled
`exploratory · dev split · not evidence`.

## The one design decision that is already made (do not change it)

The repository freezes its evaluation code before the final comparison: `src/fusionmind/protocol.py`
line 25 has `FROZEN_CODE = ("src/fusionmind", "pyproject.toml", "requirements-lock.txt")`, and after the
freeze ANY changed or added file under `src/fusionmind` makes the protected runs refuse to start.
Therefore:

- All new code goes into a NEW sibling package: `src/fusionmind_exploratory/`. Do not add or change any
  file under `src/fusionmind/`, and do not change `pyproject.toml` (the package is found automatically).
- New tests go into `tests/` as new files (`tests/test_exploratory_bayes.py`,
  `tests/test_exploratory_plants.py`), so CI runs them.
- Use the core read-only: import its `Gains`, `GainBounds`, `CandidateBudget`, `TuningResult`, objective,
  PID controller, actuator and episode inputs as they are. Never copy and edit them.
- The tuner follows the project's EXISTING tuner contract (`docs/TRD.md` section 3.3, "Replacement for the
  Tuner interface"; see how `GridSearch` in `src/fusionmind/tuning/grid.py` and `CEM` in `cem.py` implement
  `tune(...)` and return `TuningResult` through `CandidateBudget`). Same call, same return type, so that it
  can be plugged into the open benchmark that another agent is building in the sibling package
  `src/fusionmind_openbench/` on another branch. Do not import or create that package.
- Dependencies: numpy only (`docs/TRD.md` section 8 and ADR-010: no scipy, no ML frameworks). The normal
  distribution functions come from `math.erf` / numpy.

## What to build

### A. `src/fusionmind_exploratory/bayes.py`: the tuner
- A frozen dataclass (as `GridSearch` and `CEM` are) with a `name` and validated settings: number of
  initial random points, number of random candidates per step for the acquisition, kernel length scale(s)
  or a short fixed list to choose from by marginal likelihood, jitter. Refuse invalid settings before any
  simulation, as the core tuners do.
- Method: scale the three gains to the unit cube using the bounds; evaluate the initial points; then
  repeat until the budget is used: fit a Gaussian process (Matérn 5/2 or squared-exponential kernel,
  Cholesky with jitter, standardised scores), compute expected improvement on a seeded random candidate
  set (plus a few points near the current best), evaluate the maximiser. One candidate per step.
- Budget: exactly the given number of candidate evaluations, all through the core's `CandidateBudget`
  (it logs candidates and enforces the count). A failed candidate (score +inf) still counts; for the model
  fit replace +inf by a finite penalty derived from the finite scores seen so far, and document that.
  Never evaluate the same settings twice if it can be avoided (clip to bounds; if a proposal repeats an
  evaluated point, perturb it deterministically).
- Deterministic for a given seed: one `numpy.random.Generator` created from the seed, no global random
  state, no dependence on dict or set ordering. Two runs with the same seed give byte-identical candidate
  logs; test it.
- Return the best evaluated candidate with the core's own tie rule (see `CandidateRecord.rank` /
  `CandidateBudget.finish`).
- Keep it small and readable (target: under 250 lines). Numerically safe: handle n = 1, identical scores,
  Cholesky failure (increase jitter a few times, then fall back to a random proposal and record it).

### B. `src/fusionmind_exploratory/plants.py`: the harder model
- `SecondOrderPlant`: two lags in a row, each of the project's own form. With the first-lag state x1 and
  output state x2: `x1[k+1] = x1[k] + α·(K·u_eff[k] − x1[k]) + w[k]`,
  `x2[k+1] = x2[k] + β·(x1[k] − x2[k])`, output `x2`. The transport delay stays in the core's actuator.
  β (0 < β ≤ 1) is a constructor argument of the plant (the core's `PlantParams` cannot hold it; do not
  change `PlantParams`). With β = 1 the output must reproduce the one-equation model one step later;
  with the core's `advance_state` used for the first lag. Follow the core's `Plant` protocol
  (`src/fusionmind/plants/base.py`) with your own state dataclass.
- If time allows, `SoftLimitPlant`: the one-equation model with a mild, smooth input nonlinearity
  (for example `u ↦ s·tanh(u/s)`), which becomes the linear model as `s → ∞`.
- Check how the core runner (`src/fusionmind/sim/runner.py`) takes its plant. If it cannot take another
  plant, write a small runner in the new package that follows the normative per-step order of
  `docs/TRD.md` section 3.5 exactly, using the core's actuator and controllers, and test that with the
  core's own plant it reproduces the core runner's trace bit for bit on a dev-split episode.

### C. `src/fusionmind_exploratory/illustrate.py` and `__main__.py`: a short illustration run
- Uses ONLY the dev split (split id 0), built the way the core builds its "preliminary" objective on dev
  (see `src/fusionmind/tuning/workflow.py`, `tests/test_preliminary_tuning.py`; the core refuses protected
  keys: reuse that path, never construct tune or test keys).
- Output 1: the tuner's own search trace on the practice batch: for each evaluation index, the best score
  so far. One method only. No other method next to it.
- Output 2: the response of the harder model and of the one-equation model to the SAME practice inputs
  under ONE fixed controller (use the hand-set dev controller the repository already declares in
  `configs/controllers/tier1.toml`; read it through the core's config loader, do not edit the file):
  time, target, output of each model. This illustrates the model, not a search.
- Each output is a CSV plus one JSON summary; the first line of every CSV is a comment line with the label
  and the JSON has a `"label"` field first. Default output folder: a new folder under the system temp
  directory; refuse a path inside a repository's `results/` folder.
- `python -m fusionmind_exploratory --out <folder> [--budget 48] [--seed 1]` prints the label first and
  finishes in well under two minutes.
- No ranking, no "better", no comparison of search methods, in code output, README and docstrings.

### D. `README.md` inside the package (plain English, one page)
What it is; what it is not (not part of the planned comparison, no evidence, no claim about a real
device, the harder model is still a simplified, dimensionless model); the label; how to run; where the
method comes from (name the method "Bayesian optimization with a Gaussian-process model"; do not invent
references: write `[reference to be added by the paper author]`).

### E. Tests (fast: each file well under a minute)
- Tuner: finds the neighbourhood of the optimum of a synthetic smooth objective within a stated budget
  (look at how `tests/test_m4_source_tuners.py` tests CEM on a synthetic objective and mirror the style);
  stays in bounds; uses exactly the budget; identical logs for the same seed, different for another;
  survives failed candidates; refuses invalid settings and invalid budget before any evaluation;
  satisfies the same structural contract as `GridSearch`/`CEM` (same `tune` parameters).
- Plants: β = 1 equivalence with the one-equation model; steady state equals K·u for a constant input;
  first effect of a command change appears exactly one step later than in the one-equation model
  (compare with the core's delay test T-MOD-05); soft limit tends to the linear model for a large `s`;
  invalid β refused.
- Illustration: runs on the dev split in a temporary folder; every output carries the label; no ranking
  words ("best method", "winner", "better", "beats", "outperforms") in any output or in the README;
  refusal to write under `results/`; protected split ids refused.

## Words
Follow AGENT-RULES section 5 everywhere a reader can see (README, docstrings, printed text, CSV headers).
The method may be named "Bayesian optimization" only with the word "exploratory" next to it. Do not use
"AI", "machine learning", "learns", "intelligent", "validated", "realistic", "first".

## Verification you must run and report (real counts)
- Your new test files alone (fast, often).
- Once at the end, with the lock: the full suite from the worktree root
  (`-m pytest -p no:cacheprovider -q`; the baseline on this commit is 331 passed, so expect
  331 + your new tests, 0 failed).
- `-m ruff check --no-cache .` and `-m ruff format --check --no-cache .` from the worktree root.
- One real illustration run; leave its output folder at
  `C:\Projects\FusionMind-presentation\v3\_tools\build\explore\illustration\` (the lead draws the paper's
  figures from these CSV files) and paste the first lines of each file in the report.
- `git status --porcelain --untracked-files=all` must list only your new files; `git diff --stat` must be
  empty (you changed no existing file).

## Stop rule
Commit nothing. Order: tuner with tests → second-order plant with tests → illustration run → README →
soft-limit plant only if everything else is green. Write the report even if you stop early.
