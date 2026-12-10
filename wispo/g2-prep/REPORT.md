# G2 preparation: report (branch `sanzhar/g2-prep`, from `main` a5df440)

Prepared 2026-12-10 by Claude Code. Goal: prepare the official final comparison (C vs B2) so that the
humans only need to check and sign. **No tune or test run was started, no tune or test data were read or
generated, and Gate 0 was not bypassed.** Everything new is in `wispo/g2-prep/`. `src/`, `configs/`,
`tests/`, `protocol/`, `results/`, `dashboard/` and `docs/` are unchanged.

## What is ready

| File | What it is |
|---|---|
| `01-decision-g4i-exit-and-run-consent.md` | Draft team decision to withdraw the 2026-12-08 G4-I selection and run TRD §7.6 steps 1–5 once. It includes empty §1.2 approval forms for Sanzhar and Yelzhan and a draft RESEARCH_LOG entry. Operator and reviewer names are left blank: the repository does not name them. |
| `02-adr007-partB-and-dev-questions.md` | Nine questions P1–P9: the Part B table, the outcome rule and `decide()`, rule 5 and failures, the cap for n ≠ 400, the 5 % cap, one tuning batch, the dev-based rationale, the adoption PR and the config headers. Each has options and a recommendation, with an empty decision line for the humans. |
| `03-adoption-pr-draft.md` | Draft PR text that adopts C-20 (ADR-008 §5(d)), the TRD §7.3 same-host rule and the Part B record. It cites the December 8 §1.2 record. It proposes edits and does not make them. |
| `configs/` + `configs/NOTES.md` | Draft final configs: suite (`tune = 32`, `test = 400`), controllers (full `[tuning]` table), experiments (bootstrap 9999 / seed 20261203, six E-S variants). Every value is marked "draft" and taken from the ADR-007 Part B table; the agent tuned and chose nothing. `configs/parameters/tier1.toml` needs no change. |
| `protocol-draft/tier1-v1.prereg.toml` | Draft lock with every field the guard checks: suite_version, suite_seed, test_split_id, code_commit (placeholder), verification_environment_sha256 (Mac value from Dec 7, to be re-measured) and `[files]` with the 4 config hashes, plus the optional `decision.py`. It is not a lock. The real lock is generated on the Mac. |
| `04-research-log-prereg-entry.md` | Draft pre-registration entry following the RESEARCH_LOG template. It cites only verified sources (C-05, C-18, C-20), tags assumptions [S], and lists the configuration, seeds, limitations and blank G2 sign-off lines. |
| `05-mac-runbook.md` | Step-by-step plan for the recorded Mac with commands and times: decisions, adoption PR, §7.3 environment, configs PR, G2, tune, G2b, one test run, verify and the results tag. Protected commands are marked as human-only. |
| `tools/check_drafts.py` | Parses configs with the project's own parsers and prints counts and hashes. Read-only. |
| `tools/make_prereg_lock.py` | Writes `protocol/tier1-v1.prereg.toml` in the fixture format. Refuses a dirty tree, a branch other than `main`, uncommitted configs or an existing lock. |
| `tools/make_gains_draft.py` | Writes the G2b gains-lock draft from a committed tuning manifest. Refuses a dirty tree or an uncommitted manifest. |

## What the humans must decide or do

1. Sign or reject `01` (G4-I exit, one attempt) and name the **operator** and the **reviewer**.
2. Decide P1–P9 in `02`. P2 decides whether `decide()` is pinned in the lock (`--also`).
3. Open, review and merge the adoption PR (`03`) **before** the G2 config PR. Until then the old §7.3
   rule applies, and that rule does not allow the same-host Mac route.
4. On the Mac, run the §7.3 preservation, offline rebuild and fingerprint check. Confirm
   `148c36c8…2f6c` or record why a different value is used.
5. Write the final config headers (P9), merge the configs PR, generate the lock, fill in the RESEARCH_LOG
   entry, sign G2 (§1.2), tag, then run tune → G2b → test → results per `05`.
6. Missing facts the agent could not fill: how the Mac's CPython was installed, and the script of the
   Dec 7 synthetic byte-for-byte rehearsal. Both are marked [нужен источник] in `05`.

## How long the whole path takes

- **Compute:** about 1.5–2.5 h. Most of it is the 125 bootstrap intervals in the test run (≈ 38 min
  measured on Linux) and again in `verify --summary`. Tune and replays take minutes.
- **Hands-on:** about 4–5 h across the two teammates.
- **Calendar:** one full day if both are available and reviews are fast. 2–3 days if each of the six PRs
  (adoption, configs, prereg, tune results, gains, test results) waits for review.
- Details and the measurement basis are in `05-mac-runbook.md` → "Time estimate".

## Engineering verification (commands run in this container, Linux, CPython 3.11.18)

- `python wispo/g2-prep/tools/check_drafts.py`: drafts parse. Samples dev 4 / tune 32 / test 400; 32
  tuning keys (split 1, samples 0–31); 11,200 test episodes; 25 comparisons (125 bootstrap intervals).
- Disposable fixture repos in the session scratchpad, not in this repository:
  - drafts committed on `main`, `make_prereg_lock.py`, commit, tag, then `verify --frozen` → passed;
  - one-line edit of the suite → "prereg hash mismatch: configs/suites/tier1-v1.toml";
  - re-running the generator → "STOP: … already exists";
  - with `--also src/fusionmind_devanalysis/decision.py` → passed; an edit to it → hash mismatch.
- `make_gains_draft.py` on a synthetic manifest → TOML in the fixture's gains format.
- Timing basis: dev-split searches (M 1000, n_T 32) took a median of 7.35 s; `paired_bootstrap` with n 400
  and B 9999 on synthetic data took 18.49 s.
- `ruff check .`: All checks passed. `ruff format --check .`: 108 files already formatted.
- `pytest -q` (with `PYTHONPATH=<worktree>/src`): 545 passed in 71 s.
- `git diff --stat main -- src configs tests dashboard results docs protocol`: empty. No root
  `protocol/` folder was created. `diff -r .agents/skills .claude/skills`: no output.

## Human decisions

Unchanged — pending human sign-off. G2, G2b, G4-I and G4-E are not signed. No approval was written or
implied. Passing checks are not a gate approval.

## Process note

AGENTS.md (Proposed) says agents never commit or push, even when asked. As in the earlier branches
(`sanzhar/cleanup`, `sanzhar/final-run`), this branch was committed and pushed because the repository
owner instructed it in this session. It was not pushed to `main` and nothing was merged. The team should
decide whether to keep this exception.
