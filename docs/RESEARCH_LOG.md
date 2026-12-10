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

## 2026-11-24 (Asia/Almaty) — M1 engineering verification

- **Environment:** macOS 26.6.2 (ARM64), CPython 3.11.18, pip 26.2.2, NumPy 2.4.6, pandas 3.1.1, Streamlit 1.67.0, pytest 9.2.0, and Ruff 0.17.6.
- **Offline installation:** downloaded the macOS wheels and the pinned setuptools 80.9.0 build backend ahead of time. Installed the lock and the editable package in a fresh venv with `--no-index --find-links` and the pip cache disabled. The macOS sandbox rejected a test connection outside loopback. The constrained editable `[dev]` install, `pip check`, wheel build, and import from outside the checkout all passed.
- **Offline launch:** with the same network policy, the headless Streamlit server bound to `127.0.0.1`. The health endpoint and app root returned HTTP 200, and Streamlit AppTest rendered three metrics without exceptions. The project configuration disables telemetry. Launching an installed environment uses no wheelhouse.
- **Compatibility:** T-LEG-01..04 passed. Ruff lint and formatting checks passed. All 42 golden cases matched the original Git blob and current `simulate` output exactly. The full SHA-256 and fixture provenance are recorded in `tests/data/README.md`.
- **CI and platform checks:** actionlint 1.7.7 accepted the PR, main-push, and manual trigger configuration. All 40 CPython 3.11 Windows x64 wheels and their active dependency metadata matched the lock in the local metadata check. Hosted macOS and Windows jobs and native Windows offline installation remain unverified.

## 2026-11-24 — G1 decision record (gate still OPEN)
- **Type:** decision record plus a placement note. Earlier entries are unchanged.
- **Placement note:** the "M1 engineering verification" entry directly above was moved **verbatim** from below the "Template for future entries" heading to its chronological position. Its content is byte-identical; the previous layout is preserved in Git history (commit `10e1e5d`).
- **Decisions recorded** (team technical direction, written by Sanzhar on 2026-11-24; formal approval at the G1 sign-off under IMPLEMENTATION_PLAN §1.2):
  1. **ADR-005 Amendment 1:**
     - `int`/`float` parameter types, with an `int_uniform` distribution for the delay `d`;
     - load-time validation (K > 0, 0 < α ≤ 1, d ≥ 0);
     - exemptions for V0.1 constants, deterministic test fixtures, and decided structural constants (N = 10).
  2. **ADR-011, consolidated Decision:**
     - integer episode keys (split_id: dev 0, tune 1, test 2; new test IDs for new protocol versions);
     - explicit `scenario_index`;
     - `SeedSequence(suite_seed, spawn_key=(split_id, scenario_index, sample_index))` spawned in the order params, disturbance, noise;
     - canonical JSON and the `EpisodeInputs` hash recipe;
     - results layout `results/<suite>/<split>/<run_id>/`.
  3. **U-16 — adopted:** the back-calculation PID convention of TRD §3.6.
     - `I[0] = u_init`; integrator disabled when Ki = 0; D on measurement with filter `a = Tf/(Tf+dt)`, `b = Kd/(Tf+dt)`;
     - `I ← I + dt·Ki·e + (dt/Tt_eff)·(u_applied − u_cmd)`;
     - Tt = √(Ti·Td) or Ti; `Tt_eff = max(Tt, dt)`; Tf = Td/10;
     - fixed rules, identical for all compared controllers, never tuned; `ConfigError` validation rules.
     - New tests T-CTL-10 and T-REP-11.
  4. **U-15 — proposed:** P = **3 working days** of protected evidence-and-rehearsal time before the presentation. It is to be confirmed against the official finals schedule, which is not yet known.
- **Hosted CI evidence:**
  - **Independently verified** (`git ls-remote origin`, 2026-11-24): pull request **#2** exists. Its head `refs/pull/2/head` is `10e1e5dec92332dea49a55ca606b5f7031a0e67d`, identical to `feature/m1-foundation` at the time of checking. GitHub's test-merge commit `refs/pull/2/merge` is `c670f373c2f9779d3134b3169d16bfcf1ed40a78`.
  - **Team-reported, NOT independently verified:** the team observed **successful macOS and Windows checks on PR #2** after the latest M1 synchronization. No workflow run URL, run ID or check result could be read from this environment (no `gh` CLI, and no API access to the private repository). They are therefore not recorded here.
  - To complete: paste the run URL(s) and the commit SHA the checks ran on.
- **G1 status: OPEN.** Remaining blockers:
  - (a) U-01: official finals date unknown, so no gate calendar;
  - (b) U-15: P = 3 needs confirmation against that schedule;
  - (c) hosted CI run links not yet recorded;
  - (d) G1 sign-off of ADR-005, ADR-011 and U-16 under §1.2.

## 2026-11-24 — G1 calendar and decision status (gate still OPEN; earlier entries unchanged)
- **Type:** planning decision and evidence record.
- **U-01 (partly resolved):** **2026-12-10 is the team-confirmed readiness deadline**, as stated in writing by Sanzhar (project owner) on 2026-11-24. **It is not a verified official presentation date**; the official WISPO date remains unverified.
- **U-15 (proposed):** a protected period of **2026-12-07 to 2026-12-09**, pending team sign-off.
- **Calendar targets:** IMPLEMENTATION_PLAN §1.3. These are targets, not guaranteed completion dates:
  - G1 Nov 25;
  - M2–M3 Nov 26–29;
  - M4–M5 Nov 30–Dec 3 (G2 Dec 1, G2b Dec 2);
  - M6 Dec 4–6;
  - G4 end of Dec 6;
  - protected period Dec 7–9;
  - readiness deadline Dec 10.
  - Tier 2 (M7) has no slot and stays optional.
- **Unchanged decisions:** ADR-005 Amendment 1, the ADR-011 consolidated Decision, and U-16 (TRD §3.6) are kept as recorded in the G1 decision record above.
- **Hosted CI evidence:**
  - **Verified** (`git ls-remote origin`, re-checked 2026-11-24): `refs/pull/2/head` = `refs/heads/feature/m1-foundation` = `10e1e5dec92332dea49a55ca606b5f7031a0e67d`.
  - **Team-reported, not independently verified:** successful GitHub Actions checks on macOS and Windows for PR #2. No run URL or job ID is recorded.
  - **Scope note:** any such checks cover commit `10e1e5d`. They do **not** cover the documentation changes made afterwards and not yet committed.
- **G1 status: OPEN.** Items needed to pass:
  1. team sign-off of ADR-005, ADR-011, U-16 and U-15 (both teammates, IMPLEMENTATION_PLAN §1.2);
  2. hosted CI evidence for macOS and Windows: a run link, or a written observation naming the commit SHA the checks ran on.

## 2026-11-24 (Asia/Almaty) — Sanzhar’s written G1 approval

- **Sanzhar — direct written approval.** In his ChatGPT message dated 2026-11-24 (Asia/Almaty), Sanzhar approved these four G1 decisions:
  1. ADR-005 Amendment 1.
  2. ADR-011, consolidated Decision.
  3. U-16, back-calculation anti-windup per TRD §3.6.
  4. U-15, protected rehearsal period December 7–9, 2026.
- **Yelzhan — G1 approval unconfirmed.** Team sign-off remains pending.
- **G1 status: OPEN.**

## 2026-11-24 — G1 hosted CI evidence (appended; earlier entries unchanged)
- **Type:** evidence record.
- **Run URL (supplied by Sanzhar, 2026-11-24):** https://github.com/sanchobay/FusionMind/actions/runs/45322973919
- **Team-reported, NOT independently verified:**
  - the team observed **successful** GitHub Actions checks on **macOS** and **Windows** for this run, after the M1 synchronization;
  - the team associates the run with commit `10e1e5d` (`10e1e5dec92332dea49a55ca606b5f7031a0e67d`).
- **Verification attempt (2026-11-24):**
  - the run's commit SHA, job list and conclusions **could not be checked independently**, because no authenticated access to the private repository was available (no `gh` CLI; the browser extension was not connected);
  - these details are therefore **not** recorded as verified, and no job IDs or job conclusions are recorded.
- **Independently verified context** (`git ls-remote origin`, 2026-11-24): `refs/pull/2/head` and `refs/heads/feature/m1-foundation` both point to `10e1e5dec92332dea49a55ca606b5f7031a0e67d`. This shows the commit was the PR #2 head. It does **not** prove the run above executed on it.
- **Scope:** checks on `10e1e5d` do not cover the documentation changes made afterwards and not yet committed. No code, test or dependency file has changed since `10e1e5d`.
- **Approvals:** Sanzhar's written G1 approval (entry above) is unchanged. **Yelzhan's G1 approval remains unconfirmed.**
- **G1 status: OPEN.**

## 2026-11-24 — G1 team approval record (appended; earlier entries unchanged)
- **Type:** approval record under IMPLEMENTATION_PLAN §1.2.
- **Items:** ADR-005 Amendment 1 (parameter provenance); ADR-011 (reproducibility, consolidated Decision); U-16 (back-calculation PID anti-windup, TRD §3.6); U-15 (protected rehearsal period 2026-12-07 to 2026-12-09).
- **Sanzhar — written approval (direct).** See the entry "Sanzhar's written G1 approval" above, which is unchanged.
- **Yelzhan — approval as reported by Sanzhar.**
  - Sanzhar reported, in writing on 2026-11-24 (reporting date), that Yelzhan **personally approved all four items**.
  - **Not supplied, and therefore not recorded:** the channel (call, in person, message, …) and the date of Yelzhan's approval.
  - **No written signature or written message from Yelzhan exists in this repository.**
- **Policy check (§1.2):**
  - this is not a written approval;
  - as a documented verbal approval it needs the approver, items, channel, reporter and reporting date;
  - **the channel is missing.** The record is therefore **incomplete**.
- **Hosted CI evidence (unchanged, not upgraded):** run https://github.com/sanchobay/FusionMind/actions/runs/45322973919. macOS and Windows success and the association with commit `10e1e5d` are **team-reported, not independently verified** (see the "G1 hosted CI evidence" entry above).
- **G1 status: OPEN.**
- **To pass G1,** either:
  - (a) Sanzhar supplies the channel of Yelzhan's approval, recorded here as a new entry (the conversation date may be "not specified"); or
  - (b) Yelzhan gives a written approval (own message, commit or PR approval).

  Then append a "G1 PASS" entry and set ADR-005, ADR-011, U-15 and U-16 to Accepted (G1).

## 2026-11-24 — G1 PASS

- **Sanzhar — written approval.** See the direct written approval dated 2026-11-24 above.
- **Yelzhan — verbal approval, as reported by Sanzhar.** He approved all four decisions: ADR-005 Amendment 1 (parameter provenance), ADR-011 (consolidated Decision), U-16 (back-calculation PID anti-windup per TRD §3.6), and U-15 (protected rehearsal period 2026-12-07 to 2026-12-09).
  - **Channel:** in person / face-to-face.
  - **Reporter:** Sanzhar.
  - **Report date:** 2026-11-24 (Asia/Almaty).
  - **Meeting date:** not specified.
- **Approval policy:** this entry supplies the channel required by IMPLEMENTATION_PLAN §1.2 and completes the team sign-off. It supersedes the earlier OPEN status.
- **M1 evidence:** T-LEG-01..04 passed under pytest as recorded in the M1 engineering verification entry. The hosted run link provides the CI evidence called for in the G1 calendar and decision entry: https://github.com/sanchobay/FusionMind/actions/runs/45322973919. The macOS and Windows successes and the run's association with commit `10e1e5d` are **team-reported, not independently verified**. The separate verification of PR #2's head is recorded in the hosted CI evidence entry.
- **Calendar:** U-15 is accepted for December 7–9, 2026. The team-confirmed readiness deadline is December 10, 2026, and the gate calendar is in IMPLEMENTATION_PLAN §1.3. The official presentation date remains unverified and is not a G1 requirement.

## 2026-11-24 — Pre-M3 decisions prepared for approval: ADR-007 Part A, ADR-008, U-17 (all still Proposed; earlier entries unchanged)
- **Type:** decision proposals; documentation only. No code, tests, configs or results changed; no experiment run.
- **ADR-008 (consolidated Decision):**
  - IAE is kept as the proposed primary metric;
  - step/disturbance family windows, step start y0 = y[s], settling time measured from the step with right-censoring;
  - total variation including the initial jump;
  - the episode failure policy;
  - failure-aware aggregation and paired comparison.
  - Five choices are flagged in ADR-008 §6 as **needing explicit team approval**, because they refine statistics wording that was never approved.
- **ADR-007 Part A:** added item 9 (failure policy → ADR-008 §4–§5) and item 10 (dev split unlimited but never confirmatory). All held-out safeguards are unchanged.
- **U-17 decision record (proposed):**
  - **Choice:** Tier 1 default `u_init_rule = "equilibrium"`: per episode, after sampling K, u_init = clip(x0/K, u_min, u_max). `fixed` (an explicit u_init within the limits) remains available.
  - **Rationale:** the plant starts at rest, so only the deliberate setpoint step and disturbance excite it. All controllers receive the identical u_init, which is part of the hashed `EpisodeInputs`. The PID's bumpless start (I[0] = u_init) avoids a start-up kick. A fixed u_init with sampled K would add an arbitrary, episode-dependent transient.
  - **Already implemented and tested (M2-FIX):** the equilibrium default, clipping, and the fixed override.
  - **Required in M3 (TRD §3.4):**
    - (a) `u_init_rule` declared per family in the suite file and recorded in the manifest;
    - (b) `u_init_clipped` recorded per episode; primary step families with clipping refused;
    - (c) `r_initial == x0` required under `equilibrium`.
  - **Known limitation:** `legacy_ffp` ignores u_init and starts with a transient when K ≠ 1. It is a sanity reference only.
- **Status:** ADR-007 Part A, ADR-008 and U-17 are **Proposed**. Each needs approval from both teammates under IMPLEMENTATION_PLAN §1.2 before M3.

## 2026-11-24 (Asia/Almaty) — Sanzhar’s written pre-M3 approval

- **Sanzhar — direct written approval.** In his own message in the WISPO FusionMind ChatGPT conversation, dated 2026-11-24 (Asia/Almaty), Sanzhar wrote:

  > Я утверждаю ADR-007 Part A, ADR-008 со всеми пятью решениями §6 и U-17 для FusionMind.

- **ADR-007 Part A** is approved by Sanzhar in full, including item 9 (failure policy) and item 10 (dev-split rule).
- **ADR-008** is approved by Sanzhar in its consolidated revision, including all five choices in §6:
  1. The `step`/`disturbance` family split and the step measurement window rule.
  2. Step-relative settling time with right-censoring at the window duration.
  3. Inclusion of the initial jump |u[0] − u_init| in control total variation.
  4. Paired failure encoding of +∞ when only C fails, −∞ when only B2 fails, and 0 when both fail.
  5. Lower medians, a paired bootstrap stratified by primary family, and non-interpolating quantiles.
- **U-17** is approved by Sanzhar as proposed. Tier 1 defaults to `u_init_rule = "equilibrium"`, with `u_init = clip(x0 / K, u_min, u_max)` after sampling K for each episode. The `fixed` override remains available for an explicit command within actuator limits. Approval includes all three M3 requirements in TRD §3.4:
  1. Declare `u_init_rule` per scenario family in the suite file and record it in the manifest.
  2. Record `u_init_clipped` for every episode. Refuse a primary step family at suite load if any episode is clipped.
  3. Require `r_initial == x0` under `equilibrium`.
- **Team status.** Yelzhan’s approval for these pre-M3 decisions is pending. ADR-007 Part A, ADR-008 and U-17 remain **Proposed**. Team approval before M3 remains pending under IMPLEMENTATION_PLAN §1.1–§1.2.

## 2026-11-24 — Pre-M3 team approval complete

- **Sanzhar — written approval.** See the direct written approval in the preceding entry.
- **Yelzhan — verbal approval, as reported by Sanzhar.**
  - **Channel:** in person, face-to-face.
  - **Meeting date:** not specified.
  - **Reporter and reporting date:** Sanzhar reported the approval in writing on 2026-11-24 (Asia/Almaty).
  - **Approved items:**
    - **ADR-007 Part A** in full, including item 9 (failure policy) and item 10 (dev-split rule).
    - **ADR-008** in its consolidated revision, including all five §6 choices:
      1. The `step`/`disturbance` family split and the step measurement window rule.
      2. Step-relative settling time with right-censoring at the window duration.
      3. The initial command jump in control total variation.
      4. Paired failure encoding of +∞ when only C fails, −∞ when only B2 fails, and 0 when both fail.
      5. Lower medians, a paired bootstrap stratified by primary family, and non-interpolating quantiles.
    - **U-17** as proposed, including the equilibrium default, the fixed override, and all three M3 requirements in TRD §3.4.
- **Decision:** ADR-007 Part A, ADR-008 and U-17 are **Accepted**. The M3 approval prerequisite is **complete** under IMPLEMENTATION_PLAN §1.1–§1.2.
- **Pending gates:** G2 (including ADR-007 Part B, U-07 and the numeric pre-registration choices) and G2b.

## 2026-11-24 — FM-M3-FIX independent audit corrections

- Disturbance-family failures retain `N/A` for overshoot and settling time. These metrics exclude inapplicable episodes and pairs from medians, sample counts and bootstrap strata. Full failure accounting remains available through IAE. The synthetic audit case now gives a median overshoot difference of +1.0 over three applicable step pairs.
- Test split reuse checks include matching committed locks at sibling preregistration tags. Tune evaluations close when the relevant gains tag exists. Run payloads are staged before atomic publication, so failed dev publication leaves no empty results tree. The required held-out attempt record still precedes sampling.
- TRD documents `code_dirty` and the shared bootstrap seed. TEST_PLAN lists the M3 pytest mappings. IMPLEMENTATION_PLAN records the clean-commit procedure for the official M3-T7 wall-clock measurement. No official runtime, real tune run or held-out result was produced during these corrections.

## 2026-11-24 (Asia/Almaty) — M3-T7 official dev validation

- **Status: PASS.** Ran the draft Tier 1 dev schedule from a clean checkout of commit `216a84c87660bd00c3a8eb432e34bef290e86d23` on `feature/m3-evaluation-harness`. The manifest records that commit and `code_dirty: false`.
- **Environment.** macOS 26.6.2 (arm64), Python 3.11.18. All 38 active dependency versions matched `requirements-lock.txt`, and `pip check` passed.
- **Timing.** `/usr/bin/time -p .venv/bin/python -m fusionmind.cli evaluate --suite tier1-v1 --split dev` reported `real 0.18` seconds for the entire CLI invocation, including loading and publication.
- **Episodes.** 16 controller episodes on 8 paired inputs from the step and disturbance families. Both `legacy_ffp` and `pid_fixed` ran each input. There were zero failed episodes.
- **Artifacts.** `results/tier1-v1/dev/tier1-v1__dev__6ca812ce9ddd8d47/`. Payload size was 9,362 bytes (5,177 for `episodes.csv` and 4,185 for `summary.json`). With the 1,506-byte manifest, the total was 10,868 bytes.
- **Verification.** `verify --summary` recomputed the summary and checked both payload hashes. The manifest identifies split `dev`, split ID `0`, and has null lock and attempt fields. The run is **dev split · illustrative · not evidence**.

## 2026-11-24 — FM-M4-PREP: source checks and M4 decision package (all still Proposed; earlier entries unchanged)

- **Type:** decision preparation / correction. No code, tests or dependencies changed. No tune or held-out run was made.
- **C-05 (Rivera, Morari & Skogestad, 1986), DOI 10.1021/i200032a041.**
  - The bibliographic record was retrieved from Crossref on 2026-11-24: *Ind. Eng. Chem. Process Des. Dev.* 25(1), 252–265, January 1986. Crossref gives the title as "Internal model control: PID controller design", without the series number recorded earlier.
  - The full text was **not accessible** to the reviewer (the publisher returned HTTP 403).
  - **Pending:** the FOPDT IMC-PID expressions, the λ guidance, the zero-dead-time form and the assumed controller form (claims C-05.1–C-05.4). **Status: Unverified.**
- **C-06 is redefined** as Rubinstein (1999), "The Cross-Entropy Method for Combinatorial and Continuous Optimization", DOI 10.1023/A:1010091220143.
  - Crossref, 2026-11-24: *Methodology and Computing in Applied Probability* 1(2), 127–190, September 1999.
  - The full text was **not accessible** (the publisher redirected to a login).
  - **Pending:** the algorithm sections or equations, and the convergence limitations (claims C-06.1, C-06.2). **Status: Unverified.**
  - The earlier C-06 candidate (Rubinstein & Kroese, 2004 book) is kept as **C-17**, Unverified.
- **A checked bibliographic record is not a verification.** "Verified" still requires a teammate to open the source and record locators (register rules below).
- **Prepared for approval (Proposed):**
  - ADR-006 Amendment 2 (A1–A12);
  - U-05: B1 is the IMC-PID FOPDT rule from the nominal values shared with C_nom, with zero budget and no episode data;
  - U-06: CEM in NumPy with no new dependency;
  - U-09: `docs/citations.toml` with the T-PRV-04/T-PRV-05 rules.
- **Documents updated.** TRD §3.3 (proposed tuner interface), TRD §7.3, TEST_PLAN (T-TUN-07..10, T-PRV-05) and IMPLEMENTATION_PLAN M4 tasks.
- **No numeric G2 value was chosen.**
- **Still not done:**
  - approvals by Sanzhar and Yelzhan (IMPLEMENTATION_PLAN §1.2);
  - verification of C-05 and C-06 by a teammate;
  - G2 and G2b remain Pending.

## 2026-11-24 — FM-M4 scientific source verification (reviewer source check; all entries still Unverified; earlier entries unchanged)

- **Type:** source check / correction. No code, tests or dependencies changed. No tune or held-out run was made. Nothing is Accepted.
- **C-05, source-checked.**
  - **Copy read:** the author-hosted scan at https://skoge.folk.ntnu.no/publications/1986/Rivera86/Rivera86.pdf. The text layer is OCR, so equations were read from page images.
  - **Title:** the printed title is "Internal Model Control. 4. PID Controller Design", so the series number in our original register text is correct.
  - **FOPDT PID rule** (eq 74, p. 257; Table II, p. 259): k·kc = (2τ + θ)/(2ε + θ); τI = τ + θ/2; τD = τθ/(2τ + θ).
  - **PI rule** (eq 75, p. 257; Table I entry A, p. 258): kc·k = τ/ε; τI = τ.
  - **Controller form:** ideal PID, kc(1 + 1/(τI·s) + τD·s), with an optional lag (Table I footnote a, p. 259).
  - **ε guidance:**
    - ε/θ > 0.8 and ε > 0.1·τ always (Table II, p. 259);
    - ε/θ = 0.8 is a better compromise than the ISE minimum at 0.68 (p. 260);
    - ε > τ/10 (p. 260);
    - ε > θ/3 with the first-order Padé approximation (p. 257);
    - "set ε equal to the dominant time constant" as a conservative initial guess (p. 263, §VI).
  - **Zero delay:** the rule reduces to the PI rule of Table I entry A.
- **Mapping to the TRD §3.6 PID:** exact in the gains: Kp = kc, Ki = kc/τI, Kd = kc·τD. Deviations [S]: discrete time, derivative on the measurement, the Tf = Td/10 filter, saturation with anti-windup, and the Padé approximation. They are listed in ADR-006 Amendment 2, U-05.
- **C-06 (Rubinstein, 1999): not accessible.**
  - The publisher page and its PDF link serve a login or paywall stub.
  - No copy in a legitimate open repository was found by web search on 2026-11-24.
  - Claims C-06.1 and C-06.2 stay **pending**.
- **New register entries:**
  - **C-18:** de Boer, Kroese, Mannor & Rubinstein (2005), *Annals of Operations Research* 134(1), 19–67, DOI 10.1007/s10479-005-5724-z (Crossref-checked).
    - Read in the author-hosted copy at https://people.smp.uq.edu.au/DirkKroese/ps/aortut.pdf. The user approved this download on 2026-11-24.
    - **Source-checked:** the generic CE optimization algorithm (Algorithm 2.3, p. 34), the ML update (Remark 2.5, p. 36), the fixed elite count (p. 53), smoothing with α = 1 as the original rule (Remark 2.3, p. 34), and continuous applicability (p. 35).
    - **Limitations:** convergence to a single-point (Dirac) measure (p. 34); possible trapping in a local minimum; only asymptotic convergence results (p. 64).
    - C-18 is a **distinct source**. It cites Rubinstein (1999), but nothing in it is attributed to C-06.
  - **C-19:** Kroese, Porotsky & Rubinstein (2006), *Methodology and Computing in Applied Probability* 8(3), 383–407, DOI 10.1007/s11009-006-9753-0 (Crossref-checked).
    - The user-supplied mirror (optimata.com, `contopt_fin.pdf`) refused connections, and the CORE copy returned HTTP 403. It is not confirmed that `contopt_fin.pdf` is this paper.
    - Claim C-19.1 (the Gaussian continuous variant) stays **pending**.
- **CEM design provenance** (ADR-006 Amendment 2, A1):
  - **From C-18:** the sample → elite → refit loop, the fixed elite count, the ML refit, and the absence of smoothing.
  - **Derivation:** elite mean and elite standard deviation as the Gaussian ML estimates.
  - **FusionMind choices [S]:** the independent Gaussian family (pending C-06.1 or C-19.1), unit-cube scaling, clipping, σ₀, σ_min, the fixed iteration count instead of a stopping rule, the best-evaluated return, and tie ordering.
- **Proposed change (needs team approval):** C's `source_id` becomes C-18. C-06 remains the original reference if it becomes accessible and verified.
- **Register rules:** claim status `source-checked` was added in `docs/citations.toml`. Source-level statuses are unchanged: **all remain Unverified** until a teammate confirms them.

## 2026-11-24 — Preliminary M4 implementation and audit

- Preliminary development of M4-T2 (B2 grid search) and M4-T4 (shared objective and budget accounting) began before formal approval of ADR-006 Amendment 2. Development used only synthetic inputs and the dev split. No tune or held-out test data was accessed.
- The audit aligned grid arithmetic with the proposed expression, tied objective windows to the suite family, and added checks for actual episode calls and non-finite selections.
- Recheck the implementation against the final approved ADR-006 wording before enabling protected tuning or using selected gains. ADR-006 Amendment 2 and U-05, U-06, and U-09 remain Proposed. G2 and G2b remain pending.

## 2026-11-24 — M4 decision approval record (formal team acceptance PENDING; earlier entries unchanged)

- **Items:**
  1. **ADR-006 Amendment 2, A1–A12.**
  2. **U-05:** B1 uses the IMC-PID analytical rule (C-05) as a supporting baseline.
  3. **U-06:** CEM is optimizer C. **C-18 is its primary methodology reference instead of the unverified C-06.** Project-specific algorithm choices remain tagged [S].
  4. **U-09:** `docs/citations.toml` is the scientific citation register.
- **Sanzhar — direct written approval.**
  - **Channel:** his own written message to the documentation assistant in the FusionMind repository session (Claude Code), dated 2026-11-24.
  - **Wording:** the message lists the four items above and says Sanzhar "has directly confirmed on 2026-11-24 that both teammates agree with the proposed M4 decisions".
  - **Label:** written approval.
- **Yelzhan — approval as reported by Sanzhar.**
  - **Reporter and reporting date:** Sanzhar, in writing, on 2026-11-24.
  - **Approved items:** the four items above.
  - **Date of Yelzhan's agreement:** not specified.
  - **Channel: not specified.** The report does not say whether Yelzhan approved in person, by call, or in a written message of their own. IMPLEMENTATION_PLAN §1.2 requires the channel for a documented verbal approval. A written approval would instead need Yelzhan's own message quoted with its date and channel.
- **Decision:** ADR-006 Amendment 2, U-05, U-06 and U-09 remain **Proposed**. The "Before M4" approval prerequisite (IMPLEMENTATION_PLAN §1.1) is **not yet complete**.
- **Single missing detail:** the channel of Yelzhan's approval. Once Sanzhar reports it, a new entry can record the approval and mark the four items Accepted, with no other change.
- **Methodology approval is not source verification.**
  - C-05, C-06, C-18 and C-19 keep their register status: **Unverified**.
  - The claims C-05.1–C-05.4 and C-18.1–C-18.6 are *source-checked by the reviewer* only.
  - A teammate still has to open the cited pages and record the confirmation (`verified_by`, `verified_on`) before T-PRV-04 lets B1 or C cite them.
- **Not done:** no optimizer was implemented, no tune or test split was evaluated, and G2 and G2b remain Pending.

## 2026-11-25 — M4 team approval finalized (earlier entries unchanged)

- **Decisions:**
  1. ADR-006 Amendment 2 (A1–A12).
  2. **U-05:** IMC-PID as supporting baseline B1.
  3. **U-06:** CEM as optimizer C, with C-18 replacing C-06 as its primary methodology reference. Project-specific algorithm choices remain tagged [S].
  4. **U-09:** `docs/citations.toml` as the citation register.
- **Sanzhar — written approval.** Directly written; recorded in the entry "M4 decision approval record" (2026-11-24).
- **Yelzhan — verbal approval, as reported by Sanzhar.**
  - **Channel:** in person, during a face-to-face meeting.
  - **Meeting date:** not specified.
  - **Reporter and reporting date:** Sanzhar, in writing, on 2026-11-25.
  - **Approved items:** the four decisions above.
  - No written signature is claimed.
- **Approval policy:** both approvals satisfy IMPLEMENTATION_PLAN §1.2. This supplies the channel missing from the 2026-11-24 entry.
- **Decision status:** ADR-006 Amendment 2, U-05, U-06 and U-09 are **Accepted**.
  - ADR-006 is Accepted for its before-M4 scope: the tuners, the budget and the comparator design, as stated in its G1 amendment and specified by Amendment 2.
  - The "Before M4" approval prerequisite of IMPLEMENTATION_PLAN §1.1 is **complete**.
  - `docs/citations.toml` is now the authoritative register, and the table below mirrors it.
- **Scientific verification:** approving the methodology does not verify the sources.
  - C-05 and C-18 remain **Unverified** until a teammate documents a review of the cited pages and equations (`verified_by`, `verified_on`).
  - C-06 and C-19 also remain Unverified. C-06 is no longer required for M4.
- **G2 / G2b:** Pending. No protocol, numeric tuning setting or controller gain is frozen. The primary metric and the confirmation of the primary comparator (U-07) remain G2 decisions.
- **Next action:** complete source verification of C-05 and C-18 before implementing B1 (M4-T1) and CEM (M4-T3).

## Held-out evaluation log
*Every held-out attempt recorded in `results/<suite>/test/ATTEMPTS.jsonl` is mirrored here: attempt ID, date, protocol version, outcome, deviation ID if any. **No attempts yet.***

## Unresolved decisions (open as of 2026-11-23)
| ID | Decision | Blocks | Owner |
|---|---|---|---|
| U-01 | Finals timing. **Readiness deadline: 2026-12-10, team-confirmed** (Sanzhar, 2026-11-24): all deliverables complete before it. **Official presentation date: unverified**; record it with its source when known | Gate calendar (set); re-plan if the official date is earlier | Team (R-1) |
| U-02 | Judging criteria, presentation format, whether subtitle and "AI" interpretation are acceptable | ADR-003, ADR-004 | Team (R-1) |
| U-03 | Staged ADR approvals — single source: IMPLEMENTATION_PLAN §1.1 (G0: ADR-002 Amendment 1, ADR-009/010/012/013; G1: ADR-005/011; before M3: ADR-007 Part A, ADR-008; before M4: ADR-006; G2: ADR-003 claims part, ADR-004, ADR-007 Part B) | G0 … G2 | Both teammates |
| U-04 | Who verifies citations, and by when | G2, G3 | Team |
| U-05 | Nominal PID tuning method for B1 and its verified source. **2026-11-24: proposed** — IMC-PID FOPDT rule (C-05) from shared nominal values, zero budget, no episode data (ADR-006 Amendment 2); formulas pending C-05 verification **2026-11-24: written approval by Sanzhar recorded; Yelzhan's reported approval lacks its channel — still Proposed (see "M4 decision approval record").** **2026-11-25: Accepted** (Sanzhar written; Yelzhan verbal, in person, as reported by Sanzhar; see "M4 team approval finalized"). Source verification is separate. | M4-T1 | Developer + R-2 |
| U-06 | Candidate optimizer: cross-entropy method (proposed) vs. CMA-ES. **2026-11-24: proposed** — CEM per ADR-006 A1 (NumPy, no new dependency); CMA-ES, DE and PSO not used; C-06 verification pending **2026-11-24: written approval by Sanzhar recorded; Yelzhan's reported approval lacks its channel — still Proposed (see "M4 decision approval record").** **2026-11-25: Accepted** (Sanzhar written; Yelzhan verbal, in person, as reported by Sanzhar; see "M4 team approval finalized"). Source verification is separate. | M4-T3 | Developer |
| U-07 | Primary metric (IAE proposed). Primary comparator **proposed as B2** (equal-budget grid search), with B1 as reference (ADR-006, revised 2026-11-23) — awaiting approval *2026-12-08: The [December 8 in-person reaffirmation](#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection) records both teammates’ agreement under §1.2. Proposed until formal G2 sign-off and effective at G2.* | G2 | Both |
| U-08 | Sample size per family, `budget_episodes`, bootstrap resamples, decision thresholds *2026-12-08: The [December 8 in-person reaffirmation](#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection) records both teammates’ agreement under §1.2. Proposed until formal G2 sign-off and effective at G2.* | G2 | Both |
| U-09 | Machine-readable mirror of the citation register (location and format) for test T-PRV-04. **2026-11-24: proposed** — `docs/citations.toml` (schema in its header; T-PRV-04, T-PRV-05) **2026-11-24: written approval by Sanzhar recorded; Yelzhan's reported approval lacks its channel — still Proposed (see "M4 decision approval record").** **2026-11-25: Accepted** (Sanzhar written; Yelzhan verbal, in person, as reported by Sanzhar; see "M4 team approval finalized"). Source verification is separate. | M4 | Developer |
| U-10 | Tier 2 parameter ranges and whether any can be sourced from verified concept literature (only relevant if G3 is considered) | G3, M7 (optional) | R-3 |
| U-11 | Whether demo script / Q&A live in the repository | M6 | Team |
| U-12 | Licence, and judge access to the code (private repository proposed in ADR-012) | Before any external sharing; not a G0 item | Team |
| U-13 | **Decided — G0 PASS (2026-11-24):** Python 3.11; pip with a fully pinned `requirements-lock.txt` (ADR-010) | G0 (closed) | Both teammates |
| U-14 | Whether ADR-001 should be marked "superseded in part by ADR-002" | Docs hygiene | Team |
| U-15 | Protected period **2026-12-07 to 2026-12-09** — **Accepted (G1)** on 2026-11-24 | G1 (closed) | Team |
| U-16 | Back-calculation PID anti-windup convention of TRD §3.6 — **Accepted (G1)** on 2026-11-24 | G1 (closed; needed by M2-T5) | Developer |
| U-18 | ~~Authoritative remote ledger~~ — **withdrawn 2026-11-23**: replaced by the Git workflow of TRD §7.6 (no decision needed) | — | — |
| U-19 | Which scenario families are `primary` vs. `supplementary` *2026-12-08: The [December 8 in-person reaffirmation](#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection) records both teammates’ agreement under §1.2. Proposed until formal G2 sign-off and effective at G2.* | G2 | Both |
| U-17 | **Accepted (pre-M3).** Tier 1 default `u_init_rule = "equilibrium"` (u_init = clip(x0/K, u_min, u_max) after sampling K); `fixed` remains available. M3 requirements in TRD §3.4 (a)–(c). See "Pre-M3 team approval complete" above. | Before M3 (approval complete; needed by M3-T3) | Both teammates |

## Citation register
**Status values:**
- *Unverified* — candidate only; must not be cited publicly.
- *Verified* — a teammate opened the source and confirmed the exact claim; page or section recorded.
- *Rejected* — not to be used.

**Current verification status (2026-11-25): C-05 and C-18 are verified.** See the M4 source verification attestation below. *(2026-11-25: U-09 Accepted — `docs/citations.toml` is now the authoritative register and this table mirrors it.)* *(2026-11-24: C-05 and C-06 records were checked via Crossref; their claims are still unverified. A machine-readable mirror is proposed in `docs/citations.toml` (U-09); until U-09 is approved, this table is authoritative and the mirror must agree with it.)* *(2026-12-08 update: C-20 joins C-05 and C-18 as verified based on the December 7 personal attestation. C-09 remains unverified.)*

| ID | Candidate source | Intended use | Tag | Status |
|---|---|---|---|---|
| C-01 | Degrave et al., *Nature* (2022) — deep reinforcement learning for magnetic control of tokamak plasmas (TCV) | Context: AI for fusion control is active research | Context | Unverified |
| C-02 | Kates-Harbeck, Svyatkovskiy & Tang, *Nature* (2019) — deep learning for disruption prediction | Context | Context | Unverified |
| C-03 | Goebel & Katz, *Fundamentals of Electric Propulsion* (2008) | [E] thrust, jet power, Isp relations | E | Unverified |
| C-04 | Åström & Murray, *Feedback Systems* | [E] PID, performance metrics | E | Unverified |
| C-05 | Rivera, Morari & Skogestad (1986), "Internal model control. 4. PID controller design", *Ind. Eng. Chem. Process Des. Dev.* — **record checked via Crossref 2026-11-24:** title "Internal model control: PID controller design", 25(1), 252–265, DOI 10.1021/i200032a041; **claims C-05.1–C-05.4 source-checked by the reviewer 2026-11-24 in the author-hosted scan (eq 74–75 p. 257; Table I p. 258–259; Table II p. 259; p. 260; p. 263)**. Independent ChatGPT Work visual recheck on 2026-11-25 (pp. 256–260, 263). | B1 tuning rules | E | Verified (Sanzhar Kuralbay, 2026-11-25, direct attestation) |
| C-06 | ~~Rubinstein & Kroese, *The Cross-Entropy Method* (2004)~~ (moved to C-17 on 2026-11-24) → Rubinstein (1999), "The Cross-Entropy Method for Combinatorial and Continuous Optimization", *Methodology and Computing in Applied Probability* 1(2), 127–190, DOI 10.1023/A:1010091220143 — **record checked via Crossref 2026-11-24**; full text not accessible (paywall; no legitimate open copy found 2026-11-24) | Candidate optimizer (original reference) | E | Unverified |
| C-07 | Hansen, "The CMA Evolution Strategy: A Tutorial" (arXiv) | Alternative optimizer | E | Unverified |
| C-08 | Mania, Guy & Recht (2018), "Simple random search provides a competitive approach to reinforcement learning" | Stretch FR-S-03; naming rule (ADR-004) | E | Unverified |
| C-09 | Efron & Tibshirani, *An Introduction to the Bootstrap* (1993) | Bootstrap CI method. 2026-12-08: optional background upon adoption of the proposed C-20 substitution. | E | Unverified |
| C-10 | Jahn, *Physics of Electric Propulsion* (1968) | Alternative source for [E] relations | E | Unverified |
| C-11 | Project Daedalus final report, *JBIS* supplement (1978) | Context: fusion-propulsion concept studies | Context | Unverified |
| C-12 | Direct Fusion Drive / PFRC concept papers (Princeton Satellite Systems / PPPL authors) — **primary paper not yet identified** | Context; possible Tier 2 range motivation | Context / S | Not located |
| C-13 | Standard defining standard gravity g₀ — **source not yet identified** | T-PHY-04 | E | Not located |
| C-14 | Freidberg, *Plasma Physics and Fusion Energy* (2007) | Scope C (future) only | F | Unverified |
| C-15 | Bosch & Hale (1992), fusion cross-section / reactivity fits, *Nuclear Fusion* | Scope C (future) only | F | Unverified |
| C-16 | Lawson (1957), *Proc. Phys. Soc. B* | Scope C (future) only | F | Unverified |
| C-17 | Rubinstein & Kroese, *The Cross-Entropy Method* (2004) (formerly C-06) | Optional secondary reference for C | E | Unverified |
| C-18 | de Boer, Kroese, Mannor & Rubinstein (2005), "A Tutorial on the Cross-Entropy Method", *Annals of Operations Research* 134(1), 19–67, DOI 10.1007/s10479-005-5724-z — record checked via Crossref; claims C-18.1–C-18.6 source-checked by the reviewer 2026-11-24 (author-hosted copy). Independent ChatGPT Work visual recheck on 2026-11-25 (pp. 30, 33–36, 53, 64). | Generic CE optimization algorithm and its limitations; proposed `source_id` for C | E | Verified (Sanzhar Kuralbay, 2026-11-25, direct attestation) |
| C-19 | Kroese, Porotsky & Rubinstein (2006), "The Cross-Entropy Method for Continuous Multi-Extremal Optimization", *Methodology and Computing in Applied Probability* 8(3), 383–407, DOI 10.1007/s11009-006-9753-0 — record checked via Crossref; full text not accessed | Gaussian continuous CE variant (if accessible) | E | Unverified |
| C-20 | Efron & Tibshirani (1985), "The Bootstrap Method for Assessing Statistical Accuracy", *Behaviormetrika* 12(17), 1–35, DOI 10.2333/bhmk.12.17_1 — record checked via Crossref 2026-12-02; as of 2026-12-02, full text not opened for the register and locators reported by ChatGPT Work were unchecked | **Proposed** alternative to C-09 for the paired, group-wise percentile bootstrap as of 2026-12-02. December 8 update: C-20.1–C-20.3 cover paired units, independent group-wise resampling and general percentile endpoints. The [December 8 in-person confirmation](#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection) records the team’s agreement. The substitution is prospective until repository adoption. | E | Verified (Sanzhar Kuralbay, 2026-12-07, direct written attestation) |

### Verification schedule aligned with Tier 1 (FM-003)
| Required by | Entries | Condition |
|---|---|---|
| Before M4 | C-05 (B1 rule); C-06 **or** C-07 (whichever optimizer U-06 selects) — *2026-11-24: C-06 under proposed U-06 (CEM); C-07 then only if CMA-ES is discussed. Later 2026-11-24: C-06 not accessible; proposed to verify C-18 instead (C-06 optional). 2026-11-25: U-06 Accepted — required before M4-T1/M4-T3: C-05 and C-18 (C-06 optional)* | Always (Tier 1 uses them in configs or methods) |
| Before G2 | C-09 (bootstrap until substitution is adopted) — *2026-12-02: C-20 proposed as the alternative bootstrap source, pending team approval. 2026-12-08: C-20.1–C-20.3 verified on December 7 and the team’s in-person reaffirmation recorded. Upon adoption of the proposed substitution, use C-20 for the scoped bootstrap method and retain C-09 as optional unverified background.*; C-04 (only if metric definitions are cited) | Always / if cited |
| Before G4 | C-01, C-02, C-11 | Only if used in presentation materials |
| G3 only | C-03 or C-10, C-12, C-13 | Only if Tier 2 is considered |
| Only if FR-S-03 | C-08 | Stretch goal only |
| Not required | C-14, C-15, C-16 | Scope C future work; cite only after verification, if mentioned at all |

## 2026-11-25 (Asia/Almaty) — M4 independent source review (ChatGPT Work)

- **Reviewer:** ChatGPT Work (AI), 2026-11-25. Opened the two author-hosted PDFs and visually inspected rendered pages. Locators use printed journal pagination. This is a second source check, following the 2026-11-24 entry. Team confirmation is pending for both sources.
- **C-05.1 — IMC-PID.** Journal pp. 256–259. Equation (71) defines the FOPDT model, (73) uses the first-order Padé approximation and (74) gives `c(s) = (1 + τs)(1 + θs/2) / [k(θ/2 + ε)s]`. Table I case F uses option 2 (eq. 66), with `β = θ/2` and the denominator time constants `τ, θ/2`. Table II's PID row confirms `k·kc = (2τ + θ)/(2ε + θ)`, `τI = τ + θ/2` and `τD = τθ/(2τ + θ)`.
- **C-05.2 — ε.** Section IV.2, p. 257, gives `ε > θ/3` as sufficient for the first-order Padé setting. Option 2's separate high-frequency guidance is `ε > β = θ/2` (p. 257, eq. 68 and p. 259, Table I note a, comment 5). Table II, p. 259, recommends `ε/θ > 0.8` for PID and `ε > τ/10`. Figure 4 and §V.1, p. 260, give the ISE minimum at 0.68, a practical compromise at 0.8 and a larger ε when plant uncertainty is significant. Section VI, p. 263, supports using the dominant open-loop time constant as a conservative initial guess. Fixing `ε = τ_nom` for B1 is a project choice. It gives `kc = 1/K_nom` and, for the published draft ranges in U-05 with positive d, `ε/θ ≥ 1/[-3 ln(0.75)] ≈ 1.159`. Recheck after G2 fixes the nominal inputs.
- **C-05.3 — zero delay.** Eq. (75), p. 257, and Table I case A, p. 258, give the PI rule `kc·k = τ/ε`, `τI = τ`, with no derivative term. It is also the algebraic `θ = 0` limit of the Table II PID row. The exact continuous model has closed-loop time constant ε and is stable for `ε > 0` (p. 256, Remark 1, and p. 263, §VI). Use the practical `ε > τ/10` guidance with no delay ratio.
- **C-05.4 — controller form and FusionMind mapping.** Table I note a, p. 259, gives `c = kc(1 + 1/(τI s) + τD s)/(1 + τF s)`. The Table II ideal PID has no additional lag. The continuous gain conversion is `Kp = kc, Ki = kc/τI, Kd = kc·τD`. By exact zero-order-hold integration with matching input history, the unclipped, disturbance-free nominal plant in TRD §§3.4–3.7 has `α_nom = 1 − exp(−dt/τ)`, `k = K_nom`, `θ = d_nom·dt`, for `0 < α_nom < 1` and integer delay. A new input first changes the sampled output at `k₀ + d + 1` under the pre-update sampling convention. No additional sample of transport delay is required. This is a project derivation. The implemented PID is discrete, differentiates the measurement, uses a derivative-only filter `Tf = Td/10` and feeds back saturation via back-calculation. The article discusses practical roll-off (p. 257) and anti-reset windup (p. 263, §VII). Gain conversion does not transfer the article's closed-loop results to the implemented PID. The derivative input alone is equivalent at constant setpoint when compared with the same discrete filter and compatible initialization.
- **C-18.1 — CE loop.** Algorithm 2.3, p. 34, starts with `v_0 = u`, samples from the previous density and uses the same sample for the empirical quantile and the refit with `W = 1` (p. 30, eqs. 20, 22). It maximizes score, with inclusive threshold `S(X_i) ≥ γ_t`.
- **C-18.2 — likelihood update.** Eq. (33), p. 33, and Remark 2.5, p. 36, give the elite-only log-likelihood argmax. The coordinate mean and standard deviation with `ddof = 0` are the unconstrained Gaussian fit to the retained values when variance is positive. After clipping, the actual sampling law has boundary mass. The FusionMind update fits a Gaussian to the clipped elite coordinates and applies a floor. Its objective is the ordinary Gaussian likelihood of those retained values.
- **C-18.3 — exact elite count.** FACE, §4.2, p. 53, uses the best fixed `N_elite` from an adaptive `N_t`, threshold `S_(N_t−N_elite+1)` and fraction `ρ_t = N_elite/N_t`. Literal substitution of that fraction into (20) gives index `N_t−N_elite`, one lower, with inclusive thresholding in (22). Ties can also enlarge the threshold set. FusionMind uses its own exact top-E selection and tie order.
- **C-18.4 — smoothing and stopping.** Remark 2.3, eq. (35), p. 34, gives optional smoothing, with `α = 1` recovering the original update. The empirical 0.4–0.9 range is discussed especially for discrete variables. Eq. (34) checks equality of `d + 1` successive quantiles, meaning `d` unchanged transitions. The project uses a fixed iteration budget.
- **C-18.5 — limitations.** The p. 34 Dirac collapse is a numerical observation. Page 64 warns of local minima and discusses typically asymptotic results, with no rate guidance from the cited result for two Algorithm 2.3 modifications. The project spread floor supplies no global-optimum guarantee.
- **C-18.6 — continuous applicability and design choices.** Page 35 following Remark 2.4 permits continuous use in principle and calls for a problem-specific sampling family and update. Independent coordinate Gaussians, cube scaling and bounds, clipping, initial mean and spread, spread floor, the particular population size and fixed iteration budget, seed and draw order, minimization ranking, failure and tie handling, and the best-evaluated return are FusionMind A1/A6/A7 choices. The source basis here is the generic CE loop, likelihood refit and the FACE example of exact elite selection.
- **Register outcome:** C-05 and C-18 remain `unverified` at source level. C-05.1–C-05.4 and C-18.1–C-18.6 retain `source-checked` with clarified claims and locators. Under the register rules and T-PRV-04, a teammate must personally confirm every claim and record `verified_by` and `verified_on` before the M4 citation gate can pass.

## 2026-11-25 (Asia/Almaty) — M4 source verification attestation (Sanzhar Kuralbay)

- **Direct written attestation:** Sanzhar Kuralbay reports that on 2026-11-25 (Asia/Almaty) he personally opened the original papers and checked the listed claims against the existing ChatGPT Work review. This entry records his own account of his check.
- **C-05 (Rivera et al., 1986):** Sanzhar confirmed journal pp. 257–260 and 263 and explicitly confirmed p. 256 (§IV.1, eqs. 62 and 66 and Remark 1). This covers the registered locations for C-05.1–C-05.4.
- **C-18 (de Boer et al., 2005):** Sanzhar confirmed journal pp. 34–36, 53 and 64 and explicitly confirmed p. 30 (eqs. 20 and 22) and p. 33 (eqs. 30 and 33). This covers the registered locations for C-18.1–C-18.6.
- **Register outcome:** Both sources and all ten claims are `verified`, with `verified_by = "Sanzhar Kuralbay"` and `verified_on = "2026-11-25"` at source level. This satisfies the C-05 and C-18 citation prerequisites for M4-T1 and M4-T3, respectively.
- **Scope:** C-06 and C-19 retain `unverified` status. FusionMind-specific CEM choices retain the [S] tag. G2 and G2b remain Pending.

## 2026-11-25 (Asia/Almaty) — M4 tuning replay and evidence integrity

- The audit found that coordinated changes to candidate scores, summary, manifest and gains lock could retain valid hashes. The old CEM draw check used the logged scores to choose elites, so it could miss changes that left later draws unchanged.
- The verifier now reconstructs the ordered tune batch from the tagged configuration and independently computes the objective and failure records for the frozen grid and both CEM trajectories. It compares the committed CSV and summary byte for byte, verifies the original publication, and requires a successful replay before gains verification or held-out authorization. Replay reads only the registered tune batch and leaves the evidence, attempt journal and optimization budgets unchanged.
- Temporary Git fixtures confirmed that independent replay rejects four coordinated B2/C/C_nom score changes and a fabricated failure flag that passed the old internal checks. A self-consistent altered elite trajectory also fails. Fresh processes reproduced identical candidate and summary bytes on macOS arm64 with Python 3.11.18, NumPy 2.4.6 and pandas 3.1.1. This checks that environment and synthetic input set. Authorship still depends on trusted operators and Git references.
- **Validation:** 279 pytest tests passed, including 18 new replay cases. Ruff lint, formatting and Git whitespace checks passed. All 42 legacy golden cases matched exactly. The citation register checks and verification of the committed M3 dev summary and payload hashes passed.
- No real tune or held-out split was accessed. No protocol or gains tag was created in the project repository, and no final settings were selected. G2 and G2b remain Pending.

## 2026-11-26 (Asia/Almaty) — Final M4 hardening before G2

- Added a canonical environment pin for protected authorization and frozen-code numerical replay. The policy records OS and CPU identity, exact Python and numerical package versions, and fingerprints NumPy's native libraries and enabled SIMD features. A descriptive platform label may change. A changed reported OS or numerical build requires restoring the preregistered environment or following the protocol-version and deviation rules.
- Tune publication now rechecks the frozen configuration, ordered batch and capability immediately before rename. The private held-out sampler requires a scoped capability issued after the attempt's start record is flushed. Sampling access is revoked when evaluation leaves the sampling phase, including on interruption.
- A disposable Git fixture used the real profile sampler with a separate seed. Replay reproduced the ordered keys, plant parameters, arrays and input hashes exactly without accessing the real protected batches. The coordinated-fabrication regressions still passed with zero-tolerance replay.
- Validation on macOS arm64 with CPython 3.11.18, NumPy 2.4.6 and pandas 3.1.1 yielded 293 passing tests, including 14 new cases. Ruff lint and formatting, all 42 exact legacy baseline comparisons, citation-register checks and committed M3 dev evidence verification passed. No real tune or test run, protocol lock, gains lock, or final scientific setting was created. G2 and G2b remain pending.

## 2026-12-01 (Asia/Almaty) — Correction and runtime fingerprint v2 (pre-G2 preparation)

- **Type:** correction; engineering change before G2.
- **Correction to "2026-11-25 (Asia/Almaty) — M4 tuning replay and evidence integrity" (LOW-B).** That entry says the verifier "independently computes" the objective and refers to "independent replay". Independent replay means deterministic re-execution of the frozen code independently of logged objective values. It uses the same simulator, objective and optimizer implementations. No separate implementation exists. The earlier entry is left unchanged.
- **Runtime fingerprint policy v2 (LOW-A).** The canonical verification environment now also records `sys.version`, the Python build tag and compiler, the SHA-256 of the resolved base interpreter executable and of every shared libpython loaded by the process. Binaries are keyed by file name, so a byte-identical runtime restored in another directory keeps its pin. Unidentifiable runtimes fail closed. No protected manifest or preregistration lock existed under v1, so v1 is retired without migrating any recorded artifact (TRD §7.3).
- **Observation (this machine, not a pin decision):** the standalone CPython 3.11.18 build in `.venv/.python` links its interpreter statically. It ships `libpython3.11.dylib` but does not load it, so the shared-runtime entry is empty and the executable hash covers the interpreter.
- **Status:** MEDIUM-A (restoration not yet demonstrated) remains open. No restoration rehearsal, environment pin, protocol lock, tag, tune run or test run was created. G2 and G2b remain Pending.

## 2026-12-02 (Asia/Almaty) — macOS CI runner pin and proposed bootstrap source C-20 (pre-G2)

- **CI runner.** PR #6: Windows CI passed; on macOS, hosted runner acquisition failed three consecutive times, so no macOS tests ran in hosted CI (team-reported; no run URL recorded here). GitHub's `macos-latest` label now points to macOS 26 arm64. `.github/workflows/ci.yml` now requests `macos-15` (macOS 15, Apple silicon/arm64) and checks `uname -m` = `arm64` on macOS. All locked native wheels require at most macOS 14 on arm64 (NumPy `macosx_14_0_arm64`), so the lock is compatible. Every other step and check is unchanged; nothing is skipped and nothing uses `continue-on-error`.
  - **Availability is not guaranteed.** A pinned label does not guarantee that a hosted runner is acquired or starts promptly. GitHub supports only the two newest macOS versions, so `macos-15` will eventually be deprecated and need re-pinning.
  - **CI is not the canonical environment.** Hosted runners check portability. The canonical scientific environment is still the pinned local machine (TRD §7.3, policy v2); this change does not affect it.
- **Proposed source C-20.** C-09 (Efron & Tibshirani 1993, Chapter 13) could not be accessed. ChatGPT Work (AI) identified an openly accessible primary article: Efron & Tibshirani (1985), *Behaviormetrika* 12(17), 1–35, DOI 10.2333/bhmk.12.17_1 (record confirmed via Crossref 2026-12-02). It is registered as a separate source, C-20, status **unverified**. C-09 is unchanged and stays unverified.
  - Its proposed claims, all **pending**, carry ChatGPT Work's reported locators in `proposed_locator` (unchecked):
    - C-20.1: paired resampling, Section 2, pp. 3–4;
    - C-20.2: separate group-wise resampling, Section 5, pp. 14–15;
    - C-20.3: percentile intervals, Section 7, p. 23, equations 7.1–7.2.
  - **Published methodology** that C-20 is proposed to support: resampling whole paired units with replacement, resampling separate groups independently, and percentile confidence intervals from the bootstrap distribution.
  - **FusionMind choices [S], not supported by C-20 (or C-09):**
    - the lower median of Δ as the statistic;
    - the failure encoding (+∞/−∞, and 0 for both-failed pairs) and sorting with infinite values;
    - stratification by *primary family* as the group definition;
    - B = 9999 and the recorded seed;
    - the inverted-CDF (non-interpolating) quantile definition;
    - reporting infinite endpoints as "unbounded" and treating them as inconclusive;
    - the margin δ, any failure-rate cap and the ADR-007 Part B decision rule.
  - **Proposed citation replacement (not applied):** once C-20.1–C-20.3 are verified and the team approves, ADR-008 §5 and ADR-007 ("Assumptions requiring verification") would cite C-20 for the bootstrap method in place of C-09, and the "Before G2" schedule row would list C-20. C-09 would then be optional and stay unverified.
  - **Team approval record (blank; to be completed by the teammates themselves):**
    - Teammate 1 — name: ______ ; decision (approve / reject C-20 as the G2 bootstrap source): ______ ; date: ______
    - Teammate 2 — name: ______ ; decision: ______ ; date: ______
    - Claim verification (each locator checked against the PDF; copy read; supported / partly / not supported): C-20.1 ______ ; C-20.2 ______ ; C-20.3 ______ ; verified_by ______ ; verified_on ______
- **Status:** C-09 unverified; C-20 unverified, no claim checked; nothing approved; G2 and G2b not frozen; no protected data accessed.

## 2026-12-04 (Asia/Almaty) — Darwin framework runtime fingerprint correction (pre-G2)

- **Type:** engineering correction to the 2026-12-01 runtime fingerprint v2 entry.
- **Observation:** A local macOS arm64 Homebrew CPython 3.12.16 process mapped both the framework app executable and the shared framework library. Both files had the basename `Python` and different digests. The original classifier in `src/fusionmind/runtime.py` treated both as libraries. A T-TUN-10 regression reproduced the resulting same-name collision before the fix.
- **Correction:** The Darwin fingerprint identifies the native process executable separately from the loaded libraries. It records the base launcher and each shared Python library and adds `python_process_executable` when the executable would otherwise be counted as a library and its bytes differ from the base launcher. The optional field contributes to the v2 digest. The v2 policy and schema-v3 manifest retain their version labels.
- **Engineering checks:** Synthetic fixtures exercise exact binary digests, relocation, resolved aliases, same-name library conflicts, and refusal before sampling when any of the three framework binaries changes. The local static CPython 3.11 environment digest matched before and after the correction. Native interpreter identity on the local framework build had the expected three digests and matched across the launcher and fresh virtual environment processes. Local pytest reported 330 passing tests, and Ruff lint and formatting checks completed successfully.
- **Limitations and status:** The native framework smoke test exercised interpreter identity only. The hosted macOS 3.11 job log remained inaccessible, and hosted CI for this correction is pending. No protected experiment or restoration rehearsal was performed. G2 and G2b remain pending.

## 2026-12-04 (Asia/Almaty) — Follow-up on Darwin process executable coverage (pre-G2)

- **Type:** engineering correction to the Darwin framework runtime fingerprint entry above.
- **Observation:** The initial correction added `python_process_executable` only for paths that matched the library classifier. A T-TUN-10 regression changed the bytes of a separate executable named `python3.11` and reproduced the missing pin change.
- **Correction:** Darwin now records the name and SHA-256 of the native process executable whenever its bytes differ from the base executable’s, regardless of the filename. The field contributes to the existing v2 digest. Previously omitted distinct executables now produce a different pin. The local static Python 3.11 pin and the native Homebrew framework interpreter identity matched their values from before this follow-up.
- **Engineering checks:** Local pytest reported 331 passing tests, including 30 runtime fingerprint tests. Ruff lint and formatting and the Git whitespace check completed successfully.
- **Limitations and status:** The Homebrew CPython 3.12.16 probe covered native interpreter identity. Hosted macOS 3.11 and Windows validation remain pending. G2 and G2b remain pending.

## 2026-12-07 (Asia/Almaty) — G2 proposal approvals and C-20 attestation (recorded 2026-12-08, transcribed from the team record)

- **Type** — Decision record and personal source attestation, transcribed from the December 7 team record.
- **Sanzhar Kuralbay — written approval.** 2026-12-07, FusionMind ChatGPT conversation. “I also personally approve these exact scientific proposals.” He separately wrote, “I personally approve replacing C-09 with C-20 within this limited methodological scope.”
- **Yelzhan — verbal approval, as reported by Sanzhar Kuralbay.** Sanzhar reported the agreement in the FusionMind ChatGPT conversation on 2026-12-07. The original receipt omitted the channel. The December 7 addendum records an in-person meeting. Exact meeting date: not specified.
- **Scientific proposals** — The December 7 report lists U-07, U-08, U-19, ADR-003 items 2–5 (the provisions due at G2), ADR-004, ADR-007 Part B, the C-09 to C-20 substitution and the exact prospective same-host wording in TRD §7.3. It also records the intent to revise the schedule. The exact dated calendar remained a proposal. The separate C-20 attestation on December 7 listed Yelzhan’s explicit decision on the substitution as pending.
- **C-20 personal verification** — In his direct written attestation in the FusionMind conversation on 2026-12-07, Sanzhar states that he personally reviewed the relevant printed pages. The attestation covers C-20.1, §2, printed pp. 3–4, eq. (2.1), Fig. 1 and the sampling description. It covers C-20.2, §5, printed pp. 14–15, eqs. (5.1)–(5.2), the subsequent sampling description and Fig. 8. It covers C-20.3, §7, printed p. 23, eqs. (7.1)–(7.2). The scope is whole paired units, independent group-wise resampling and general percentile endpoints. The statistic, failure treatment and thresholds are project choices [S]. Exact interval coverage for this design remains unestablished.
- **Engineering rehearsal:** on the recorded Mac, the reconstructed Python environment returned the same v2 digest, `148c36c848406382d24bf31ee0e45e4ec3ead3ad16ec345c62eb80520c222f6c`. Two selected T-TUN-10 tests passed in each environment. Three synthetic run pairs matched on ordered input hashes and byte-for-byte candidate logs and summaries. Full OS restoration and cross-platform repeatability remain undemonstrated.
- **MEDIUM-A follow-up** — The rehearsal narrows the December 1 restoration concern to same-host Python environment reconstruction on the recorded OS build under the prospective TRD §7.3 amendment. Full OS restoration remains undemonstrated.
- **Status as of December 7** — The proposal approvals, source attestation and retained same-host engineering rehearsal were inputs to G2. The formal G2 decision, operator checks, lock and tag remained pending.

## 2026-12-08 (Asia/Almaty) — Written scientific decisions and reconciliation

- **Type** — Decision-record reconciliation. This entry follows the December 7 verbal report, its in-person addendum and the separate C-20 attestation. It also updates the December 2 C-20 proposal through the dated citation register and schedule notes above.
- **Yelzhan — written, channel not specified.** Sanzhar Kuralbay reported receiving the reply directly from Yelzhan in written correspondence on December 8. The message was reported as follows for item 2.

  > 2.да подтверждаю

- **Scope reported by Sanzhar** — U-07, U-08, U-19, ADR-003 items 2–5 (the provisions due at G2), ADR-004, ADR-007 Part B, the C-09 to C-20 substitution and the prospective TRD §7.3 amendment. Sanzhar identified item 1 as the separate manuscript and abstract exception. The exact item 2 prompt and original correspondence channel are unspecified. This entry preserves the reported written reply as historical context. The later [in-person record](#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection) supplies the scoped §1.2 record.
- **Source verification and adoption** — Sanzhar’s December 7 personal verification establishes the source status of C-20.1–C-20.3. The original report preceded the in-person reaffirmation and checked-copy confirmation recorded below. The Part B settings take effect at G2. The dated post-WISPO calendar remains a separate proposal.
- **Delivery and gate status** — In the December 8 readiness review, Codex recommended NO-GO for that day’s comparative evaluation. The December 8 publication handoff reports NO-GO for comparative evaluation before WISPO and identifies G4-I as the planned infrastructure-only delivery path, pending formal acceptance. The later [in-person record](#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection) documents the joint selection. G2 and G2b remain pending. Any future G2 freeze requires the operator’s exposure and split-identity checks, final configuration and environment evidence, and the reviewed preregistration, lock and tag under TRD §7.6, with separate human sign-off.
- **Experiment configuration, hashes, seeds and run ID for this entry** — Inapplicable. This entry reconciles decision records.

## 2026-12-08 (Asia/Almaty) — In-person confirmation and delivery selection

- **Type** — Decision record and checked-copy follow-up.
- **Sanzhar Kuralbay and Yelzhan — verbal approval, as reported by Sanzhar Kuralbay.** Sanzhar reports on 2026-12-08 in the FusionMind Codex conversation that both teammates explicitly reaffirmed their agreement in person on 2026-12-08, Asia/Almaty. The scope covers U-07, U-08, U-19, ADR-003 items 2–5 (the provisions due at G2), ADR-004, ADR-007 Part B, the C-09 to C-20 substitution for the scoped bootstrap methodology and the proposed TRD §7.3 same-host replacement. This separate record supplies the verbal form in IMPLEMENTATION_PLAN §1.2, including Yelzhan’s explicit decision on the C-20 substitution.
- **C-20 checked copy.** Sanzhar confirmed on 2026-12-08 that the copy he personally inspected for the December 7 attestation was the Springer publisher PDF recorded under `checked_copy` in `docs/citations.toml`. The verification date, printed-page locators and methodological scope in the December 7 record still apply.
- **Repository adoption.** Repository adoption takes effect when a reviewed PR that explicitly adopts the change and cites the December 8 §1.2 record is merged. This publication record documents the proposals. Until adoption, the current runtime rule in TRD §7.3 applies in full and C-09 remains the unverified source listed for G2. Upon adoption of the substitution, C-20 is the G2 source for the scoped bootstrap method and C-09 becomes optional unverified background. C-04 is needed only if metric definitions are cited. The claims provisions in ADR-003 items 2–5 and ADR-004 apply provisionally under IMPLEMENTATION_PLAN §1.1. They and the Part B settings take effect at formal G2 sign-off.
- **G4-I delivery selection.** Sanzhar Kuralbay reports that he and Yelzhan jointly selected the infrastructure-only G4-I delivery path in person on 2026-12-08, Asia/Almaty. Sanzhar reported the selection on the same date in the FusionMind Codex conversation. Formal G4-I acceptance and its prerequisite milestone records follow IMPLEMENTATION_PLAN §§1 and 7. G2, G2b and G4-I remain pending.
- **Competition roster.** The WISPO roster has three participants. The third participant contributes to presentation, poster, pitch preparation and exhibition materials. Scientific sign-off remains with Sanzhar and Yelzhan under IMPLEMENTATION_PLAN §1.2, and repository access remains governed by ADR-012. Any proposal to expand sign-off authority or repository access, or assign software implementation responsibility, requires an explicit human decision before it applies.
- **Experiment configuration, hashes, seeds and run ID for this entry** — Inapplicable. This entry records confirmations and the delivery selection.

## 2026-12-10 (Asia/Almaty) — Withdrawal of the G4-I selection, run consent and Part B decisions

- **Type** — Decision record.
- **Yelzhan — written approval, channel not specified.** Message dated 2026-12-10, transmitted to Claude Code in the session instructions on the recorded Mac on 2026-12-10:

  > мы на все согласны и даем разрешение

- **Sanzhar Kuralbay — approval as reported in writing by Yelzhan.** Earlier on 2026-12-10, in the same transmitted correspondence:

  > Санжар разрешил все

  Sanzhar's own signature line or PR approval is not part of this entry. Written confirmation may be added later as a new entry (IMPLEMENTATION_PLAN §1.2).
- **Decision** — The team withdraws the 2026-12-08 G4-I selection and plans G4-E for tier 1: TRD §7.6 steps 1–5 for `tier1-v1`, with one held-out attempt. The operator and the reviewer are not named in this record; the team names them before G2. Decision text: `wispo/g2-prep/01-decision-g4i-exit-and-run-consent.md`.
- **Part B questions P1–P9** — Each was decided per its recommendation in `wispo/g2-prep/02-adr007-partB-and-dev-questions.md`. Summary: ADR-007, "2026-12-10 — Team decisions on the Part B proposal (P1–P9)".
- **Gate status** — G2, G2b and G4-E pending. G4-I is not signed. This entry signs no gate.
- **Experiment configuration, hashes, seeds and run ID for this entry** — Inapplicable.

## 2026-12-10 (Asia/Almaty) — Repository adoption of the December 8 proposals

- **Type** — Decision record (repository adoption).
- **Adoption** — The PR from branch `g2/adoption` explicitly adopts two changes and cites the [December 8 §1.2 record](#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection): the substitution of C-20 for C-09 in ADR-008 §5(d), and the proposed TRD §7.3 same-host replacement for Runtime changes. It also records the P1–P9 decisions in ADR-007. Adoption takes effect when this reviewed PR is merged. ADR-007 Part B, ADR-003 items 2–5 and ADR-004 take effect at formal G2 sign-off, not here.
- **Not in this PR** — Configs, `protocol/`, tags and code.
- **Gate status** — G2, G2b and G4-E pending.
- **Experiment configuration, hashes, seeds and run ID for this entry** — Inapplicable.

## 2026-12-10 (Asia/Almaty) — Pre-registration of tier1-v1 (G2 protocol freeze)

- **Type** — Pre-registration (TRD §7.6 step 1).
- **Research question (U-07 / ADR-007 Part B, transcribed from `docs/ADR-007.md`, frozen without changes per P1)** — Full-horizon IAE on true pre-update output, primary E-P contrast C−B2. Lower median of all paired differences. B1 and legacy_ffp are references; mean IAE is the shared tuning objective. Hypothesis: C improves tracking by a practically important amount while meeting the failure conditions of the exact outcome rule.
- **Decision rule** — ADR-007 Part B rules 1–6, applied by `decide()` in `src/fusionmind_devanalysis/decision.py` (P2; the file is pinned in the lock). The rule applies only to E-P with n = 400 (P4). Rule 5 is reported as "practical equivalence in tracking", always with c, b and j (P3). E-S, E-A and E-X and all secondary metrics are descriptive.
- **Sources (register IDs, verified only)**
  - C-05: B1 baseline (verified in `docs/citations.toml`).
  - C-18: cross-entropy method for C (verified).
  - C-20: scoped paired and group-wise bootstrap (C-20.1–C-20.3 verified; adopted in ADR-008 §5(d) by the merged adoption PR #16).
  - Not cited as support: C-09 (unverified, optional background); C-04 (unverified).
- **Assumptions (ADR-005 tags)**
  - [S] Tuning budget M = 1000 objective evaluations each for B2, C and C_nom; grid 10×10×10; CEM population 50, elites 5, σ0 = 0.25, σmin = 0.02; tuning seed 20261201; B2 deterministic; B1 uses no candidate evaluations.
  - [S] Tuning batch n_T = 32: step family (scenario_index 0), tune samples 0–31, the same ordered inputs for B2 and C; tune split id 1.
  - [S] Gain bounds Kp [0.05, 2.5], Ki [0.0, 0.6], Kd [0.0, 2.0]; nominal plant α = 0.20, K = 1.0, d = 2, shared by B1 and C_nom.
  - [S] 400 test cases per family (step primary, pulse supplementary); suite seed 103; test split id 2; equilibrium initialization, ε = 0.000001, L_min = 12.
  - [S] E-S variants, one override each: α 0.15, α 0.25, K 0.8, K 1.2, d 0, d 3.
  - [S] Bootstrap B = 9999, seed 20261203, 95 % percentile interval as specified in ADR-007 Part B.
  - [S] Practical margin δ = 0.5 IAE; inclusive failure-rate cap 5 % (20 of 400) per primary controller, an a priori project choice (P5). Rationale per P7; the reason for d = 2 rather than d = 1 is not recorded.
  - Plant and profile parameters and the legacy reference gain are carried forward unchanged in `configs/parameters/tier1.toml`, with the evidence tag per parameter recorded in that file.
- **Experiment configuration**
  - `configs/suites/tier1-v1.toml` sha256 `0f422aa033cc5164a72320db328d73d19ae96306ddf2bf059637b4fa7a7acc2a`
  - `configs/parameters/tier1.toml` sha256 `4a24f48eee0364541ca08d82d5dc7f073bae5f90efa74b248f54699505650a65`
  - `configs/controllers/tier1.toml` sha256 `75fe7d16674a3e694268882dfb8ed28b02323ee78ef82ec3490166529dc905fd`
  - `configs/experiments/tier1-v1.toml` sha256 `fef74ef4876cfd5dddeac18e579bb6e60ca27caccda2496dd632a8c63bb37a77`
  - `src/fusionmind_devanalysis/decision.py` sha256 `5ffc4a0ea894ec3aa29461aef8dfee3a03d5914caa329a04a2ffec75a63f4b21`
  - `code_commit` `11b3df9f058f0a3efcd1d45031ee5d2417024dfc`
  - `verification_environment_sha256` `148c36c848406382d24bf31ee0e45e4ec3ead3ad16ec345c62eb80520c222f6c`
  - Lock `protocol/tier1-v1.prereg.toml` sha256 `02440ec14f6201dd85a40038bc6589f428b2024c599a2ef6934e0dfff4d47aca`, written by `wispo/g2-prep/tools/make_prereg_lock.py --also src/fusionmind_devanalysis/decision.py`.
  - Tag `tier1-v1-prereg`: set by a human on the merge commit after this PR is merged.
  - Seeds: suite 103, tuning 20261201, bootstrap 20261203. Split ids: tune 1, test 2.
  - `run_id`: inapplicable (no run at step 1).
- **Operator statement (Sanzhar Kuralbay, operator, written, 2026-12-10, transcribed verbatim)** — «Я, Санжар, оператор tier1-v1, никогда не генерировал, не читал и не видел ни одного tune- и test-эпизода tier1-v1; split 2 не используется в другой версии протокола. 10.12.2026.» Check run by the operator on main before the lock: `git tag -l '*-prereg'` printed nothing and `ls protocol` reported "No such file or directory".
- **Environment evidence (TRD §7.3 as adopted in PR #16)**
  - Preserved on the recorded Mac (macOS 26.6.2, build 25G83) in `~/fusionmind-g2-keep/`: CPython 3.11 archive, 39 wheels, `requirements-lock.txt`, source revision and a SHA-256 list of 44 files.
  - An offline rebuild from those artifacts gave the fresh-process fingerprint `148c36c8…2f6c`, equal to the lock value. The tuning and fingerprint tests passed in both environments (88 each), and the full suite passed (545).
  - Synthetic-fixture comparison: tuning runs in disposable fixture repositories with synthetic tune inputs (no tier1-v1 tune or test inputs) for tuning seeds 37, 41 and 53, in the original and the rebuilt environment. `candidates.csv` and `summary.json` were byte-identical in all three pairs, and the manifest input hashes and tuning batch matched. Evidence and hashes: `~/fusionmind-g2-keep/synthetic-comparison/`.
- **Observation** — Inapplicable (pre-registration; no tune or test data exist).
- **Interpretation** — Inapplicable.
- **Limitations (to be stated in materials)**
  - One tuning batch of 32 step cases (P6). Dev showed batch-to-batch changes of about the size of the margin, so the result is conditional on that batch.
  - Power with 400 pairs and the exact coverage of the interval for this design are not established. An inconclusive outcome is a reportable result.
  - The canonical environment is one recorded MacBook and its macOS build. Cross-platform numerical equality is not claimed.
  - The safeguards are procedural (TRD §7.6): they prevent accidental early access, not deliberate access.
- **G2 sign-off (IMPLEMENTATION_PLAN §1.2; the teammates fill in this record themselves)**
  - Sanzhar Kuralbay — form: ______ ; items: ______ ; date: ______
  - Yelzhan — form: ______ ; items: ______ ; date: ______
- **Status** — G2 ______ ; G2b pending; G4-E pending. No tune or test data accessed.

## 2026-12-10 (Asia/Almaty) — G2 sign-off for the tier1-v1 pre-registration

- **Type** — Gate sign-off record (G2, IMPLEMENTATION_PLAN §1.2).
- **Why a separate entry** — The [pre-registration entry](#2026-12-10-asiaalmaty--pre-registration-of-tier1-v1-g2-protocol-freeze) was merged in PR #20 with its sign-off lines blank. This log is append-only, so the sign-off is recorded here and completes those lines. The pre-registration entry itself is unchanged.
- **Source of the record** — Recorded by Claude Code at Sanzhar Kuralbay's written request in the Claude Code session on 2026-12-10, transcribing the message: «САМ СДЕЛАЙ ВОТ ЭТО МЫ ПРОВЕРИЛИ И РАЗРЕШАЕМ».
- **Items approved (both teammates)** — The prereg lock `protocol/tier1-v1.prereg.toml` (sha256 `02440ec14f6201dd85a40038bc6589f428b2024c599a2ef6934e0dfff4d47aca`), the five files and the code commit `11b3df9f058f0a3efcd1d45031ee5d2417024dfc` it pins, and the pre-registration entry, as merged to `main` in PR #20 (merge commit `1eab1ea`).
- **Sanzhar Kuralbay** — Written approval (own message, Claude Code session, 2026-12-10).
- **Yelzhan** — Verbal approval, as reported by Sanzhar Kuralbay. Channel and date of the approval: not specified. Reporting date: 2026-12-10. Yelzhan may add written confirmation, for example a PR approval from their own GitHub account; it would be recorded as a new entry.
- **Gate status** — G2 signed off by both teammates per this record. The tag `tier1-v1-prereg` is set by a human on `main` after this entry is merged. G2b and G4-E pending. No tune or test data accessed.
- **Experiment configuration, hashes, seeds and run ID for this entry** — As in the pre-registration entry; `run_id` inapplicable.

## 2026-12-10 (Asia/Almaty) — G2b: tier1-v1 gains lock

- **Type** — Gains freeze (TRD §7.6 step 3, G2b).
- **Tuning run (TRD §7.6 step 2)** — `run_id` `tier1-v1__tune__f61c82a50a11a134`, run by the operator Sanzhar Kuralbay on the recorded Mac from `main` at the `tier1-v1-prereg` tag, 2026-12-10 13:22:39–13:22:49 (+05). One invocation. Results committed unchanged on `g2/tune-results` and merged to `main` (`16cbdb4`).
- **Gains lock** — `protocol/tier1-v1.gains.toml` sha256 `5dea0675b059093f78e379df055e3ac469263a6989a2272b729b633fd2015cbd`, written by `wispo/g2-prep/tools/make_gains_draft.py` from the committed manifest (sha256 `922fc39c84a5559a40ecc47fd7723fe4d066cdd48bc5e960f0e36cb92b4bde99`). It records `protocol_hash` `02440ec14f6201dd85a40038bc6589f428b2024c599a2ef6934e0dfff4d47aca` (the G2 prereg lock) and the gains of B1, B2, C and C_nom.
- **Protected check (operator)** — `verify --gains-lock` printed: "Gains draft matches committed tuning evidence and frozen-code numerical replay."
- **Observation** — Inapplicable. Tuned gains and tuning scores are tune-split artifacts, not evidence about the comparison (ADR-003, ADR-004).
- **G2b sign-off (IMPLEMENTATION_PLAN §1.2)** — Pending.
- **Status** — Tag `tier1-v1-gains` is set by a human on `main` after this entry is merged. Held-out test not started. G4-E pending.
- **Seeds and configuration** — As in the pre-registration entry; tuning seed 20261201.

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
