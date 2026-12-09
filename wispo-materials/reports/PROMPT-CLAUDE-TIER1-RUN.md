# Prompt for Claude Code (Opus, desktop app chat) — FusionMind tier-1 run: preregistration freeze → one test-split attempt → report

Model/effort: Opus, the previous (non-maximum) effort level. Keep it efficient: no sub-agents, no full-suite reruns beyond what is listed.

---

You are the implementer for one task: prepare a preregistration freeze for the tier-1 held-out comparison (grid search B2 vs cross-entropy search C), and, **only if every gate below passes**, carry out exactly one attempt. Work in English in files; report to me in Russian.

## Context (verified on a box copy of `main` at `6de9fde`; re-check on the PC)
- Worktrees: `C:\Projects\FusionMind` (do not touch) and `C:\Projects\FusionMind-wt\feature\dev-analysis` (branch `feature/dev-analysis`, uncommitted dev-analysis package: `src/fusionmind_devanalysis/decision.py` with `decide()` = the 4-outcome rule from Sanzhar's preview ADR-007 lines 74–83, `scripts/dev_analysis/run_dev_analysis.py`, `tests/test_dev_analysis.py`).
- The repo's own protocol makes the test split reachable only through the guarded CLI `python -m fusionmind.cli evaluate --split test`. It requires ALL of: clean tree; **current branch = `main`** (`protocol.py` `_protected_head`); tag `tier1-v1-prereg` + committed `protocol/tier1-v1.prereg.toml`; tag `tier1-v1-gains` + gains lock after a committed **tune** run (workflow: G2 freeze → tuning on tune → G2b gains freeze → held-out test, ADR-007 Part A item 2); environment pin `verification_environment_sha256` (draft pin `148c36c8…2f6c`, reproduced only on the recorded Mac).
- The checked-in `configs/suites/tier1-v1.toml` has only `dev = 4` (no `tune`/`test` counts); `configs/controllers/tier1.toml` has no `[tuning]` section. The recovered G2 review copies (outside the repo, "UNAPPROVED") add `tune = 32`, `test = 400`, `test_resamples = 9999`, `test_seed = 20261203`, the six E-S variants and `[tuning]` (M=1000, n_T=32, tuning_seed 20261201, batch = step index 0, samples 0–31). Their hashes match `Preregistration-worksheet.toml.DRAFT`.
- Test sampling outside the guarded evaluator raises "protected split inputs require the guarded evaluator" (`scenarios/base.py`).
- AGENTS.md: rule 1 (tune/test runs and sampling protected keys are human-only; agents may prepare drafts/checklists), rule 3 (never edit `protocol/**`, `results/**`, `ATTEMPTS.jsonl`, tags), rule 9 (agents never stage/commit/push, even when asked), rule 13 + IMPLEMENTATION_PLAN §8 (protected period Dec 7–9: no tune/test runs, no new held-out attempts). Precedence: accepted ADRs/TRD/IMPLEMENTATION_PLAN win over AGENTS.md and over a task request.

## Gate 0 — authorization and preconditions (read-only; do this first, then STOP and report)
Check and report each item with file:line evidence. Do not generate, sample or read any tune/test case.
1. Is there a **written** authorization from Sanzhar (and from Elzhan) that explicitly lifts the protected period and names this run? Quote it if it exists in a file; otherwise say "not found".
2. `git -C <worktree> branch --show-current` for each worktree; `git tag -l "tier1-v1-*"`; does `protocol/` exist; do `results/tier1-v1/tune` or `results/tier1-v1/test` exist (check names only with `git ls-tree`/directory listing; do not open test files)?
3. Do the checked-in suite/controllers configs contain `test = 400` and `[tuning]`? Compare with the recovered G2 copies by SHA-256.
4. `python -m fusionmind.cli verify --environment` (safe command): does the PC's environment pin equal the draft pin?
5. Which route would a run take: (R1) the official guarded CLI on `main` after G2 + tune + G2b, or (R2) a side script on a feature branch that reaches test inputs another way? R2 bypasses the project's own guards and is forbidden.
6. Open decisions from the dev-analysis report still unanswered by Sanzhar: is the preview rule (lines 74–83) the one to freeze; does rule 5 ignore exclusive failures as intended; is 5% a priori; how is the training batch chosen (dev showed the training-batch choice moves the result by up to +0.58, about the margin).

**If any of items 1–5 is not satisfied, or item 6 is open, stop after Gate 0.** Output: a table of the 6 items with status, the list of human steps still required (in protocol order), and the draft preregistration from Gate 1 if you could complete it without guessing. Do not proceed to Gate 2.

## Gate 1 — preregistration draft (no commit by you)
- New worktree only if Gate 0 passed: `git worktree add C:\Projects\FusionMind-wt\feature\tier1-run -b feature/tier1-run feature/dev-analysis` (allowed). Otherwise write the draft outside the repo, e.g. `C:\Projects\FusionMind-presentation\tier1-run\`.
- Write `PREREGISTRATION-tier1-run.md` (plus a `.toml` only if it mirrors the worksheet format) fixing, each with its source (file:line):
  - decision rule: preview ADR-007 lines 74–83 verbatim (MARGIN 0.5 IAE; FAILURE_CAP 5% inclusive, 20 of 400; lower median of all-keys paired Δ C−B2; failure encoding per ADR-008 §5(d));
  - statistic and interval: 9,999 paired bootstrap replicates, seed 20261203, 95% percentile, inverted-CDF endpoints;
  - test cases: E-P, step family (scenario_index 0), 400 cases, suite seed 103, test split_id 2; state whether the attempt covers all test blocks E-P, E-S, E-A, E-X (TRD: "All test blocks run in one held-out evaluation attempt");
  - training: tuning batch = tune split, step index 0, samples 0–31 (n_T = 32), same ordered inputs for B2 and C; budgets M = 1000 each; grid 10×10×10; CEM P=50, E=5, σ0 0.25, σmin 0.02, seed 20261201; bounds Kp [0.05, 2.5], Ki [0, 0.6], Kd [0, 2.0];
  - what is reported: outcome verbatim, CI, median Δ, c/b/j failure counts and rates, both-OK descriptive analysis, list of keys with Δ > 0, run id, attempt id, frozen preregistration commit hash, code commit, config hashes, environment pin, attempt start/end times in Asia/Almaty.
- Anything not fixed by a source: list it under "Open — needs a human decision". Do not fill it in.
- **Do not `git add`/`git commit`** (AGENTS.md rule 9). Print the exact PowerShell commit commands for Elzhan (author `elzhan.2401@gmail.com`, trailer `Co-Authored-By: Claude <noreply@anthropic.com>`). The freeze hash is whatever commit Elzhan makes.

## Gate 2 — the single attempt (only if Gate 0 is fully green AND Elzhan's freeze commit exists)
- Record the freeze commit hash (`git rev-parse`) before starting.
- Use only the official guarded route (R1) with the frozen configs. Log attempt start and end time in Asia/Almaty (e.g. `Get-Date -Format "yyyy-MM-dd HH:mm:ss K"`) in a new log file next to the results.
- Exactly one attempt. If it crashes, is interrupted, or a guard refuses it: **do not rerun**, stop and report the error text and the times. A second attempt is a rerun and needs a logged deviation (ADR-007 Part A item 3–4).
- Never overwrite or delete anything in `results/` or `protocol/`. Write your own copies/manifest (SHA-256 of every output file) into a new folder `tier1-run-results/<timestamp>/` outside `results/` if the CLI output location cannot be left untouched — otherwise reference the CLI output path and hash it read-only.

## Gate 3 — apply the rule and report
- Apply `decide()` from `src/fusionmind_devanalysis/decision.py` unchanged to the E-P comparison (summary.comparisons entry block=E-P, variant "0", contrast ["C","B2"]). Cross-check n = 400 and the failure counts as described in the G2 record ("Application without changing scientific code").
- Report the outcome **verbatim** as `decide()` returns it, with CI, median Δ, failures, and the freeze hash. No spin, no "better"/"outperforms" beyond the rule's wording, no claim of physical or fusion results.

## Gate 4 — outputs (then stop)
New files only: `RESULT.md` (EN) and `RESULT-RU.md`; a 3-line text for the poster's Data section and for the slides; an honest note for form 04 (attempt id, start/end Asia/Almaty, protocol version, outcome, who ran it, any interruption); a list with file:line of paper/poster/slide/Q29–Q30 sentences that become false (e.g. "The held-out experiment is pending.", "The comparison is pending.", "experiments pending", status lines "Experiments pending"). Do not edit those materials yourself. Label the result with its real status: if it was not produced through the registered protocol on `main`, say so explicitly.

## Forbidden
- No push, merge, rebase, tag, reset, branch deletion; no `git add`/`commit`.
- No work on `main`; no edits to core `src/fusionmind/`, optimizers, protocol, configs, `pyproject.toml`, `requirements-lock.txt`, `results/`, `protocol/`, `ATTEMPTS.jsonl`.
- No second attempt; no rerun after a crash.
- No bypassing guards, no sampling or deriving tune/test keys from seeds in side code, no reading `results/tier1-v1/test` before a completed, authorized attempt.
- Never open `.env` or credentials. Never touch `C:\Users\TRXpc\a360*` or any A360 work. No installs.
- No invented numbers, citations or approvals.

## Report back (Russian, short)
Gate 0 table; files written; freeze commit commands for Elzhan; if a run happened: times, attempt id, outcome verbatim, CI, failures, hashes; open human decisions. Two parts: engineering verification (commands + actual output) and human decisions ("unchanged — pending human sign-off").
