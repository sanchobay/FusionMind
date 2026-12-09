# Report: openbench (WIS-13, open bench "plug in your own tuner")

Written 2026-12-08 16:54 (clock of this PC, UTC+5). Worktree `C:\Projects\FusionMind-wt\feature\open-benchmark`, branch
`feature/open-benchmark`, base `6de9fde`. Nothing is staged or committed.

Not blocked. One human decision is open: whether to merge during the protected period (sections 7 and 8).

## 1. Done

A new sibling package `src/fusionmind_openbench/` and `tests/test_open_benchmark.py`. No existing file is
changed, nothing is added under `src/fusionmind`, `pyproject.toml` is untouched.

- `api.py`: `TunerPlugin`, a runtime-checkable protocol that states the EXISTING contract (`name` plus
  `tune(objective, bounds, budget_candidates, seed) -> TuningResult`). It re-exports the core's
  `CandidateBudget`, `Gains`, `GainBounds`, `Objective`, `TuningResult` unchanged (tested: same objects).
  The core's `GridSearch` and `CEM` satisfy it.
- `registry.py`: `register` (decorator or call), `names`, `create`. Refuses duplicates, the six reserved
  names in any letter case, names that are not plain identifiers, and objects without the contract.
- `cases.py`: one shared objective over all 8 practice cases (2 families x 4), built with the core's
  public sampler and the core's objective. No function and no command-line option takes a split.
- `runner.py`: `run_bench([...], budget=, seed=)` returns a `BenchReport` with `to_text()`, `to_csv()`,
  `to_json()`, `write()`. Every form starts with the label; one row per tuner in the order given; no
  ranking. After each tuner the runner checks: exact budget, every candidate went through the budget
  object, the returned log is the one that was scored, bounds, the selection rule, no global random state.
  It refuses to write inside a repository's `results` folder and anywhere in a repository unless git
  ignores the folder. Default output: a new folder under the system temp directory.
- `examples/random_search.py`: the template plug-in (50 lines with comments).
- `__main__.py`: `--list`, and `--tuner NAME [NAME ...] --budget N --seed S [--out FOLDER] [--plugin FILE]`.
- `README.md` inside the package, with the contents the brief lists.

Size: 691 lines of Python in the package (runner 301), README 145 lines, tests 845 lines (85 tests).

Decisions I made where the brief left a choice or the code required one:

1. JSON cannot start with bare text, so its first member is `"label"`. In the CSV the first line is the
   label alone, then the header; each row also carries `kind` and `label`. A CSV reader must skip one line
   (the README says so).
2. `tuning/workflow.py` has no helper that builds a practice objective. The core's practice path exists
   only in its tests (`dev_batch` in `tests/test_preliminary_tuning.py`). `cases.py` follows it with public
   core calls only: `load_suite`, `suite.keys("dev", family)`, `sample_episode`, `ObjectiveEpisode`,
   `PIDObjective`. No private core name is used (a test checks the exact import list).
3. `PracticeObjective` is a thin subclass of the core `PIDObjective`. The score is computed by the core
   (tested equal). The subclass only records each call and refuses a call that bypasses the budget object.
4. Bounds: `PRACTICE_BOUNDS` is Kp 0.25 to 0.75, Ki 0 to 0.25, Kd 0 to 0.5, the box of the core's own
   practice tests (`tests/test_preliminary_tuning.py` line 30). It is illustrative. The bounds of the
   planned comparison are a pending human decision and are not touched.
5. The core's `GridSearch` and `CEM` are NOT registered: their names are reserved and their settings for
   the planned comparison are not fixed. Tests show that they satisfy the protocol and pass all bench
   checks unchanged under a test-only name. As shipped, the bench has one registered tuner: `random_search`.
6. A registered name must equal the tuner's own `name` (the core writes that name into the result).
7. The output check applies to any repository (any parent folder with a `.git` entry), not only this one.
8. "Protected keys are refused" is tested with a synthetic split id (7) on relabelled practice data, and
   by showing that the objective takes no protected capability. I did not build keys with ids 1 and 2,
   because of the instruction "never construct tune or test keys". The core's own test covers 1, 2 and 7
   on the same line of code. It is a one-line change if you want 1 and 2 here too.
9. The tests never run `git init`. A folder with an empty `.git` entry stands in for a repository. One
   test asks git a read-only question (`check-ignore`) about this checkout.

## 2. Files

From `git status --porcelain --untracked-files=all` (all new, none modified):

```
A src/fusionmind_openbench/README.md
A src/fusionmind_openbench/__init__.py
A src/fusionmind_openbench/__main__.py
A src/fusionmind_openbench/api.py
A src/fusionmind_openbench/cases.py
A src/fusionmind_openbench/examples/__init__.py
A src/fusionmind_openbench/examples/random_search.py
A src/fusionmind_openbench/registry.py
A src/fusionmind_openbench/runner.py
A tests/test_open_benchmark.py
```

## 3. Engineering verification

All commands: interpreter `C:\Projects\FusionMind\.venv\Scripts\python.exe` (Python 3.11.18, numpy 2.4.6,
pytest 9.2.0, ruff 0.17.6), `PYTHONPATH=C:\Projects\FusionMind-wt\feature\open-benchmark\src`,
`PYTHONDONTWRITEBYTECODE=1`, working directory = worktree root. Results are the ones I saw.

1. New test file: `-m pytest -p no:cacheprovider -q tests/test_open_benchmark.py`
   -> `85 passed in 1.24s` (run many times; the last run, right after the full suite: `85 passed in 6.59s`).
2. Full suite, once, at the end, with the lock:
   `lock.ps1 acquire -Owner openbench` -> `ACQUIRED by openbench` (16:46:34);
   `-m pytest -p no:cacheprovider -q` -> `416 passed in 254.53s (0:04:14)`, exit code 0
   (331 before + 85 new, 0 failed); `lock.ps1 release -Owner openbench` -> `RELEASED by openbench`;
   `lock.ps1 status` -> `FREE`. No code was edited after this run.
3. `-m ruff check --no-cache .` -> `All checks passed!`
   `-m ruff format --check --no-cache .` -> `47 files already formatted`
4. One real run on the practice (dev) cases with the example tuner, 0.35 s wall time:
   `-m fusionmind_openbench --tuner random_search --budget 32 --seed 1 --out C:\Projects\FusionMind-presentation\v3\_tools\build\openbench\run-final`
   Its output, complete. These are practice diagnostics, not a result of the project:

   ```
   exploratory · dev split · not evidence
   Tuning diagnostics on practice cases. Not a result of the project. Never present these numbers as one.
   Shared by every tuner: 8 practice cases in one fixed order, 32 candidates, seed 1.
   Settings are searched inside Kp 0.25 to 0.75, Ki 0 to 0.25, Kd 0 to 0.5.
   A candidate is one set of controller settings (Kp, Ki, Kd). It is run once on every practice case; one such run is an episode.
   Practice score: integrated absolute tracking error, averaged over the practice cases; +inf when a case failed.
   Rows are in the order given.

   tuner          candidates  episodes  failed candidates  failed episodes  Kp        Ki        Kd        practice score
   random_search  32          256       0                  0                0.730829  0.181197  0.270613  10.3487
   Written to C:\Projects\FusionMind-presentation\v3\_tools\build\openbench\run-final
   ```

   First lines of the two other files:
   `openbench-diagnostics.csv`: line 1 `exploratory · dev split · not evidence`, line 2 the header
   `tuner,budget_used,episodes_used,failed_candidates,failed_episodes,Kp,Ki,Kd,practice_score,kind,label`.
   `openbench-diagnostics.json`: `{` then `"label": "exploratory · dev split · not evidence",` then
   `"kind": "tuning diagnostics on practice cases",`.
5. `-m fusionmind_openbench --list` -> `exploratory · dev split · not evidence`, `Registered tuners:`,
   `  random_search`, exit code 0.
6. Three refusals through the real command, each with exit code 2 and nothing created:
   `--out <worktree>\results\openbench-try` -> `refusing to write inside a repository's results folder: ...`;
   `--out <worktree>\openbench-out` -> `refusing to write inside a repository unless git ignores the folder: ...`;
   a plug-in file that registers the name `b2` -> `the name 'b2' is reserved for the planned comparison; choose another name`.
7. Working tree: `git status --porcelain --untracked-files=all` -> the 10 lines of section 2 and nothing
   else; `git diff --stat` -> empty; `git status --porcelain --ignored --untracked-files=all` -> the same
   10 lines (no cache folders left behind).
8. Frozen code, checked with read-only git. `src/fusionmind/protocol.py` uses `FROZEN_CODE` only as git
   paths (`git diff --name-only A B -- src/fusionmind pyproject.toml requirements-lock.txt`, lines 275 and
   689; `git ls-tree -r -z COMMIT -- src/fusionmind`, line 532).
   `git status --porcelain --untracked-files=all -- src/fusionmind pyproject.toml requirements-lock.txt`
   -> empty, while `-- src/fusionmind_openbench` -> 9 lines.
   Git matches these paths by whole path component: `git ls-tree -r HEAD -- src/fusionmin` -> 0 entries
   (`-- src/fusionmind` -> 27); `git diff --name-only HEAD~3 HEAD -- src/fusionmin` -> 0 lines
   (`-- src/fusionmind` -> 13). So the frozen path does not match `src/fusionmind_openbench`.
   Not checked by a protected run: I am not allowed to run one.
9. How the venv exposes `fusionmind`: path-based. `C:\Projects\FusionMind\.venv\Lib\site-packages\` holds
   `__editable__.fusionmind-0.1.0.pth` with one line, `C:\Projects\FusionMind\src`, and no finder module.
   Without `PYTHONPATH`, `importlib.util.find_spec` gives `fusionmind ->
   C:\Projects\FusionMind\src\fusionmind\__init__.py` and `fusionmind_openbench -> None` (the owner's
   checkout is on another branch today).
   Answer: in this venv nobody has to re-run `pip install -e . --no-deps`. As soon as the owner's checkout
   `C:\Projects\FusionMind` contains `src\fusionmind_openbench`, `import fusionmind_openbench` works. I could
   not observe this directly (I do not write in the owner's checkout); it follows from the `.pth` line.
   A re-run would only refresh the metadata (`top_level.txt` lists `fusionmind` alone). CI builds a fresh
   venv and installs on every run, and `pyproject.toml` finds packages under `src` by itself. On another
   PC: if site-packages has an `__editable___fusionmind_*_finder.py` file instead of a `.pth` line, re-run
   the install once. I did not run pip.
10. One-off probe, not part of the tests: does the other branch's tuner plug in with one line? A scratch
    file (`...\build\openbench\probe\register_exploratory.py`) adds the other worktree's `src` to the path
    and calls `register(BayesSearch)` (`from fusionmind_exploratory.bayes import BayesSearch`).
    `--plugin register_exploratory.py --list` -> lists `exploratory_bayes` and `random_search`.
    `--plugin register_exploratory.py --tuner exploratory_bayes --budget 32 --seed 1 --out ...\probe\out`
    -> exit code 0, 32 candidates, 256 episodes, 0 failed, every bench check passed. The probe ran at
    16:45 against the uncommitted files of that worktree (its `bayes.py` was last changed at 16:26).
    Nothing was written there. My package does not import that package. Its budget must be at least 8
    (its number of starting points).

Scratch kept in `C:\Projects\FusionMind-presentation\v3\_tools\build\openbench\`: `run-final\` (the three
files of the real run), `run-final-stdout.txt`, `full-suite.log`, `probe\`.

## 4. Not done / known limits / risks

- The bench is not a sandbox. A plug-in is ordinary Python in the same process. The checks catch honest
  mistakes; a plug-in that wants to cheat can (build its own objective, read files, restore global random
  state). The README says this in plain words.
- "Same seed, same answer" is a rule of the contract, but the runner does not run a tuner twice to check
  it. Only the example is tested for it.
- `--plugin` executes the given file. The README warns to load only your own files.
- Verified on this Windows PC only. CI runs macOS 15 and Windows; I did not run CI. The folder check needs
  `git` on the PATH; inside a repository without git it refuses everything (fails closed).
- The freeze claim rests on reading `protocol.py` and on git's path matching (section 3, item 8), not on
  a protected run. Protected runs also need a clean working tree, so these files must be committed or
  absent before one, as with any change.
- The package needs a checkout of the repository (it reads `configs/`). It is not a stand-alone
  distribution, and the README is not packaged for a non-editable install.
- Per-candidate logs are not written to disk. They stay available in Python
  (`report.results[i].candidate_log_csv()`).
- Grid search and cross-entropy search cannot be run from the command line of this bench (decision 5).
  Offering them under other names is a human decision, because two rows side by side invite a comparison.
- Larger than "a few hundred lines": 691 lines of Python plus the README. The example is 50 lines, not 40.
- `--help` shows the label inside the description, after the usage line (argparse prints usage before
  anything else).
- One test reads this repository's `.gitignore` rule `__pycache__/`. If that rule changes, the test
  `test_inside_this_checkout_only_a_folder_that_git_ignores_is_accepted` needs the new ignored path.
- The probe in item 10 is not a test. If the other branch renames the class or gives it required
  settings, the README's general line still holds (`register(lambda: ItsTuner(...), name=ItsTuner.name)`),
  but nobody has checked the final state of both branches together.
- No tune or test key was built and no protected operation was run.

## 5. Existing tests you had to change

None. No existing file was changed.

## 6. Proposed commit

```
git add src/fusionmind_openbench/README.md src/fusionmind_openbench/__init__.py src/fusionmind_openbench/__main__.py src/fusionmind_openbench/api.py src/fusionmind_openbench/cases.py src/fusionmind_openbench/examples/__init__.py src/fusionmind_openbench/examples/random_search.py src/fusionmind_openbench/registry.py src/fusionmind_openbench/runner.py tests/test_open_benchmark.py
```

```
feat(openbench): add a plug-in bench for outside tuners on practice cases

Add the sibling package src/fusionmind_openbench: the existing tuner contract
as a runtime-checkable protocol, a name registry that refuses the names of the
planned comparison, one shared objective over the practice cases, a runner
with labelled text, CSV and JSON diagnostics, an example random search, a
command line and a README. Add tests/test_open_benchmark.py (85 tests).

No existing file changes and nothing is added under src/fusionmind.
Exploratory, dev split only, not evidence. Tuners are not ranked.

Co-authored-by: Claude <noreply@anthropic.com>
```

## 7. Proposed PR text

Title: `feat(openbench): plug-in bench for outside tuners on practice cases`

1. Adds a new sibling package `src/fusionmind_openbench/` and `tests/test_open_benchmark.py`. No existing file is changed.
2. An outsider can register a tuner that follows the existing tuner contract and run it with `python -m fusionmind_openbench` under one set of rules: the same practice cases in the same order, the same bounds, budget, seed and score.
3. Every output starts with `exploratory · dev split · not evidence`. One row per tuner in the order given, no ranking. The package cannot name another split and refuses the names reserved for the planned comparison.
4. Frozen code: nothing is added under `src/fusionmind`; `pyproject.toml` and `requirements-lock.txt` are untouched, so no path of `FROZEN_CODE` changes.
5. Checks on the implementer's PC: pytest 416 passed (331 before + 85 new), ruff check and ruff format --check clean. CI not yet run.
6. Protected period (AGENTS.md hard rule 13; IMPLEMENTATION_PLAN section 8, 2026-12-07 to 2026-12-09): adding code is not on the "Allowed" list. Nothing on the "Not allowed" list is done: no tune or test runs, no edits to `results/`, `protocol/`, frozen configs or evaluated code. Whether to merge now or after the period is a human decision.
7. Implemented by: Claude (AI agent), on the owner's brief WIS-13 of 2026-12-08
8. Independent review by: pending

## 8. Human decisions

Unchanged, pending human sign-off.
