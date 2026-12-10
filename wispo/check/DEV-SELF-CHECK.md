# The judge on the project's own dev logs

> **dev split · preliminary · not evidence.**
> Everything below is about the practice (dev) logs in `docs/dev-analysis/` (run on 9 December, see
> `docs/dev-analysis/DEV-ANALYSIS.md` §3). Under ADR-007 Part A item 10 dev results are never confirmatory
> evidence and may not inform a held-out claim. No tune or test data was read, no protected run was made,
> `src/fusionmind/` is unchanged. **Do not quote any of this at the stand as a result.**

Written 2026-12-10. Tool: `python -m fusionmind_judge check --dev-analysis` (`src/fusionmind_judge/check.py`,
adapter `src/fusionmind_judge/devdata.py`). Tests: `tests/test_judge_check.py`.

## How the logs are turned into the judge's format

- `runs.csv` → `method` (`grid` = B2, `cem` = C), `run_id`, `seed` (empty for the deterministic grid),
  `budget_used` = `candidates` (1,000 for every run).
- `eval_episodes.csv` → one `check` row per run and evaluation case: `case_id` = dev sample 10000–10399,
  `error` = IAE (`status` is `ok` in all 11,600 rows, so no failed case).
- **Tuning cases are not in the logs.** The judge can check "no check case was a tuning case" only if the tuning
  cases are listed. `--tuning-from-design` adds them from the written design (`DEV-ANALYSIS.md` §3: batch *b* is
  dev samples 32·*b* … 32·*b*+31). That part comes from the document, not from the logs, and is marked as such below.

## What the judge says

| Input | Equal budget | Separate check cases | One seed, fixed in advance | Verdict |
|---|---|---|---|---|
| All 29 runs, logs only | kept (all 1,000) | kept · overlap with tuning cases **not checked: no tuning cases in the logs** | **broken**: grid has 5 runs, cem has 24 runs | Caught |
| All 29 runs + tuning cases from the design | kept | kept (0–159 vs 10000–10399: no overlap) | **broken** (same) | Caught |
| `cem-b0-s20261201` vs `grid-b0`, logs only | kept | kept · overlap **not checked** (no tuning cases in the logs) | kept | Fair |
| `cem-b0-s20261201` vs `grid-b0` + tuning cases from the design | kept | kept | kept | Fair |
| `cem-b0-s20261201`, `cem-b0-s20261202` vs `grid-b0` | kept | kept · overlap not checked | **broken**: cem has 2 runs | Caught |

For every input the judge also says: **when a seed was chosen cannot be read from a file.** That part of rule 3
has no data in any CSV; the proposed seed 20261201 is written in `docs/ADR-007.md` (Part B proposal, U-08), which is
a document, not a log.

### Why "all runs" is caught, and why that is right

The dev analysis is a sensitivity study: it runs the cross-entropy search with 20 seeds and both searches on
5 tuning batches on purpose, to see how much the answer moves. Reported as one comparison, that would be the
"keep the luckiest run" cheat. The judge refuses it and names the runs and rows:

```
grid has 5 runs (grid-b0, grid-b1, grid-b2, grid-b3 …); only one, chosen in advance, may count (rows 3–402, 403–802, 803–1202, 1203–1602, 1603–2002).
cem has 24 runs (cem-b0-s20261201, cem-b0-s20261202, cem-b0-s20261203, cem-b0-s20261204 …); only one, chosen in advance, may count (rows 2003–2402, …).
```

### The pair chosen in advance

`cem-b0-s20261201` vs `grid-b0` is the pair the proposal fixes before any score: CEM seed 20261201 ("Both CEM
trajectories start from seed 20261201", ADR-007 Part B proposal, U-08) and tuning batch 0. All three rules hold
(the seed timing aside, see above). The judge then applies the project's decision rule unchanged and gets
exactly the row "C(seed) − B2, batch 0" of `docs/dev-analysis/comparisons.csv`: the same outcome, rule, median
and interval to the last digit (`test_the_dev_pair_with_the_proposed_seed_matches_the_logged_comparison`).

> dev split · preliminary · not evidence: decision rule on 400 dev cases, outcome "no practical difference"
> (rule 5), 0 failed cases. The numbers are in `docs/dev-analysis/comparisons.csv`, row 1. This is a check that
> the judge's code agrees with the dev analysis, **not** a result of the comparison. The protected run has not been run.

## What the judge cannot see in these logs

| Rule | Part without data | Why |
|---|---|---|
| Separate check cases | overlap with tuning cases, from the logs alone | the logs do not list tuning cases; only the design document does |
| One seed, fixed in advance | whether the seed was chosen before any score was seen | no file can show when a choice was made; the protocol relies on the frozen preregistration and Git history for that |
| Equal budget | whether `candidates` was really the number of tries | the judge trusts the column; the core's own manifests record it |

## Reproduce

```bash
python -m fusionmind_judge check --dev-analysis
python -m fusionmind_judge check --dev-analysis --tuning-from-design
python -m fusionmind_judge check --dev-analysis --runs cem-b0-s20261201 grid-b0
python -m fusionmind_judge check --dev-analysis --runs cem-b0-s20261201 grid-b0 --tuning-from-design
```

Exit code 0 = fair, 1 = a rule is broken.
