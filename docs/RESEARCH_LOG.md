# Research Log
Entries are append-only. Corrections are added as new entries that reference the earlier one.

## 2026-11-23 — Initial design decision
- Decision: ship an honest dimensionless control demo before attempting any detailed domain model.
- Reason: needs immediate testability and transparent limitations.
- Evidence needed: concept review and validated source-based equations before claiming fusion propulsion performance.
- Open question: which fusion propulsion concept and what control research question can be responsibly defended?

## 2026-11-23 — Scientific scope selected (ADR-002)
- **Decision (team-approved):** Scope B, in tiers.
  - Tier 1 — reproducible robust-control benchmark on a dimensionless surrogate plant.
  - Tier 2 — reduced-order power-to-thrust propulsion-chain model with a parametric, uncertain power source; conditional on Gate G3.
  - Scope C (0-D plasma burn modelling) — deferred as future work.
- **Title:** registered title unchanged. Mandatory subtitle: *"A reduced-order, fusion-propulsion-inspired control and optimization study."*
- **Working research question (not pre-registered):** does derivative-free optimization of controller gains over a distribution of uncertain plants give better held-out tracking than classical nominal-model tuning, without increasing constraint violations?
- **Evidence labels:**
  - [E] established: rocket relations, standard control and optimization methods;
  - [S] simplifying assumptions: abstract surrogate plant, black-box power source, constant conversion efficiency, all parameter ranges;
  - [F] future: plasma physics, nozzle physics, thermal, real-device data, ML controllers.
- **Audit facts recorded (V0.1, observed 2026-11-23):**
  - the existing 4 unittest tests passed on the local Python 3.9.6 venv;
  - the V0.1 controller is feedforward + P (not pure P);
  - the V0.1 "final tracking error" metric is ≈ 0 in every configuration probed (targets 0, 20, 50, 70, 100, disturbance on/off);
  - at targets 0 and 100 the command is saturated for 72 of 80 steps.

  These are observations about the toy demo only. They are not research results.
- **Explicitly NOT done:** no hypothesis direction, effect size, threshold, sample size or budget has been fixed. **Pre-registration happens at Gate G2** (ADR-007), after M3.
- **No experiments have been run** under the new protocol, and no results exist.

## 2026-11-23 — Documentation corrections after independent review (supersedes parts of the scope entry above)
- **Type:** correction. Documentation only; no code, tests or results changed.
- **Primary comparator:** the working research question above is **superseded**. The proposed primary contrast is now candidate C (derivative-free optimization) vs. **B2, equal-budget grid search over the same PID gains, bounds and objective**. Nominal-model PID (B1) is kept as an additional reference (ADR-006, revised). This is still **not** a pre-registration.
- **Pre-registration strengthened (ADR-007, TRD §7.4):**
  - splits are now dev / tune / test;
  - the tune split is used only after Protocol freeze G2;
  - the test split only after Gains freeze G2b;
  - the evaluator guard refuses test runs without committed, hash-matching locks, on a dirty tree, or a second time.
- **Pairing (ADR-011):** plant parameters, external disturbances and measurement noise are pre-generated per episode from independent streams, so they are identical for every controller.
- **Simulation contracts (TRD §3):** defined disturbance input, actuator saturation feedback to the controller, back-calculation anti-windup, delay buffer initialized to `u_init`, normative update order, and t_k = k·dt with pre-update samples.
  - V0.1 records the post-update state per row; the golden-test mapping accounts for this (TRD §3.8).
- **Schedule (ADR-013):**
  - approvals are now staged by gate;
  - tuners moved to M4, before G2, so the M3 harness check uses only `legacy_ffp` and `pid_fixed` on the dev split;
  - the Tier 1 experiment is M5;
  - a protected evidence-and-rehearsal period of P working days follows Evidence freeze G4.
- **Tier 2:** optional future work (ADR-002 Amendment 1). It is built only if feasibility Gate G3 passes; the default is no-go.
- **Claims:** branding rule added. The title is always shown with the subtitle and a status line; result statements never use "AI" (ADR-003, ADR-004).
- **Still not done:** no hypothesis direction, thresholds, sample sizes, budget or seeds are fixed. No experiments run; no results exist.

## 2026-11-23 — FM-003 documentation corrections (supersedes the research-question wording of both entries above)
- **Type:** correction. Documentation only; no code, tests, configs or results changed.
- **Research question narrowed:** tracking performance only (C vs. equal-budget B2; B1 as reference). The phrase "without increasing constraint violations" is withdrawn for Tier 1; constraint violations are a Tier 2-only metric (ADR-008 Amendment 2).
- **Locks:**
  - tune runs require the prereg lock and **no** gains lock;
  - test runs require both locks plus a held-out reservation;
  - the ancestry checker is tested on fixtures (M3); real ancestry is verified after evaluation (M5).
- **Held-out reservation:** an authoritative remote ledger with first-writer-wins pushes, interrupted-run recovery, and permanent exposure of reserved identities (TRD §7.6). **Limitation recorded:** this does not prevent deliberate manual access to seeds or files.
- **Schedule:**
  - the complete experiment schedule (T-tune, E-P primary, E-S/E-A/E-X supplementary) and all evaluated controller configurations, including the ablation controller C_nom, are frozen at G2;
  - the configuration mutability table is in TRD §7.5;
  - fair tuning uses the same tuning batch, objective, bounds and budget, with failed evaluations counted (TRD §7.3).
- **Gates:** G4 has two variants (G4-E complete evidence; G4-I infrastructure-only); offline legacy and dev-split rehearsals are allowed in the protected period. The single G3 checklist is IMPLEMENTATION_PLAN §6.1.
- **Still not done:** no hypothesis direction, thresholds, sample sizes, budget, seeds or family roles fixed. No experiments run; no results exist.

## 2026-11-23 — Simplified experimental workflow (supersedes the held-out reservation design of the FM-003 entry above)
- **Type:** correction. Documentation only.
- The remote `protocol-ledger` branch and atomic reservation are **withdrawn** as disproportionate for a two-person team with one operator.
- **Replacement:** one canonical Git workflow on `main` (TRD §7.6):
  1. protocol freeze (tag);
  2. tuning;
  3. gains freeze (tag);
  4. held-out evaluation, with every attempt appended to the committed `ATTEMPTS.jsonl`;
  5. results commit (tag), with ancestry and summary verification;
  6. evidence review.
- **Kept safeguards:**
  - committed protocol before held-out access;
  - frozen configs and gains;
  - dev/tune/test splits;
  - paired inputs;
  - recorded seeds, commit, hashes and gains;
  - disclosure of repeated or interrupted attempts;
  - reproducible results and figures;
  - a new test `split_id` for any new protocol version.
- **Approval timing corrected:**
  - ADR-002 Amendment 1 moved to G0;
  - ADR-008 and U-17 moved to before M3;
  - U-16 moved to G1.
- **G4-I fallback** now needs only M1–M2 accepted.
- **Tier 2 wording:** result claims only after M7 completes; otherwise "designed, not implemented".
- Still no protocol values fixed; no experiments run; no results exist.

## 2026-11-23 — G0 decisions proposed for sign-off (NOT yet approved)
- **Type:** decision proposal. Recorded as **proposed**. It becomes approved only when both teammates sign the record below.
- **Proposed:**
  - ADR-002 Amendment 1 (Tier 1 is the finals deliverable; Tier 2 optional);
  - ADR-009 (modular architecture);
  - ADR-010 (Python 3.11, pytest, Ruff, NumPy, pandas, Streamlit);
  - U-13 (pip + fully pinned `requirements-lock.txt`);
  - ADR-012 (private GitHub repository, feature branches, PRs, GitHub Actions);
  - ADR-013 (staged gates, protected evidence and rehearsal period).
- **Compatibility findings:**
  1. The proposed stack omitted **pandas**, but V0.1 code and the planned CSV export use it. ADR-010 keeps it; confirm at sign-off.
  2. **Python 3.11 is not installed** on the developer machine (3.12.16 and 3.9.6 are). Installing it is the first step of M1-T1.
  3. `tomli` is dropped, because Python 3.11 has `tomllib`.
  4. Repository visibility could not be verified from the CLI; check it manually.
  5. A macOS-generated lock may miss Windows-only transitive packages; this is handled in M1-T7 (ADR-010).
- **G0 sign-off record:**
  - [ ] Teammate A — name: ______ date: ______ approves ADR-002 Am. 1, ADR-009, ADR-010, ADR-012, ADR-013, U-13
  - [ ] Teammate B — name: ______ date: ______ approves the same
  - When both boxes are signed, the ADR status lines are changed to "Accepted (G0, <date>)" in a separate commit.

## 2026-11-23 (Asia/Almaty) — G0 personal sign-off
- **Teammate A — Sanzhar:** Approved personally on 2026-11-23 (Asia/Almaty). The approval covers the seven items listed immediately before his confirmation in the WISPO FusionMind discussion:
  1. Tier 1 is the finals deliverable and Tier 2 is optional (ADR-002 Amendment 1).
  2. Modular Python architecture (ADR-009).
  3. Python 3.11 (ADR-010).
  4. NumPy, pandas and Streamlit (ADR-010).
  5. pytest and Ruff (ADR-010).
  6. pip and a fully pinned `requirements-lock.txt` (U-13 / ADR-010).
  7. Private GitHub repository, pull requests and GitHub Actions (ADR-012).
- [ ] **Teammate B — Yelzhan** — signature: ______; date: ______
- **Team G0 status:** Open. Both teammates' sign-offs are required to pass G0.

## 2026-11-24 — G0 approval record (supersedes the status lines of the two G0 entries above)
- **Type:** decision record. The earlier entries are left unchanged; this entry records the current status.
- **Decisions covered (all six G0 items, IMPLEMENTATION_PLAN §1.1):**
  1. ADR-002 Amendment 1 — Tier 1 is the finals deliverable; Tier 2 optional;
  2. ADR-009 — modular Python architecture;
  3. ADR-010 — Python 3.11, pytest, Ruff, NumPy, pandas, Streamlit;
  4. ADR-012 — private GitHub repository, feature branches, pull requests, GitHub Actions;
  5. ADR-013 — staged gates, protected evidence and rehearsal period;
  6. U-13 — pip with a fully pinned `requirements-lock.txt`.
- **Teammate A — Sanzhar: DIRECT approval of all six items, including ADR-013.**
  - Provenance: stated by Sanzhar (project owner) in a written instruction to the documentation assistant, recorded 2026-11-24.
  - This extends his 2026-11-23 approval, which did not list ADR-013.
- **Teammate B — Yelzhan: REPORTED agreement — SECONDHAND.**
  - Provenance: Sanzhar reported, in the same 2026-11-24 instruction, that Yelzhan agreed to all G0 decisions.
  - **No direct statement, signature or written confirmation from Yelzhan is recorded in this repository.**
  - The date and channel of Yelzhan's agreement are not recorded.
- **G0 status: PROVISIONAL.**
  - The 2026-11-23 rule requires both teammates' sign-off. One is direct; one is secondhand.
  - **Full PASS requires Yelzhan's direct confirmation**, by any one of:
    - his own signature line added below (via his own commit or PR);
    - a GitHub PR approval of this entry from his account;
    - a written message from him, quoted here with its date and channel.
- **Sign-off lines:**
  - [x] Sanzhar — direct — 2026-11-24
  - [ ] Yelzhan — direct confirmation: ______ date: ______ channel: ______
- **When Yelzhan confirms directly:** change "provisional" to "Accepted (G0, <date>)" in ADR-002 (Amendment 1), ADR-009, ADR-010, ADR-012, ADR-013, U-13 and IMPLEMENTATION_PLAN §1, in a separate commit.

## 2026-11-24 — G0 PASS (appended; the entries above are unchanged)
- **Type:** gate decision.
- **Approval policy:** IMPLEMENTATION_PLAN §1.2 (added 2026-11-24) now accepts **documented verbal approval** alongside written approval, labelled separately.
- **Decisions approved (all six G0 items):** ADR-002 Amendment 1, ADR-009, ADR-010, ADR-012, ADR-013, U-13.
- **Sanzhar — WRITTEN approval (direct).** Given in his written instructions on 2026-11-23 (items other than ADR-013) and 2026-11-24 (all six items, including ADR-013); see the two entries above.
- **Yelzhan — VERBAL approval, as reported by Sanzhar.**
  - Channel: phone call between Sanzhar and Yelzhan.
  - Items: all six G0 decisions.
  - Date of the call: **not specified**.
  - Reported by: Sanzhar, in writing, on **2026-11-24** (reporting date).
  - **No written signature or written message from Yelzhan exists.** This record is a report of a verbal approval, not a signature.
- **G0 status: PASS (2026-11-24)** under the policy in §1.2.
  - This supersedes the "Open" status of the 2026-11-23 entry and the "PROVISIONAL" status of the earlier 2026-11-24 entry.
  - Both of those entries are kept as history.
- **Optional follow-up:** if Yelzhan later confirms in writing, append a new entry. The gate result does not change.

## Held-out evaluation log
*Every held-out attempt recorded in `results/<suite>/test/ATTEMPTS.jsonl` is mirrored here: attempt ID, date, protocol version, outcome, deviation ID if any. **No attempts yet.***

## Unresolved decisions (open as of 2026-11-23)
| ID | Decision | Blocks | Owner |
|---|---|---|---|
| U-01 | Exact WISPO finals date | Gate calendar, G3 feasibility | Team (R-1) |
| U-02 | Judging criteria, presentation format, whether subtitle and "AI" interpretation are acceptable | ADR-003, ADR-004 | Team (R-1) |
| U-03 | Staged ADR approvals — single source: IMPLEMENTATION_PLAN §1.1 (G0: ADR-002 Amendment 1, ADR-009/010/012/013; G1: ADR-005/011; before M3: ADR-007 Part A, ADR-008; before M4: ADR-006; G2: ADR-003 claims part, ADR-004, ADR-007 Part B) | G0 … G2 | Both teammates |
| U-04 | Who verifies citations, and by when | G2, G3 | Team |
| U-05 | Nominal PID tuning method for B1 and its verified source | M4-T1 | Developer + R-2 |
| U-06 | Candidate optimizer: cross-entropy method (proposed) vs. CMA-ES | M4-T3 | Developer |
| U-07 | Primary metric (IAE proposed). Primary comparator **proposed as B2** (equal-budget grid search), with B1 as reference (ADR-006, revised 2026-11-23) — awaiting approval | G2 | Both |
| U-08 | Sample size per family, `budget_episodes`, bootstrap resamples, decision thresholds | G2 | Both |
| U-09 | Machine-readable mirror of the citation register (location and format) for test T-PRV-04 | M4 | Developer |
| U-10 | Tier 2 parameter ranges and whether any can be sourced from verified concept literature (only relevant if G3 is considered) | G3, M7 (optional) | R-3 |
| U-11 | Whether demo script / Q&A live in the repository | M6 | Team |
| U-12 | Licence, and judge access to the code (private repository proposed in ADR-012) | Before any external sharing; not a G0 item | Team |
| U-13 | **Decided — G0 PASS (2026-11-24):** Python 3.11; pip with a fully pinned `requirements-lock.txt` (ADR-010) | G0 (closed) | Both teammates |
| U-14 | Whether ADR-001 should be marked "superseded in part by ADR-002" | Docs hygiene | Team |
| U-15 | Length P of the protected evidence-and-rehearsal period (proposed ≥ 3 wd) | G1 | Team |
| U-16 | Anti-windup method (back-calculation proposed; conditional integration as alternative), the Tt rule and the derivative-filter constant | G1 (needed by M2-T5) | Developer |
| U-18 | ~~Authoritative remote ledger~~ — **withdrawn 2026-11-23**: replaced by the Git workflow of TRD §7.6 (no decision needed) | — | — |
| U-19 | Which scenario families are `primary` vs. `supplementary` | G2 | Both |
| U-17 | Default `u_init` rule (equilibrium input x0/K proposed) and whether any scenario needs a different one | Before M3 (needed by M3-T3) | Developer |

## Citation register
**Status values:**
- *Unverified* — candidate only; must not be cited publicly.
- *Verified* — a teammate opened the source and confirmed the exact claim; page or section recorded.
- *Rejected* — not to be used.

**No entry is verified yet.** The bibliographic details below are from memory and must be checked against the actual source.

| ID | Candidate source | Intended use | Tag | Status |
|---|---|---|---|---|
| C-01 | Degrave et al., *Nature* (2022) — deep reinforcement learning for magnetic control of tokamak plasmas (TCV) | Context: AI for fusion control is active research | Context | Unverified |
| C-02 | Kates-Harbeck, Svyatkovskiy & Tang, *Nature* (2019) — deep learning for disruption prediction | Context | Context | Unverified |
| C-03 | Goebel & Katz, *Fundamentals of Electric Propulsion* (2008) | [E] thrust, jet power, Isp relations | E | Unverified |
| C-04 | Åström & Murray, *Feedback Systems* | [E] PID, performance metrics | E | Unverified |
| C-05 | Rivera, Morari & Skogestad (1986), "Internal model control. 4. PID controller design", *Ind. Eng. Chem. Process Des. Dev.* | B1 tuning rules | E | Unverified |
| C-06 | Rubinstein & Kroese, *The Cross-Entropy Method* (2004) | Candidate optimizer | E | Unverified |
| C-07 | Hansen, "The CMA Evolution Strategy: A Tutorial" (arXiv) | Alternative optimizer | E | Unverified |
| C-08 | Mania, Guy & Recht (2018), "Simple random search provides a competitive approach to reinforcement learning" | Stretch FR-S-03; naming rule (ADR-004) | E | Unverified |
| C-09 | Efron & Tibshirani, *An Introduction to the Bootstrap* (1993) | Bootstrap CI method | E | Unverified |
| C-10 | Jahn, *Physics of Electric Propulsion* (1968) | Alternative source for [E] relations | E | Unverified |
| C-11 | Project Daedalus final report, *JBIS* supplement (1978) | Context: fusion-propulsion concept studies | Context | Unverified |
| C-12 | Direct Fusion Drive / PFRC concept papers (Princeton Satellite Systems / PPPL authors) — **primary paper not yet identified** | Context; possible Tier 2 range motivation | Context / S | Not located |
| C-13 | Standard defining standard gravity g₀ — **source not yet identified** | T-PHY-04 | E | Not located |
| C-14 | Freidberg, *Plasma Physics and Fusion Energy* (2007) | Scope C (future) only | F | Unverified |
| C-15 | Bosch & Hale (1992), fusion cross-section / reactivity fits, *Nuclear Fusion* | Scope C (future) only | F | Unverified |
| C-16 | Lawson (1957), *Proc. Phys. Soc. B* | Scope C (future) only | F | Unverified |

### Verification schedule aligned with Tier 1 (FM-003)
| Required by | Entries | Condition |
|---|---|---|
| Before M4 | C-05 (B1 rule); C-06 **or** C-07 (whichever optimizer U-06 selects) | Always (Tier 1 uses them in configs or methods) |
| Before G2 | C-09 (bootstrap); C-04 (only if metric definitions are cited) | Always / if cited |
| Before G4 | C-01, C-02, C-11 | Only if used in presentation materials |
| G3 only | C-03 or C-10, C-12, C-13 | Only if Tier 2 is considered |
| Only if FR-S-03 | C-08 | Stretch goal only |
| Not required | C-14, C-15, C-16 | Scope C future work; cite only after verification, if mentioned at all |

## Template for future entries
- Date:
- Type: decision / pre-registration / run / deviation / correction
- Research question:
- Source(s) (register IDs, verified only):
- Assumptions (with [E]/[S]/[F] tags):
- Experiment configuration (suite version + hash, config hash, seeds, `run_id`):
- Observation (with file path):
- Interpretation:
- Limitation:

## 2026-11-24 (Asia/Almaty) — M1 engineering verification

- **Environment:** macOS 26.6.2 (ARM64), CPython 3.11.18, pip 26.2.2, NumPy 2.4.6, pandas 3.1.1, Streamlit 1.67.0, pytest 9.2.0, and Ruff 0.17.6.
- **Offline installation:** downloaded the macOS wheels and the pinned setuptools 80.9.0 build backend ahead of time. Installed the lock and the editable package in a fresh venv with `--no-index --find-links` and the pip cache disabled. The macOS sandbox rejected a test connection outside loopback. The constrained editable `[dev]` install, `pip check`, wheel build, and import from outside the checkout all passed.
- **Offline launch:** with the same network policy, the headless Streamlit server bound to `127.0.0.1`. The health endpoint and app root returned HTTP 200, and Streamlit AppTest rendered three metrics without exceptions. The project configuration disables telemetry. Launching an installed environment uses no wheelhouse.
- **Compatibility:** T-LEG-01..04 passed. Ruff lint and formatting checks passed. All 42 golden cases matched the original Git blob and current `simulate` output exactly. The full SHA-256 and fixture provenance are recorded in `tests/data/README.md`.
- **CI and platform checks:** actionlint 1.7.7 accepted the PR, main-push, and manual trigger configuration. All 40 CPython 3.11 Windows x64 wheels and their active dependency metadata matched the lock in the local metadata check. Hosted macOS and Windows jobs and native Windows offline installation remain unverified.
