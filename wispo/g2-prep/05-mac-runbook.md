# Runbook for the recorded MacBook: environment → G2 → tune → G2b → one test run

Prepared 2026-12-10 by Claude Code. It is a plan for the humans. Every command marked **[protected]** is
human-only (AGENTS.md hard rule 1, TRD §7.6): run it yourself in your own terminal, never through an
agent. Nothing in this file has been run on the Mac. Times are estimates, and their basis is at the end.

Conventions:
- `$REPO` is the FusionMind checkout on the Mac, `$VENV` the project venv, and `$KEEP` a folder **outside**
  the repository for preserved artifacts and logs, e.g. `~/fusionmind-g2-keep`. The tree must stay clean:
  nothing from this runbook is written inside `$REPO` unless a step says so.
- Every step on `main` happens through a reviewed, merged PR (TRD §7.6). The operator runs steps 2 and 4,
  and the second teammate reviews each PR.
- Write down times in Asia/Almaty: `TZ=Asia/Almaty date '+%Y-%m-%d %H:%M:%S %Z'`.

---

## Step 0. Human decisions before any command (30–60 min meeting)

1. Decide and sign the G4-I exit and the run consent: `01-decision-g4i-exit-and-run-consent.md`. It
   names the operator and the reviewer.
2. Decide P1–P9: `02-adr007-partB-and-dev-questions.md`.
3. Gate 0 from `wispo/final-run/RESULT.md` (branch `sanzhar/final-run`) stays red until steps 1–5 below
   are done. Do not skip any of them.

## Step 1. Adoption PR (writing 15 min; review 30 min to half a day)

Open the PR from `03-adoption-pr-draft.md` (C-20 in ADR-008 §5(d), TRD §7.3 same-host replacement, Part B
decisions). It must be merged **before** step 2: until then the old §7.3 runtime rule applies in full.

```bash
cd "$REPO" && git switch main && git pull --ff-only && git switch -c docs/g2-adoption
```

Edit the docs as the draft says, then:

```bash
.venv/bin/python -m ruff check . && .venv/bin/python -m ruff format --check . && .venv/bin/python -m pytest -q
```

Commit, push, open the PR, get review, merge.

## Step 2. Environment under TRD §7.3 (about 1–1.5 h, mostly waiting)

Run this on the recorded MacBook, on its recorded macOS build, after step 1 is merged.

2.1 Record the host (1 min):

```bash
mkdir -p "$KEEP" && { sw_vers; uname -a; } | tee "$KEEP/host.txt"
```

2.2 Preserve the exact CPython 3.11 distribution used by `$VENV` (5–10 min). Find it:

```bash
"$VENV/bin/python" -c "import sys; print(sys.version); print(sys.base_prefix)"
```

Archive that `base_prefix` folder:

```bash
tar -C "$(dirname <BASE_PREFIX>)" -czf "$KEEP/cpython-3.11.tar.gz" "$(basename <BASE_PREFIX>)"
```

How this Python was originally installed is not recorded in the repository [нужен источник: the
December 7 rehearsal notes]. Use the same distribution that gave `148c36c8…` on December 7.

2.3 Preserve the wheels (5 min with network; skip if the December 7 wheelhouse is kept, and record its path).
This is the README offline-install command:

```bash
"$VENV/bin/python" -m pip download --only-binary=:all: --dest "$KEEP/wheelhouse" -r "$REPO/requirements-lock.txt" "setuptools==80.9.0"
```

2.4 Preserve the lock and the source revision, then hash everything (2 min):

```bash
cp "$REPO/requirements-lock.txt" "$KEEP/" && git -C "$REPO" rev-parse HEAD > "$KEEP/source-revision.txt"
```

```bash
cd "$KEEP" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 shasum -a 256 > SHA256SUMS
```

2.5 Offline rebuild in a fresh directory (5–10 min). Unpack the preserved Python to a new location,
then:

```bash
mkdir -p "$KEEP/rebuild" && tar -C "$KEEP/rebuild" -xzf "$KEEP/cpython-3.11.tar.gz"
```

```bash
"$KEEP/rebuild/<PYTHON_DIR>/bin/python3.11" -m venv "$KEEP/rebuild/venv"
```

```bash
PIP_NO_CACHE_DIR=1 "$KEEP/rebuild/venv/bin/python" -m pip install --no-index --find-links="$KEEP/wheelhouse" -r "$REPO/requirements-lock.txt"
```

```bash
cd "$REPO" && PIP_NO_CACHE_DIR=1 "$KEEP/rebuild/venv/bin/python" -m pip install --no-index --find-links="$KEEP/wheelhouse" -e . --no-deps
```

Note: the editable install points both venvs at the same `$REPO`. Afterwards switch the editable link
back, or keep using the venv you will fingerprint for G2. Decide which venv is canonical for steps 4–8
and use only that one.

2.6 Fingerprint in a fresh process (1 min each). Both outputs must show the same line, and that value goes
into the lock:

```bash
"$VENV/bin/python" -m fusionmind.cli verify --environment | tail -1
```

```bash
"$KEEP/rebuild/venv/bin/python" -m fusionmind.cli verify --environment | tail -1
```

Expected value (from the December 7 rehearsal): `148c36c848406382d24bf31ee0e45e4ec3ead3ad16ec345c62eb80520c222f6c`.
**If the two outputs differ, or the value is not the recorded one, stop.** A new value is acceptable only
if the team records why in RESEARCH_LOG before G2.

2.7 Synthetic same-host comparison (15–30 min). Run the tuning tests in both venvs:

```bash
"$VENV/bin/python" -m pytest -q tests/test_tuning_replay.py tests/test_tuning_integration.py tests/test_runtime_fingerprint.py
```

```bash
"$KEEP/rebuild/venv/bin/python" -m pytest -q tests/test_tuning_replay.py tests/test_tuning_integration.py tests/test_runtime_fingerprint.py
```

§7.3 also needs identical ordered input hashes and byte-for-byte tuning candidate logs and summaries from
fixed synthetic fixture seeds in both environments. The December 7 rehearsal did this with three synthetic
run pairs. The script it used is not in the repository [нужен источник]. Repeat that procedure and keep its
output in `$KEEP`.

2.8 Full suite and lint in the canonical venv (2–4 min; Linux reference: 545 passed in 77 s):

```bash
cd "$REPO" && "$VENV/bin/python" -m ruff check . && "$VENV/bin/python" -m ruff format --check . && "$VENV/bin/python" -m pytest -q
```

## Step 3. Final configs PR (30 min work + CI 10–20 min + review)

```bash
cd "$REPO" && git switch main && git pull --ff-only && git switch -c g2/configs
```

```bash
cp wispo/g2-prep/configs/suites/tier1-v1.toml configs/suites/tier1-v1.toml
cp wispo/g2-prep/configs/controllers/tier1.toml configs/controllers/tier1.toml
cp wispo/g2-prep/configs/experiments/tier1-v1.toml configs/experiments/tier1-v1.toml
```

Rewrite the DRAFT headers into neutral final headers and remove each "draft" comment (P9). Change values
only as decided in P1–P7. Then check:

```bash
"$VENV/bin/python" wispo/g2-prep/tools/check_drafts.py configs
```

Expected: samples dev 4 / tune 32 / test 400; M 1000, n_T 32; 32 tuning keys; 11,200 test episodes;
25 comparisons.

```bash
"$VENV/bin/python" -m ruff check . && "$VENV/bin/python" -m ruff format --check . && "$VENV/bin/python" -m pytest -q
```

Commit, push, open the PR (class S), wait for CI on macOS and Windows, get review, merge. Do not
change `src/fusionmind`, `pyproject.toml` or `requirements-lock.txt` from here on: they are FROZEN_CODE.

## Step 4. G2: prereg lock, RESEARCH_LOG entry, tag (1–2 h with review)

4.1 Operator checks (10 min). The operator confirms in writing that they never generated or saw tune
(split 1) or test (split 2) episodes of tier1-v1, and that split 2 is used by no other protocol:

```bash
git tag -l '*-prereg' && ls protocol 2>/dev/null
```

4.2 Generate the lock on clean, up-to-date `main` (seconds). The tool refuses a dirty tree, any branch
other than `main`, or an existing lock. Add `--also …` only if P2 = A:

```bash
cd "$REPO" && git switch main && git pull --ff-only && git status --porcelain --untracked-files=all
```

```bash
"$VENV/bin/python" wispo/g2-prep/tools/make_prereg_lock.py --also src/fusionmind_devanalysis/decision.py
```

Compare its `verification_environment_sha256` with step 2.6 and its `code_commit` with
`git rev-parse HEAD`. The layout must match `protocol-draft/tier1-v1.prereg.toml`.

4.3 Branch, add the RESEARCH_LOG entry from `04-research-log-prereg-entry.md` with every `<…>` filled from
the lock, commit both, and open the PR (30 min writing + review):

```bash
git switch -c g2/prereg && shasum -a 256 protocol/tier1-v1.prereg.toml
```

Review must confirm: no FROZEN_CODE change since `code_commit`, the lock hashes match the merged configs,
and the §1.2 G2 sign-off lines were filled by the teammates themselves.

4.4 After the merge, tag the merged commit on `main` and push the tag (2 min):

```bash
git switch main && git pull --ff-only && git tag tier1-v1-prereg && git push origin tier1-v1-prereg
```

```bash
"$VENV/bin/python" -m fusionmind.cli verify --frozen
```

Expected: "Preregistration and frozen configuration checks passed where applicable."

## Step 5. Tune (block T-tune) **[protected]** (compute 1–5 min; PR 30–60 min)

```bash
cd "$REPO" && git switch main && git pull --ff-only && git status --porcelain --untracked-files=all
```

```bash
TZ=Asia/Almaty date && "$VENV/bin/python" -m fusionmind.cli evaluate --split tune 2>&1 | tee "$KEEP/tune.log"; TZ=Asia/Almaty date
```

Then commit `results/tier1-v1/tune/<run_id>/` on a branch `g2/tune-results`, open the PR, get review, merge.
Do not edit any file in it.

## Step 6. G2b: gains lock and tag (30–60 min with review; replay 1–3 min)

On merged, clean `main`, write the draft **outside** the repository so the tree stays clean:

```bash
cd "$REPO" && git switch main && git pull --ff-only
```

```bash
"$VENV/bin/python" wispo/g2-prep/tools/make_gains_draft.py results/tier1-v1/tune/<run_id>/manifest.json --out "$KEEP/tier1-v1.gains.toml"
```

**[protected]** verification with frozen-code numerical replay:

```bash
"$VENV/bin/python" -m fusionmind.cli verify --gains-lock "$KEEP/tier1-v1.gains.toml"
```

Expected: "Gains draft matches committed tuning evidence and frozen-code numerical replay."

```bash
git switch -c g2/gains && cp "$KEEP/tier1-v1.gains.toml" protocol/tier1-v1.gains.toml
```

Commit, open the PR (G2b sign-off record by the teammates), merge, then tag:

```bash
git switch main && git pull --ff-only && git tag tier1-v1-gains && git push origin tier1-v1-gains
```

## Step 7. One held-out test run **[protected]** (compute 25–60 min; plan a 2 h quiet window)

Exactly one invocation. Do not interrupt it. Plug in power, close other heavy apps, stop sleep:

```bash
cd "$REPO" && git switch main && git pull --ff-only && git status --porcelain --untracked-files=all
```

```bash
TZ=Asia/Almaty date | tee "$KEEP/test-start.txt"; caffeinate -i "$VENV/bin/python" -m fusionmind.cli evaluate --split test 2>&1 | tee "$KEEP/test.log"; TZ=Asia/Almaty date | tee "$KEEP/test-end.txt"
```

- The CLI writes `results/tier1-v1/test/ATTEMPTS.jsonl` with a `started` record before sampling and a
  `completed` record at the end.
- If the run fails or is interrupted: **do not start it again**. Commit `ATTEMPTS.jsonl` immediately
  with a RESEARCH_LOG deviation entry (TRD §7.6 disclosure rules). A rerun needs
  `--rerun --deviation <id>` and a human decision.

## Step 8. Results commit and tag **[protected]** (verify 30–60 min; PR 30–60 min)

```bash
"$VENV/bin/python" -m fusionmind.cli verify --ancestry results/tier1-v1/test/<run_id> 2>&1 | tee "$KEEP/verify-ancestry.txt"
```

```bash
"$VENV/bin/python" -m fusionmind.cli verify --summary results/tier1-v1/test/<run_id> 2>&1 | tee "$KEEP/verify-summary.txt"
```

Both outputs are committed with the results (TRD §7.6 step 5). Commit `results/tier1-v1/test/<run_id>/`,
`ATTEMPTS.jsonl` and the two verify outputs on `g2/test-results`, then open the PR, get review and
merge. Then tag:

```bash
git switch main && git pull --ff-only && git tag tier1-v1-results && git push origin tier1-v1-results
```

Apply the pre-registered outcome rule to the E-P C−B2 IAE contrast, using the CI endpoints and the
c / b / j counts from `summary.json`:

```bash
"$VENV/bin/python" -c "from fusionmind_devanalysis.decision import decide; print(decide(<L>, <U>, c_only=<c>, b_only=<b>, both=<j>))"
```

The interval to use is the one in the frozen `summary.json`. Do not substitute a recomputation such as
`decide_from_iae`, whose bootstrap code is outside FROZEN_CODE. Where the endpoints and counts sit in
`summary.json` was not checked here: no test summary exists yet, and agents may not read one.
Record the result in RESEARCH_LOG ("run" entry) with the `run_id`. The G4-E evidence review (TRD §7.6
step 6) is a separate human step.

---

## Time estimate

| Step | Hands-on | Compute | Waiting for review / CI |
|---|---|---|---|
| 0 decisions | 30–60 min | — | — |
| 1 adoption PR | 15–30 min | 2 min | 30 min – half a day |
| 2 environment §7.3 | 45–60 min | 10–20 min | — |
| 3 configs PR | 30 min | 3 min | CI 10–20 min + review |
| 4 G2 lock + log + tag | 45–60 min | < 1 min | review 30–60 min |
| 5 tune | 10 min | 1–5 min | PR review 30–60 min |
| 6 G2b | 20 min | 1–3 min | PR review 30–60 min |
| 7 test | 10 min | 25–60 min | — |
| 8 verify + results | 20 min | 30–60 min (summary recomputes the bootstrap) | PR review 30–60 min |

- **Total compute:** about 1.5–2.5 h.
- **Total hands-on:** about 4–5 h.
- **Calendar time:** with both teammates available and reviews done quickly, one full day (8–10 h). If
  each PR waits for review, 2–3 days. The step order is fixed: each tag depends on the previous merge.

**Basis of the compute times** (measured in this Linux container, CPython 3.11.18; not on the Mac):
- Dev-analysis search, M = 1000, n_T = 32: 7.04 / 7.35 / 8.24 s (min / median / max over 29 searches),
  265 s wall. On Windows the repository reports about 4.6 s per search. Tune runs three searches (B2, C,
  C_nom; B1 uses 0 evaluations), so about 25 s plus writing.
- `paired_bootstrap` at n = 400 and B = 9999 on synthetic data: 18.49 s per interval. The test schedule
  has 25 comparisons × 5 metrics = 125 intervals, which gives ≈ 38 min, plus tuning replay and 11,200
  episodes (≈ 1–2 min).
- `verify --summary` recomputes the summary, so it has a similar cost. `verify --ancestry` replays tuning
  (1–3 min).
- The Mac has not been measured. The ranges allow a factor of about 0.6–1.6.
