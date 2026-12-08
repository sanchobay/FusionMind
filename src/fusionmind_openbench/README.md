# Open bench: run your own tuner on the practice cases

`exploratory · dev split · not evidence`

## What this is

FusionMind is a test bench for a fair, checkable comparison of two ways to tune the
same PID controller (a grid search and a cross-entropy search) on a one-equation,
dimensionless model. No plasma, reactor or engine is simulated.

This package lets you plug a tuning method of your own into that bench and run it
under the bench's rules on the practice cases: the same cases in the same order,
the same number of tries, the same score.

## What this is not

- It is not the project's comparison. That comparison is planned on cases that
  nobody has seen yet, and it has not been run. There is no result.
- It does not rank tuners. The report has one row per tuner, in the order you
  asked for, and no verdict.
- It is not evidence. Practice cases are for building and checking code.

Numbers from this package must never be presented as a result of the project.

## The label

Every output starts with `exploratory · dev split · not evidence`: the printed
report, the text file, the table and the JSON file. Every table row carries it
too. A number copied out of its context should still say where it came from, so
keep the label next to anything you show.

## The contract in 6 lines

A tuner is the same kind of object as the project's own two search methods.

1. It has a `name` (letters, digits, `_` or `-`). A few names are reserved for the
   planned comparison and are refused.
2. It has one method: `tune(objective, bounds, budget_candidates, seed)`.
3. It creates `CandidateBudget(self.name, objective, budget_candidates)` and sends
   every candidate through `budget.evaluate(Gains(Kp, Ki, Kd))`.
4. It uses exactly `budget_candidates` candidates, all inside `bounds`, and returns
   `budget.finish()`.
5. Same seed, same answer: it builds its own random generator from `seed` and never
   uses global random state.
6. It reads no files and no case data. All it sees is the score that
   `budget.evaluate` gives back (`+inf` when a practice case failed).

A candidate is one set of the three PID settings `Kp`, `Ki`, `Kd`.

## Write your tuner in 15 lines

```python
import numpy as np

from fusionmind_openbench import CandidateBudget, Gains, register


@register
class MySearch:
    name = "my_search"

    def tune(self, objective, bounds, budget_candidates, seed):
        rng = np.random.default_rng(seed)
        budget = CandidateBudget(self.name, objective, budget_candidates)
        lower = [bounds.lower.Kp, bounds.lower.Ki, bounds.lower.Kd]
        upper = [bounds.upper.Kp, bounds.upper.Ki, bounds.upper.Kd]
        for _ in range(budget_candidates):
            Kp, Ki, Kd = map(float, rng.uniform(lower, upper))
            budget.evaluate(Gains(Kp, Ki, Kd))
        return budget.finish()
```

This is the random search from `examples/random_search.py` in short form. The file
has a comment on every step and also refuses a missing seed. Copy it and replace
the loop with your own way of choosing the next candidate. `CandidateBudget` and
`Gains` are the project's own objects.

## How to run

Install the project as its main README says (`python -m pip install -e . --no-deps`).

```
python -m fusionmind_openbench --list
python -m fusionmind_openbench --tuner random_search --budget 32 --seed 1
python -m fusionmind_openbench --plugin my_tuner.py --tuner my_search random_search --budget 32 --seed 1 --out my_folder
```

`--plugin` runs your file as ordinary Python code, so load only files you wrote
or have read. Without `--out` the files go to a new folder under the system temp
directory. A run with 32 candidates takes about a second. It writes three files:
`openbench-report.txt`, `openbench-diagnostics.csv` (skip the label line when you
load it) and `openbench-diagnostics.json`.

From Python:

```python
from fusionmind_openbench import run_bench

report = run_bench(["random_search"], budget=32, seed=1)
print(report.to_text())
folder = report.write()
```

## What the bench enforces

- **Same inputs.** Every tuner in a run gets the same objective object. It holds
  every practice case of the project in one fixed order.
- **Same bounds, same budget, same seed.** One box of allowed settings, one number
  of candidates and one seed for all tuners in a run.
- **Same score.** The project's own objective computes it: the tracking error,
  averaged over the practice cases. The bench does not change it.
- **Failures count.** A candidate whose simulation fails still uses up budget and
  scores `+inf`. The report shows how many candidates and episodes failed.
- **Checks after each tuner.** The run stops with an error if a tuner scored a
  candidate outside the budget, left the bounds, returned a log that differs from
  what was scored, chose its result by another rule, or used global random state.

The bench cannot check everything. A plug-in is ordinary Python code that runs in
your own process. The bench does not run your tuner twice to see that it gives
the same answer, and it cannot see whether your code reads files.

## What is out of reach

- **The cases held back for the planned comparison.** This package can only ask
  for practice cases. The project's sampler and objective refuse anything else,
  and the command has no option that names another set.
- **The planned final comparison and its files.** The package sits beside the core
  package, not inside it, so a plug-in never changes the evaluation code that the
  project freezes before that comparison. The package refuses to write into a
  repository's `results` folder, and into a repository at all unless git ignores
  the folder.
- **The reserved names.** No tuner here can carry a name used in the planned
  comparison.

## Other tuners

The project's grid search and cross-entropy search follow this contract (the
tests check it). They are not registered here: their names are reserved and their
settings are not fixed yet.

A separate package of exploratory tuners, `fusionmind_exploratory`, is written on
its own branch and follows the same contract. The two packages do not import
each other. Once both are merged, one line registers one of its tuners here:
`register(ItsTuner)`, or `register(lambda: ItsTuner(...), name=ItsTuner.name)`
when the tuner takes settings.
