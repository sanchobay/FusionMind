# Final tier-1 run (C vs B2): result

**Outcome: the run was not started.** Gate 0 of the run instruction failed, so no test-split attempt
exists, and the 4-outcome rule has nothing to apply to. There is no "C better / B2 better / no
difference / unclear" verdict.

| Item | Value |
|---|---|
| Base commit (`main`) | `a5df44090ad516aabc6327a70ecb34429733d5f2` (Merge pull request #12, feature/dev-analysis) |
| Check time | 2026-12-10 05:47 Asia/Almaty (00:47 UTC) |
| Checked by | Claude Code (cloud session, run by Sanzhar Kuralbay's request) |
| Instruction followed | `wispo-materials/reports/PROMPT-CLAUDE-TIER1-RUN.md`, Gate 0 |
| Test-split attempt | none; `evaluate --split test` was not invoked |
| Tune/test data read | none |

## Gate 0 (instruction items 1–6)

| # | Check | Status | Evidence |
|---|---|---|---|
| 1 | Written authorization lifting the protected period and naming this run, from Sanzhar **and** Yelzhan | Partly: Sanzhar authorized the run in the 2026-12-10 session request; no record from Yelzhan found in the repo | session request; `docs/RESEARCH_LOG.md` (no such entry) |
| 2 | Tags `tier1-v1-prereg`, `tier1-v1-gains`; `protocol/`; committed tune run | **Fail** | `git ls-remote --tags origin` lists no tags; no `protocol/` directory; `results/tier1-v1/` contains only `dev/` |
| 3 | Frozen configs contain `test = 400` and `[tuning]` | **Fail** | `configs/suites/tier1-v1.toml` has `[samples] dev = 4` only and says "Protected split sample counts and final G2 values are pending"; `configs/controllers/tier1.toml` has no `[tuning]` section |
| 4 | Environment pin equals the registered draft pin | **Fail** | here `9b3ea637ad23148642085c48aa442b729ff43d327131c33683fde085bc05753a` (Linux x86_64, CPython 3.11.18); draft pin `148c36c848406382d24bf31ee0e45e4ec3ead3ad16ec345c62eb80520c222f6c`, reproduced only on the recorded Mac (`docs/RESEARCH_LOG.md`, 2026-12-07 entry) |
| 5 | Route | Only R1 (guarded CLI on `main` after G2 → tune → G2b) is allowed; R1 is unavailable because of items 2–4; R2 (side route) is forbidden | instruction, Gate 0 item 5; `src/fusionmind/protocol.py:352` (`_protected_head`), `src/fusionmind/scenarios/base.py:30` |
| 6 | Open dev-analysis decisions (rule to freeze, rule 5, 5% a priori, training-batch choice) | Not recorded as decided in the repo | `docs/RESEARCH_LOG.md` latest entries |

Gate status in the project record: "G2, G2b and G4-I remain pending" and the team jointly selected
the infrastructure-only G4-I path on 2026-12-08 (`docs/RESEARCH_LOG.md`, 2026-12-08 entries). G4-I
requires "no tune- or test-split numbers anywhere" (`docs/IMPLEMENTATION_PLAN.md:30`). A test run now
would contradict the team's recorded decision.

## Engineering verification (safe commands only)

Environment: `.venv` from `requirements-lock.txt` with `/usr/bin/python3.11` (CPython 3.11.18), then
`pip install -e . --no-deps`, as in `.github/workflows/ci.yml`.

| Command | Result |
|---|---|
| `pip check` | No broken requirements found |
| `ruff check .` | All checks passed |
| `ruff format --check .` | 105 files already formatted |
| `pytest -q` | 545 passed in 77.48 s |
| `fusionmind.cli verify --frozen` | "Preregistration and frozen configuration checks passed where applicable." (no-op: no `*-prereg` tag) |
| `fusionmind.cli verify --environment` | pin `9b3ea637…753a` (does not match the draft pin) |
| `diff -r .agents/skills .claude/skills` | no differences |
| `git status --porcelain --untracked-files=all` | empty |

## Results files and SHA-256

None. No `summary.json`, `manifest.json` or episodes were produced.

## What is needed before a run (human steps, protocol order, TRD §7.6)

1. Yelzhan's written agreement to run, and a team decision to leave the G4-I path (a recorded decision).
2. G2: final configs (`test = 400`, `[tuning]`, seeds), operator exposure and split-identity checks,
   `protocol/tier1-v1.prereg.toml`, RESEARCH_LOG preregistration entry, tag `tier1-v1-prereg`,
   human sign-off.
3. Tuning on the tune split in the registered environment (the recorded Mac, pin `148c36c8…2f6c`),
   committed.
4. G2b: gains lock and tag `tier1-v1-gains`.
5. One held-out attempt via `python -m fusionmind.cli evaluate --split test` on `main`, run by a
   human under AGENTS.md rule 1.
6. Apply the decision rule to the committed `summary.json`.

## Checklist for the human operator (recorded Mac only)

Added 2026-12-10. Sources: TRD §7.5–§7.6, `docs/IMPLEMENTATION_PLAN.md:26-27` (G2, G2b rows),
`docs/RESEARCH_LOG.md` 2026-12-08 entries. Every step below is human-only (AGENTS.md rule 1); agents may
only prepare drafts. All steps happen on `main` via merged PRs; the second teammate reviews each PR
(TRD §7.6). Values marked *draft* come from the unapproved G2 review copies quoted in
`wispo-materials/reports/PROMPT-CLAUDE-TIER1-RUN.md`, not from an approved source.

### Red now (as of 2026-12-10, `main` = `a5df440`)

- [ ] Team decision to leave the G4-I path (selected 2026-12-08) and Yelzhan's written agreement to run.
- [ ] ADR-007 Part B ("none fixed yet") and the open dev-analysis questions (rule to freeze, rule 5,
      5% a priori, training batch).
- [ ] Repository adoption PRs for the December 8 records: C-20 substitution and the TRD §7.3 same-host
      amendment ("takes effect when a reviewed PR … is merged").
- [ ] Final configs: `test` count, `[tuning]`, seeds (*draft*: `tune = 32`, `test = 400`,
      `test_resamples = 9999`, `test_seed = 20261203`, `tuning_seed = 20261201`, M = 1000, n_T = 32).
- [ ] No `protocol/`, no tags `tier1-v1-prereg` / `tier1-v1-gains`, no tune results.
- [ ] Registered environment: this check ran on Linux (pin `9b3ea637…753a`); the protected runtime
      needs the recorded Mac reproducing `148c36c8…2f6c`.

### Order of steps

**Before G2**
1. Close the red decisions above in writing (IMPLEMENTATION_PLAN §1.2 form), merge the adoption PRs.
2. On the recorded Mac: fresh `.venv` from `requirements-lock.txt` (Python 3.11), `pip install -e . --no-deps`,
   `pip check`; `python -m fusionmind.cli verify --environment` must print `148c36c8…2f6c`.
3. `ruff check .`, `ruff format --check .`, `pytest -q` green on the exact revision; CI green.
4. Merge the final configs (§7.5 G2-immutable items) via a reviewed PR.

**G2 — protocol freeze (TRD §7.6 step 1)**
5. Operator's exposure and split-identity checks (RESEARCH_LOG 2026-12-08), recorded.
6. Write and review `protocol/tier1-v1.prereg.toml`: `suite_version`, `suite_seed`, `test_split_id`,
   full `code_commit`, `verification_environment_sha256`, `[files]` with SHA-256 of every frozen config.
7. RESEARCH_LOG pre-registration entry; merge; tag `tier1-v1-prereg`; human G2 sign-off.
8. `python -m fusionmind.cli verify --frozen` passes.

**Tuning (step 2)**
9. Clean tree (`git status --porcelain --untracked-files=all` empty), on `main`, HEAD descends from
   `tier1-v1-prereg`: `python -m fusionmind.cli evaluate --split tune`.
10. Commit `results/tier1-v1/tune/<run_id>/` via a reviewed PR.

**G2b — gains freeze (step 3)**
11. Draft `protocol/tier1-v1.gains.toml` (gains of B1, B2, C, C_nom; joint tuning manifest hash).
12. `python -m fusionmind.cli verify --gains-lock <draft.toml>` passes.
13. Commit the gains lock; tag `tier1-v1-gains`; human G2b sign-off.

**Then (not part of this checklist):** one held-out attempt `evaluate --split test` (step 4), results
commit with `verify --ancestry` and `verify --summary` (step 5), and the 4-outcome rule on the
committed `summary.json`. A crash or refusal is never re-run without a RESEARCH_LOG deviation entry.

## Human decisions

Unchanged — pending human sign-off. G2, G2b and G4-I remain pending.
