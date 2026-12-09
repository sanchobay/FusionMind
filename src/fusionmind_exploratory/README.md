# Exploratory additions to the FusionMind test bench

`exploratory · dev split · not evidence`

This package sits beside the core package `fusionmind` and never changes it. It uses the
core's gains, bounds, budget counter, score, PID controller, actuator and episode inputs
as they are.

## What it is

1. **A third search method, for illustration.** `bayes.py` holds exploratory Bayesian
   optimization with a Gaussian-process model. It keeps a model of the score over the
   settings tried so far, and an expected-improvement rule picks the next settings to
   try. It uses numpy only and follows the core's tuner contract.
2. **Harder models, for illustration.** `plants.py` holds a second-order model (two lags
   in a row, plus the core's transport delay) and a model with a smooth input limit.
3. **A short illustration run.** `illustrate.py` writes the trace of the exploratory
   search on the practice cases, and the output of the models for the same practice
   inputs under one fixed, hand-set controller.

## What it is not

- It is not part of the planned comparison of grid search and cross-entropy search.
  That comparison has not been run.
- It is not evidence. Every number here comes from practice cases or from synthetic
  test functions.
- It says nothing about how any two search methods compare. Do not place its numbers
  next to the numbers of another method as if they answered that question.
- It makes no claim about a real device. No plasma, reactor or engine is simulated.
  The harder models are still simplified, dimensionless models.

## The label

Every output carries the label `exploratory · dev split · not evidence`. It is the top
line of every CSV file (a comment line), the leading field of every JSON file, and the
line printed before anything else by the command below. Keep it next to every plot or
number made from these files.

## How to run

Install the repository as the main README describes, then:

```
python -m fusionmind_exploratory --out <folder> --budget 48 --seed 1
```

It uses the practice cases only and takes a few seconds. Without `--out` it writes to a
new folder under the system temp directory. It refuses a folder inside a repository's
`results/` folder. It writes four files:

- `search_trace.csv`, `search_trace.json`: one row per evaluation of the exploratory
  search, with the lowest score so far. One method only.
- `model_response.csv`, `model_response.json`: time, target and the output of each
  model.

To read a CSV file with pandas, skip the label line: `pandas.read_csv(path, comment="#")`.

The search can also be called from Python, like the core's own search methods:

```python
from fusionmind_exploratory.bayes import BayesSearch

result = BayesSearch().tune(objective, bounds, budget_candidates=48, seed=1)
```

## How the search works

1. The three gains are scaled to a unit cube with the bounds.
2. Eight random settings are evaluated before the model is used.
3. Each later step fits a Gaussian process to all scores so far (Matern 5/2 kernel, one
   length scale taken from a short fixed list by marginal likelihood, standardised
   scores). It then computes the expected improvement for 256 seeded random candidates
   and 24 candidates near the lowest score so far, and evaluates the highest-ranked
   candidate that was not tried before.
4. Every evaluation goes through the core's budget counter. A failed run counts
   against the budget; in the model it is entered as a finite penalty above the highest
   finite score seen so far.
5. One random generator is created from the seed. The same seed gives the same
   candidate log on the same machine.

If the model cannot be fitted at some step, that step takes a seeded random candidate
and the candidate log records it (code 2 in the `iteration` column; 0 marks an initial
random point and 1 a step chosen with the model).

## The models

- Second order: `x1[k+1] = x1[k] + alpha*(K*u[k] - x1[k]) + w[k]`,
  `x2[k+1] = x2[k] + beta*(x1[k] - x2[k])`, output `x2`. With `beta = 1` the output
  repeats the one-equation model one step later.
- Smooth input limit: the one-equation model with `u` replaced by
  `scale*tanh(u/scale)`. For a large `scale` it tends to the one-equation model.

## Where the method comes from

The search method is exploratory Bayesian optimization with a Gaussian-process model
and an expected-improvement rule. [reference to be added by the paper author]

## Limits

- The search is small by design: one length scale for all three gains, no noise term
  beyond a small jitter, and a random candidate set instead of an inner search.
- The search runs on the core's one-equation model only, because the core's budget
  counter always uses that model. The harder models are shown under one fixed
  controller.
- A failed run enters the model as a jump in the score. On a synthetic test function
  where half of the box fails, the search ended farther from the minimum than on a
  similar function without failures, for the same number of evaluations.
- Identical candidate logs were checked on one machine, not across machines.
- `beta`, `scale` and the gain bounds of the illustration run are illustrative choices.
