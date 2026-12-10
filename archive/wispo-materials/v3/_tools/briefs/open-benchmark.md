# Brief: open benchmark, "plug in your own tuner" (agent name: `openbench`)

Worktree (yours, the only place you edit code): `C:\Projects\FusionMind-wt\feature\open-benchmark`
Branch: `feature/open-benchmark`, created from `origin/main` at `6de9fde`. Scratch: `C:\Projects\FusionMind-presentation\v3\_tools\build\openbench\`.
Report: `C:\Projects\FusionMind-presentation\v3\reports\openbench.md`.

First read `C:\Projects\FusionMind-presentation\v3\_tools\AGENT-RULES.md` fully. It is binding.

## Goal

A documented way for an outsider to plug their own tuning method into the FusionMind test bench and run
it under the bench's rules (same inputs, same budget, same score) on practice cases only. It must be
small, tested, and unable to touch the planned final comparison.

## The one design decision that is already made (do not change it)

The repository freezes its evaluation code before the final comparison: `src/fusionmind/protocol.py`
line 25 has `FROZEN_CODE = ("src/fusionmind", "pyproject.toml", "requirements-lock.txt")`, and after the
freeze ANY changed or added file under `src/fusionmind` makes the protected runs refuse to start.
Therefore:

- All new code goes into a NEW sibling package: `src/fusionmind_openbench/`. Do not add or change any file
  under `src/fusionmind/`, and do not change `pyproject.toml` (the package is found automatically:
  `[tool.setuptools.packages.find] where = ["src"]`).
- New tests go into `tests/` as new files (`tests/test_open_benchmark.py`), so CI runs them.
- The plug-in interface is the project's EXISTING tuner contract, not a new one: read
  `docs/TRD.md` section 3.3 ("Replacement for the Tuner interface") and `src/fusionmind/tuning/common.py`,
  `grid.py`, `cem.py`. A plug-in is any object with a `name` and the same `tune(...)` call that
  `GridSearch` and `CEM` have, returning the core's `TuningResult` (use the core's `CandidateBudget`,
  `Gains`, `GainBounds` as they are: import, never copy or edit). State the contract as a
  `typing.Protocol` (runtime-checkable) in the new package and test that the core's `GridSearch` and `CEM`
  satisfy it.
- A second branch (`feature/exploratory-tuners`, package `src/fusionmind_exploratory/`) is being written
  at the same time by another agent. The two packages must not import each other. Its tuner follows the
  same core contract, so after both are merged it can be registered here with one line. Say this in the
  README; do not create that package.

## What to build (keep it small: a few hundred lines in total)

1. `src/fusionmind_openbench/__init__.py`: the label constant
   `LABEL = "exploratory · dev split · not evidence"` and the public names.
2. `api.py`: the `TunerPlugin` protocol (see above), with a docstring that states the rules a plug-in
   must keep: deterministic for a given seed, its own random generator from the seed (no global random
   state), every candidate goes through the budget object, stays inside the gain bounds, no access to
   files or to episode data other than through the objective.
3. `registry.py`: register a tuner under a name (decorator or function), list names, create by name.
   Refuse duplicates and refuse the names reserved for the planned comparison and its references
   (`B1`, `B2`, `C`, `C_nom`, `legacy_ffp`, `pid_fixed`, in any letter case).
4. `cases.py` (or similar): build the shared objective from practice cases only.
   - Find how the core already builds a "preliminary" objective on the dev split and how it refuses
     protected keys (look at `src/fusionmind/tuning/workflow.py`, `tests/test_preliminary_tuning.py`,
     the test `test_preliminary_objective_rejects_protected_keys`). Reuse that path. Do not write a second
     sampler and never build tune or test keys.
   - Every tuner in one run gets the same ordered inputs, the same bounds, the same budget and the same
     objective object (that is the fairness the bench is about).
5. `runner.py`: run one or more registered tuners; return a report object whose text, CSV and JSON forms
   all START with the label. For each tuner: name, budget used, episodes used, failures, the selected
   settings and its score on the practice batch, marked as "tuning diagnostics on practice cases".
   NO ranking, NO "best"/"winner" line, rows in the order the user gave. Refuse to write anywhere inside
   a repository's `results/` folder and refuse an output path inside the repository unless it is ignored
   by git; default output is a new folder under the system temp directory.
6. `examples/random_search.py`: the example plug-in, a seeded uniform random search inside the bounds,
   written as the template a newcomer copies (about 40 lines, well commented).
7. `__main__.py`: `python -m fusionmind_openbench --list`, and
   `python -m fusionmind_openbench --tuner random_search --budget 32 --seed 1 --out <folder>`; it prints
   the label first. Optional `--plugin path\to\file.py` to load a user's file that registers a tuner.
   The command must take seconds, not minutes.
8. `README.md` inside the package (plain English, one page): what this is and is not, the label and why
   every output carries it, the contract in 6 lines, "write your tuner in 15 lines" (the random search),
   how to run, what the bench guarantees (same inputs, same budget, same score, failures count), what is
   out of reach (tune and test cases; the planned final comparison), and one line that results from here
   must never be presented as a result of the project.
9. `tests/test_open_benchmark.py`: registry (register, duplicate, reserved names), protocol conformance
   of `GridSearch`, `CEM` and the example, the example stays in bounds, uses exactly the budget, is
   deterministic for a seed and differs for another seed, protected keys are refused, every output form
   starts with the label, no ranking words in the report ("best", "winner", "better", "beats"),
   refusal to write under `results/`, the command-line entry point runs on the dev split in a temporary
   folder. Tests must be fast (the whole file well under a minute).

## Words
Follow AGENT-RULES section 5 in the README, docstrings and all printed text. Say "tuner" or "search
method"; do not say "AI", "machine learning", "learns", "validated", "first". Do not say which method is
better anywhere, not even as an example.

## Verification you must run and report (real counts)
- Your new test file alone (fast, often).
- Once at the end, with the lock: the full suite from the worktree root
  (`-m pytest -p no:cacheprovider -q`; the baseline on this commit is 331 passed, so expect
  331 + your new tests, 0 failed).
- `-m ruff check --no-cache .` and `-m ruff format --check --no-cache .` from the worktree root.
- One real run of the command on the dev split with the example tuner; paste its first lines in the
  report (they are practice diagnostics: say so).
- `git status --porcelain --untracked-files=all` must list only your new files; `git diff --stat` must be
  empty (you changed no existing file).
- Check how the existing venv exposes `fusionmind` (path-based `.pth` or a finder in
  `C:\Projects\FusionMind\.venv\Lib\site-packages\__editable__*`) and say in the report whether a person
  must re-run `pip install -e . --no-deps` after merging before `import fusionmind_openbench` works. Do not
  run pip yourself.

## Stop rule
Commit nothing. A small, complete, green package beats a larger unfinished one. Write the report even if
you stop early.
