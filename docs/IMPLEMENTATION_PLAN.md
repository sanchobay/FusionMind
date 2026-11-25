# Implementation Plan — Tier 1 finals deliverable
**Version:** 0.5 | **Date:** 2026-11-23 | **Status:** Draft — Tier 1 scope approved (ADR-002); Amendment 1 and the schedule and gates (ADR-013) accepted at **G0 PASS on 2026-11-24** (approval policy §1.2; RESEARCH_LOG)

*FusionMind — a reduced-order, fusion-propulsion-inspired control and optimization study.*

## 0. Planning basis
- **Tier 1 is the required MVP.** Tier 2 (M7) is optional, only if G3 passes (§6.1), and never displaces the protected period.
- **Capacity:** one developer, who is also the single operator for tuning and held-out runs. The second teammate owns the research track (§10) and the reviews.
- **R-day = 2026-12-10 — the team-confirmed readiness deadline** (Sanzhar, 2026-11-24). All deliverables must be complete before it. **It is not a verified official presentation date**: the official WISPO presentation date is still unverified (U-01). If it turns out to be earlier than R-day, the calendar is re-planned. Gate dates (§1.3) are targets set backwards from R-day; effort is in working days (wd) and is unvalidated.
- **Protected period:** **2026-12-07 to 2026-12-09** (Mon–Wed, P = 3 working days before R-day). **Accepted (G1) on 2026-11-24** (U-15). It starts at G4.
- **The experimental workflow is defined once, in TRD §7.6.** This plan only schedules it.

| Path | Sequence | Effort (unvalidated) |
|---|---|---|
| Main | G0 → M1 → G1 → M2 → M3 → M4 → G2 → M5 (workflow steps 2–5, incl. G2b) → M6-E → G4-E → protected period | ≈ 12–14 wd + P |
| Fallback | … → (as far as accepted, at least M2) → M6-I → G4-I → protected period | ≥ ≈ 6 wd + P |
| Optional | G3 (after M5) → M7, which must finish before the G4 date | ≈ 5–6 wd |

## 1. Gates
**No gate needs an artifact produced by a later milestone.**

| Gate | When | Pass condition (artifacts produced by) | Sign-off |
|---|---|---|---|
| **G0 Engineering start** | Before M1 | The §1.1 approvals for G0. **Status: PASS (2026-11-24)** under §1.2 — Sanzhar: written approval; Yelzhan: verbal approval by phone, as reported by Sanzhar (call date not specified; no written signature). See RESEARCH_LOG 2026-11-24 "G0 PASS" | Both |
| **G1 Foundation** | End of M1 | **Status: PASS (2026-11-24)** — §1.2 sign-off recorded (Sanzhar written; Yelzhan verbal, in person, as reported by Sanzhar). Hosted macOS and Windows CI success is team-reported (RESEARCH_LOG "G1 PASS"). CI green on macOS + Windows from a fresh clone; T-LEG-01..04 under pytest (M1); §1.1 approvals for G1; **team readiness deadline (R-day) recorded and the gate calendar written here (§1.3)**. The verified official presentation date is **not** required for G1 | Developer + reviewer |
| **G2 Protocol freeze** = workflow step 1 | End of M4 | **Status: Pending.** Fixture-based guard and ancestry tests green: T-INT-01..06, 09..12 (M3); tuner tests T-TUN-01..10 and T-PRV-04/05 (M4); final configs for suite, parameters, controllers and experiment schedule (drafted M3-T3, M3-T4, M4-T4); pre-registration entry + prereg lock committed and tagged; §1.1 approvals for G2 | Both |
| **G2b Gains freeze** = workflow step 3 | During M5, after M5-T1 | **Status: Pending.** Tuning results committed (M5-T1); gains lock committed and tagged | Both |
| **G3 Tier 2 feasibility** (optional) | After M5 | Checklist §6.1. **Default: no-go** | Both |
| **G4-E Evidence freeze — complete** = workflow step 6 | End of 2026-12-06 (target; R-day − P) | Workflow steps 4–5 complete (M5); T-INT-08 passed (M5-T4); evidence pack M6-E; claims checklist TEST_PLAN §8, E variant; tag `evidence-v1` | Both |
| **G4-I Evidence freeze — infrastructure only** | End of 2026-12-06 (target; R-day − P), when G4-E is not reachable | M1 and M2 accepted at minimum; infrastructure pack M6-I listing exactly which milestones are accepted and which are pending; **no** tune- or test-split numbers anywhere; any live runs labelled "dev split · illustrative · not evidence"; if a held-out attempt was started but not completed, it is disclosed (TRD §7.6); claims checklist, I variant; tag `infra-v1` | Both |

Exactly one of G4-E / G4-I is signed. No switch from one to the other during the protected period.

### 1.1 Approvals and decisions required (timed by first use)
| Required by | ADRs | Open decisions | First used in |
|---|---|---|---|
| **G0** | ADR-002 Amendment 1, ADR-009, ADR-010, ADR-012, ADR-013 | U-13 | M1 (packaging, CI); the Tier 1-only critical path |
| **G1** | ADR-005, ADR-011 | U-01, U-15, **U-16** (anti-windup, needed by M2-T5) | M2 |
| **Before M3 — approvals complete** | ADR-007 Part A, ADR-008 (including all five §6 choices) | U-17 (`u_init` rule, needed by M3-T3) | M3 |
| **Before M4** | ADR-006 (incl. Amendment 2) — **Accepted 2026-11-25** | U-05, U-06, U-09 — **Accepted 2026-11-25** (§1.2: Sanzhar written; Yelzhan verbal, in person, as reported by Sanzhar; RESEARCH_LOG "M4 team approval finalized"). Source verification of C-05 and C-18 is separate and still pending | M4 |
| **G2** | ADR-003 (claims part), ADR-004, ADR-007 Part B | U-07, U-08, U-19 | M5, M6 |
| G3 (optional) | New Tier 2 ADR | U-10 | M7 |

The pre-M3 approval requirement is complete under §1.2. Sanzhar gave written approval, and Yelzhan gave verbal approval in person, as reported by Sanzhar on 2026-11-24. See the [team approval record](RESEARCH_LOG.md#2026-11-24--pre-m3-team-approval-complete).

Until G2, the claims rules of ADR-003 and ADR-004 apply **provisionally** to all documentation, as already done in the README and the BRD.

### 1.2 Approval policy (added 2026-11-24)
A gate sign-off marked "Both" needs an approval from **each** teammate, in one of these forms:

| Form | Accepted evidence | How it is labelled |
|---|---|---|
| **Written (direct)** | The teammate's own signature line or commit, a PR approval from their account, or their own written message quoted with its date and channel | "written approval" |
| **Verbal (documented)** | A spoken approval (in person or by call), recorded in RESEARCH_LOG with: who approved, which items, the channel, who reported it, and the reporting date. If the date of the conversation is not known, it is written as "not specified" — never estimated | "verbal approval, as reported by <reporter>" |

**Rules:**
- The two forms are always labelled differently. A verbal approval is never recorded as a signature.
- A teammate may later add written confirmation of a verbal approval. That is recorded as a new log entry; it does not change the gate result.
- A teammate may dispute a recorded verbal approval. The gate then returns to "open" until it is resolved, and this is logged.

### 1.3 Calendar targets (2026-11-24; targets, not guaranteed completion dates)
| Window | Work | Gate targets | Effort vs. window |
|---|---|---|---|
| Nov 24–25 (Tue–Wed) | G1 decisions and sign-off; M2 preparation | **G1:** Nov 25 | — |
| Nov 26–29 (Thu–Sun) | M2 simulation core; M3 harness and guards | — | ≈ 5–5.5 wd in 4 days — **tightest window**; needs weekend work |
| Nov 30–Dec 3 (Mon–Thu) | M4 tuners → **G2** → M5 (tuning → G2b → held-out evaluation → results) | **G2:** Dec 1; **G2b:** Dec 2; held-out evaluation and results: Dec 3 | ≈ 3.5–4 wd in 4 days |
| Dec 4–6 (Fri–Sun) | M6 dashboard, poster, presentation, evidence pack | **G4-E or G4-I:** end of Dec 6 | ≈ 2–2.5 wd in 3 days |
| **Dec 7–9 (Mon–Wed)** | **Protected period:** final validation, offline demonstrations, backups, poster review, rehearsal. **No new experimental work** (§8) | — | 3 wd |
| **Dec 10 (Thu)** | **R-day — readiness deadline** | — | — |

**Checkpoints:**
- **End of Nov 29:** if M3 is not accepted, compress using the scope-reduction ladder (§11). Never by cutting the protected period.
- **End of Dec 3:** if the held-out evaluation and T-INT-08 are not complete, M6 runs as **M6-I**, and the evidence freeze is **G4-I**.
- **Tier 2 (M7)** is optional and has **no slot** in this calendar. G3 stays at its default no-go unless the team explicitly re-plans.

## 2. M1 — Foundation (≈ 1.5–2 wd) · after G0
| Task | Description | Files |
|---|---|---|
| M1-T1 | Install Python 3.11 (not present on the dev machine as of 2026-11-23) and create the venv | local |
| M1-T2 | Installable package, `requires-python = ">=3.11,<3.12"`, runtime + `[dev]` extra | `pyproject.toml` |
| M1-T3 | Imports → `fusionmind` | `app.py`, `tests/test_model.py` |
| M1-T4 | pytest migration (T-LEG-01..04) | `tests/test_model.py` |
| M1-T5 | Fully pinned lock via pip (`pip freeze --exclude-editable`); remove `requirements.txt` | `requirements-lock.txt` |
| M1-T6 | Telemetry off (T-UI-05 config check) | `.streamlit/config.toml` |
| M1-T7 | CI: pytest + Ruff, macOS + Windows, Python 3.11, install from the lock | `.github/workflows/ci.yml` |
| M1-T8 | Golden arrays from commit `2a8c4c0` | `tests/data/` |

**Acceptance criteria:** CI green from a fresh clone; `import fusionmind` works anywhere; no `.venv` tracked; an offline launch recorded.

## 3. M2 — Simulation core (≈ 2.5–3 wd) · after G1
| Task | Description | Files |
|---|---|---|
| M2-T1 | Parameters, config, canonical hashing | `parameters.py`, `config.py` |
| M2-T2 | `EpisodeInputs` (copied, read-only), three-stream seeding | `sim/inputs.py` |
| M2-T3 | Actuator (clip, flag, delay FIFO) | `sim/actuator.py` |
| M2-T4 | Surrogate plant (+ legacy bounds) | `plants/` |
| M2-T5 | `legacy_ffp`, PID (U-16), `pid_fixed` | `controllers/` |
| M2-T6 | Runner (TRD §3.5) | `sim/runner.py` |
| M2-T7 | Compatibility wrapper | `model.py` |
| M2-T8 | Tier 1 parameter file | `configs/parameters/tier1.toml` |
| M2-T9 | Tests: T-MOD-01..10, T-CTL-01..05 and 07..10, T-REP-01, 06..11, T-PRV-03 (preconditions per TEST_PLAN §4.0) | `tests/` |

## 4. M3 — Harness and workflow guards (≈ 2.5 wd) · after M2
The pre-M3 approvals are complete (§1.1).

| Task | Description | Files |
|---|---|---|
| M3-T1 | Metrics, windows and episode status per ADR-008 §1–4 | `metrics.py` |
| M3-T2 | Statistics per ADR-008 §5 (failure accounting, lower medians, paired Δ encoding, stratified non-interpolating bootstrap) | `stats.py` |
| M3-T3 | Suite draft: splits, family roles and response types (step/disturbance), `u_init_rule` per family, clipping detection, `r_initial == x0` check (TRD §3.4, U-17) | `configs/suites/tier1-v1.toml`, `scenarios/` |
| M3-T4 | Experiment-schedule draft and executor | `configs/experiments/tier1-v1.toml`, `evaluator.py` |
| M3-T5 | Evaluator, provenance, manifest v3 | `evaluator.py`, `provenance.py` |
| M3-T6 | CLI guards (TRD §7.6), `ATTEMPTS.jsonl` writer, ancestry checker | `protocol.py`, `cli.py` |
| M3-T7 | Dev-split harness check with `legacy_ffp` and `pid_fixed`; runtime recorded (NFR-05) | `results/tier1-v1/dev/` |
| M3-T8 | Tests: T-MET (except 06), T-STA-*, T-SCN-01..04, T-SCN-05, T-REP-02/03/05, T-CMP-01..03, T-CMP-08 (fixture schedule), T-CTL-06 (M3 set), T-INT-01..06, T-INT-09..12 (fixture repositories and locks), T-PRV-01/02 | `tests/` |

**M3-T7 checklist after the implementation commit**

1. From the repository root on the team laptop, verify the M3 commit SHA and a clean tracked and untracked working tree. Use the pinned Python 3.11 environment.
2. Run the dev evaluation and capture `real` wall-clock seconds from `time -p`. This measures the full CLI invocation, including loading and publication.

   ```sh
   test -z "$(git --no-optional-locks status --porcelain=v1 --untracked-files=all)" &&
     /usr/bin/time -p .venv/bin/python -m fusionmind.cli evaluate --suite tier1-v1 --split dev
   ```

3. Record the printed run directory under `results/tier1-v1/dev/<run_id>/`. Run `.venv/bin/python -m fusionmind.cli verify --summary <run-directory>` and confirm the manifest has the expected commit, `code_dirty: false`, and only dev provenance.
4. Record the wall-clock time, platform, commit, evaluated episode count and total payload size in the research log as a development harness check. The run uses the draft dev schedule.

## 5. M4 — Tuners (≈ 2 wd) · after M3 and ADR-006
| Task | Description | Files |
|---|---|---|
| M4-T1 | B1 nominal rule (C-05 verified) | `tuning/nominal.py` |
| M4-T2 | B2 grid search (exactly M points, ADR-006 A2–A3) | `tuning/grid.py` |
| M4-T3 | C optimizer (CEM per ADR-006 A1; its primary CE reference C-18 verified (U-06); C-06 optional if accessible) and C_nom | `tuning/cem.py` |
| M4-T4 | Shared objective, tuning batch `T`, budget and failure accounting (A4–A5); tuning driver and outputs (A10), including the M3 integration points in TRD §7.3; controller config draft with `source_id`s | `tuning/common.py`, `configs/controllers/tier1.toml` |
| M4-T5 | Tests: T-TUN-01..10, T-CTL-06 (full set), T-REP-07 (full set), T-PRV-04, T-PRV-05 — **dev split and fixture locks only** | `tests/` |
| M4-T6 | Write the pre-registration; finalize the configs; commit the prereg lock; tag **→ G2** (workflow step 1) | `protocol/`, `docs/RESEARCH_LOG.md` |

## 6. M5 — Tier 1 experiment (≈ 1.5–2 wd) · after G2. Workflow steps 2–5 of TRD §7.6
| Task | Workflow step |
|---|---|
| M5-T1 | 2 — tuning (B2, C, C_nom; B1 computed); commit the tuning results |
| M5-T2 | 3 — gains lock; tag **→ G2b** |
| M5-T3 | 4 — single held-out evaluation; `ATTEMPTS.jsonl` |
| M5-T4 | 5 — results commit; tag; `cli verify --ancestry` (T-INT-08) and `--summary`; T-CMP-04/05/07/08 |
| M5-T5 | RESEARCH_LOG: outcome per the pre-registered rule; held-out evaluation log; deviations |

### 6.1 G3 — the only Tier 2 feasibility checklist
- [ ] M5 is complete and T-INT-08 passed.
- [ ] Remaining wd before the G4 date ≥ remaining M6 + all of M7 (§9) + 1 wd.
- [ ] Register entries C-03 (or C-10) and C-13 are Verified; every Tier 2 range is sourced from a Verified entry or tagged "assumed".
- [ ] The Tier 2 ADR is approved.
- [ ] No Tier 1 locked artifact will change.

The decision is logged in RESEARCH_LOG.

## 7. M6 — Presentation pack and minimal dashboard (≈ 2–2.5 wd)
| Variant | Depends on | Content |
|---|---|---|
| **M6-E** | M5 | Figures and tables from the test `run_id`, with primary and supplementary blocks labelled; Results tab |
| **M6-I** | M2 at minimum | Architecture, accepted-milestone list, test-coverage summary, protocol status ("frozen at G2" or "draft"); **no** Results tab; no comparative numbers |

**Common to both:**
- banner and status line;
- Run tab (dev split);
- Assumptions, Claims and Legacy tabs;
- replace the 🛰️ icon;
- tests T-UI-01..05, T-INT-07, T-REP-04 (M6-E only);
- final README, TRD §1 and RESEARCH_LOG status.

A sensitivity tab is P1.

## 8. Protected period (2026-12-07 to 2026-12-09, proposed)
- **Allowed:**
  - final validation of already-frozen artifacts;
  - poster review;
  - rehearsals;
  - slide and script text;
  - Q&A;
  - **offline runs of the legacy demo and of dev-split illustrative episodes**;
  - backup recording;
  - crash-only `app.py` fixes with green CI that change no displayed result.
- **Not allowed:**
  - tune or test runs or new held-out attempts;
  - edits to `results/`, `protocol/`, frozen configs or evaluated code;
  - Tier 2 work.
- **Exit:** timed 90-second demo, recorded dry run, backup recording checked.

## 9. M7 — Optional Tier 2 (≈ 5–6 wd; only if G3 = go; must finish before the G4 date)
| Task | Description |
|---|---|
| M7-T1 | `physics/rocket.py`, T-PHY-01..04 |
| M7-T2 | `plants/propulsion_chain.py`, T-PHY-05/06 |
| M7-T3 | `configs/parameters/tier2.toml`, T-PRV-04 |
| M7-T4 | Tier 2 protocol: its own run of the TRD §7.6 workflow, with its own new test `split_id` |
| M7-T5 | Evaluation, T-CMP-06, T-MET-06 |
| M7-T6 | UI (FR-T2-02/03, T-UI-06) |
| M7-T7 | Documentation |
| M7-T8 | Tier 2 claims review (TRD §9.2 Tier 2 row) |

If any M7 task is incomplete at the G4 date, Tier 2 is shown at most as "designed, not implemented".

## 10. Research track (second teammate)
| Task | Description | Needed by |
|---|---|---|
| R-1 | Verify the official presentation date, format and judging criteria (U-01 official part, U-02); re-plan if the date is earlier than R-day | As soon as possible; before G4 |
| R-2 | Verify citations per the RESEARCH_LOG Tier 1 verification schedule | before M4 / G2 / G4, as listed there |
| R-3/R-4 | Tier 2 sources and g₀ (C-13), only if G3 is considered | G3 |
| R-5 | Draft the pre-registration | G2 |
| R-6 | Review each workflow-step PR; independent claims review | G2 … G4 |

## 11. Scope-reduction ladder (P is never reduced)
1. Tier 2 (default no-go).
2. Sensitivity tab → static figure.
3. **Before G2 only:** shrink the E-S grid or drop E-A / E-X.
4. Take the G4-I path.

**Never** present dev-split, tune-split or unrun numbers as evidence.

## 12. Working protocol
- One task = one branch = one PR; no merge on red CI.
- Workflow steps 1–5 each land as a reviewed PR on `main`.
- `protocol/` files, `ATTEMPTS.jsonl` and the workflow tags are never edited or moved. Changes need a new protocol version with a new test `split_id` and a deviation entry.
