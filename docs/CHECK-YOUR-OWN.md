# Check your own comparison

Written 2026-12-10. You compared two tuning methods (or any two methods that produce a per-case error)? Put the
per-case errors in one CSV file. The judge checks three rules and says which one is broken and where, or that the
comparison is fair and what the project's decision rule says. Each checked file gets a certificate with a seal.

Tool: `src/fusionmind_judge/check.py`. In the lab: step 4, "Check your own". On the command line:

```bash
python -m fusionmind_judge check my-comparison.csv
python -m fusionmind_judge check my-comparison.csv --certify my-certificate
python -m fusionmind_judge verify my-certificate --expect <seal>
```

Exit code: 0 fair, 1 a rule is broken, 2 the file cannot be read (the message says why).

## The format

One row per case of each run. A header line names the columns, in any order; extra columns are ignored.
Lines that start with `#` are notes. UTF-8 text.

| Column | Meaning | Example |
|---|---|---|
| `method` | the method's name; the file must name exactly two | `Method A` |
| `run_id` | one run of a method (one search with one seed) | `a-1` |
| `seed` | the seed of that run; may be empty for a deterministic method | `7` |
| `budget_used` | the number of tries the run used (whole number) | `100` |
| `split` | what the case was used for: `tune` (the method was tuned on it) or `check` (the case scores the comparison). `tuning`, `train` = tune; `test`, `eval`, `evaluation`, `holdout`, `held-out` = check | `check` |
| `case_id` | the case; the same case must have the same ID for both methods | `c017` |
| `error` | the per-case error, lower is better. Empty, `nan`, `inf` or `failed` on a check row = the case failed. On a tune row it may be empty | `5.0454` |

Four rows of `dashboard/examples/fair.csv` (made-up data):

```csv
method,run_id,seed,budget_used,split,case_id,error
Method A,a-1,7,100,tune,t001,4.8024
Method A,a-1,7,100,check,c001,5.0454
Method B,b-1,11,100,tune,t001,4.7454
Method B,b-1,11,100,check,c001,4.9883
```

Listing the tuning cases (`tune` rows) is optional, but without them the judge cannot check that no check case
was a tuning case, and it says so.

## The rules

The same three rules as in steps 1–2 of the lab (`fusionmind_judge.cheats.RULES`).

1. **Equal budget.** Every run has the same `budget_used`, and a run does not list two budgets.
2. **Separate check cases.**
   - Each method has `check` rows: a method scored only on its `tune` rows is caught.
   - No check case is also a tuning case.
   - Both methods are scored on the same check cases (a paired comparison).
3. **One seed, fixed in advance.**
   - Each method has exactly one run.
   - A run does not list two seeds.
   - *When* the seed was chosen cannot be read from a file. The judge says so every time; in the project that
     part rests on the frozen preregistration and Git history.

Each finding names the rows of the file (line numbers, the header and note lines counted) and the run IDs.

## The answer on a fair file

If every rule holds, the judge applies the project's four-outcome decision rule
(`fusionmind_devanalysis.decision.decide_from_iae`, unchanged). It looks at the paired differences, the first
method in the file minus the second, and at the 95% bootstrap interval of their lower median (9,999 replicates,
seed 20261203). Failed cases count as in the project rule: only the first failed = +∞, only the second = −∞,
both = 0.

The answers:
- first method has lower error;
- second method has lower error;
- no practical difference;
- unclear: the test does not settle it.

The margin is 0.5 by default: the project's proposed practical margin for its tracking error (IAE). The cap on
failures is 5%. For errors in other units, choose your margin **before** you look at the results and pass
`--margin`.

A fair verdict means the file follows the three rules. It does not mean the methods were run correctly, that the
cases are representative, or that the numbers are true: the judge checks how the comparison was set up, not the
world it describes.

## The certificate

`--certify FOLDER` (or the lab's download) copies the CSV into a new folder and writes:
- `certificate.json`: SHA-256 of the file, the runs, every finding, the answer, the code commit and the
  environment fingerprint, and one seal over all of it;
- `certificate.html`: the same, printable.

`python -m fusionmind_judge verify FOLDER --expect SEAL` names any changed, missing or added file and any edited
certificate. The seal must be compared with the one you were given: someone who rewrites the file and the whole
certificate makes a new certificate with a different seal.

## Examples

`dashboard/examples/`: made-up data (fixed seed), labelled "demonstration · made-up data · not evidence".

| File | What it shows | Judge |
|---|---|---|
| `fair.csv` | equal budget (100), 40 tuning cases, 200 separate check cases, one run each | Fair · No practical difference |
| `extra-budget.csv` | Method A used 1000 tries, Method B 100 | Caught: Equal budget (rows 3–242, 243–482) |
| `scored-on-tuning-data.csv` | Method A's scores are its tuning cases | Caught: Separate check cases (rows 3–42) |

The project's own dev logs, checked the same way: `wispo/check/DEV-SELF-CHECK.md` (dev split · preliminary · not evidence).
