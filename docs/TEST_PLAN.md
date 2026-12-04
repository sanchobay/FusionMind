# Test Plan
**Version:** 0.5 | **Date:** 2026-11-23 | **Status:** Draft — tests specified; **none of the new tests are implemented yet**

*FusionMind — a reduced-order, fusion-propulsion-inspired control and optimization study.*

## 1. Principles
- Every PRD requirement maps to at least one test ID. **Every test ID has a milestone.**
- Tests check closed-form expectations wherever possible.
- Tests are deterministic. Tolerances are stated per test; rtol means `|a − b| ≤ rtol·|b|`.
- ⚙ = automated in CI (macOS + Windows). ✋ = manual, recorded in the PR or the research log.
- **Conventions under test** are those in TRD §3:
  - t_k = k·dt;
  - trace row k holds pre-update values;
  - zero-order hold on the command and the disturbance;
  - update order per TRD §3.5.
- **A test only involves controllers that exist at its milestone:**
  - M2–M3: `legacy_ffp`, `pid_fixed`, and PID with explicit gains;
  - from M4: also B1, B2, C, C_nom.

## 2. Legacy tests (existing; migrated to pytest in M1)
| ID | Test | Status | Milestone |
|---|---|---|---|
| T-LEG-01 | Identical inputs → identical DataFrame | Passing (4/4 run on 2026-11-23, Python 3.9.6 venv) | existing; M1 migration |
| T-LEG-02 | Response and command within [0, 100] | Passing | existing; M1 |
| T-LEG-03 | Disturbance changes the response somewhere (weak; superseded by T-MOD-04) | Passing | existing; M1 |
| T-LEG-04 | Invalid target / steps → `ValueError` | Passing | existing; M1 |

## 3. Reproducibility and pairing (T-REP)
| ID | Test | Pass condition | Milestone |
|---|---|---|---|
| T-REP-01 ⚙ | Same `EpisodeInputs` + controller → same trace | All arrays bit-equal | M2 |
| T-REP-02 ⚙ | Dev-split suite evaluated twice in fresh processes | `episodes.csv` and `summary.json` SHA-256 identical | M3 |
| T-REP-03 ⚙ | Sampled-parameter columns identical across controllers, per key | Equal | M3 |
| T-REP-04 ⚙ | Figures regenerated from a `run_id` | Identical data tables | M6 |
| T-REP-05 ⚙ | Cross-OS metric agreement | rtol ≤ 1e-12 | M3 |
| T-REP-06 ⚙ | Global `random` / `numpy.random` state advanced before a run | Trace unchanged | M2 |
| T-REP-07 ⚙ | **Paired inputs:** for every key, `EpisodeInputs.sha256` is identical for every controller available at the milestone; the trace columns `w` and `v` equal `EpisodeInputs.disturbance` and `.meas_noise` | Equal | M2 (legacy_ffp, pid_fixed); re-run at M4 including B1/B2/C/C_nom |
| T-REP-08 ⚙ | **Stream independence:** changing the noise level leaves the params and disturbance arrays unchanged; changing the disturbance profile leaves the params and noise unchanged | Bit-equal | M2 |
| T-REP-09 ⚙ | Controllers consume no plant-stream random numbers | Draw counts independent of the controller | M2 |
| T-REP-10 ⚙ | **Array immutability:** writing to any `EpisodeInputs` array or finished trace array raises `ValueError`; mutating the caller's source array after construction does not change `EpisodeInputs`; recomputed `sha256` equals the stored value | Pass | M2 |
| T-REP-11 ⚙ | **Canonical serialization (ADR-011 §4):** the same key and plant params give identical JSON bytes and hash regardless of field-construction order; NaN/∞ refused; a known fixture key reproduces a stored hash; `split_id`s are dev 0, tune 1, test 2; `scenario_index` values are unique and explicit in the suite file | Pass | M2 (key, params, hash); M3 (suite file checks) |

## 4. Model and simulation contracts (T-MOD; optional Tier 2: T-PHY)
### 4.0 Test fixtures and preconditions
**Fixture F0** (the default for T-MOD / T-CTL):
- surrogate plant with K = 1, d = 0, α ∈ (0, 1);
- no state bounds;
- v ≡ 0, w ≡ 0;
- actuator limits wide enough that **no saturation occurs** — each test asserts `sat ≡ False` unless saturation is the subject;
- x0 = r[0];
- horizon N stated per test.

Closed-loop tests also need a **stable configuration**: for legacy FF+P, |1 − α(1+Kp)| < 1 (asserted). PID tests use gains from a fixture table that has been checked to give decaying error on F0 (asserted in the test). Each row below states only what differs from F0.

### 4.1 Tests

| ID | Test | Pass condition | Milestone |
|---|---|---|---|
| T-MOD-01 ⚙ | **Golden:** wrapper vs. V0.1 arrays from commit `2a8c4c0` (TRD §3.8 mapping) | Targets 0..100 step 5 × disturbance on/off; abs error ≤ 1e-12 | M2 |
| T-MOD-02 ⚙ | Closed-loop pole — F0, `legacy_ffp`, setpoint step at k = 0 | e[k+1]/e[k] = 1 − α(1+Kp) within 1e-9 for all k with \|e[k]\| > 1e-12 | M2 |
| T-MOD-03 ⚙ | Steady-state offset — F0 with constant w ≠ 0 from k = 0, `legacy_ffp`, N large enough that \|1 − α(1+Kp)\|^N < 1e-9 | x − r → w/(α(1+Kp)) within 1e-6 | M2 |
| T-MOD-04 ⚙ | **Disturbance onset at step s** — F0 with w[k] = δ for k ≥ s (vs. δ = 0), `legacy_ffp` or `pid_fixed` | For k ≤ s, the columns `r, y_true, v, y_meas, u_cmd, u_applied, u_eff, sat` are equal; `w[k]` differs from k = s; `y_true` first differs at k = s+1; `u_cmd` first differs at k = s+1 | M2 |
| T-MOD-05 ⚙ | Delay timing — F0 with d ∈ {0, 1, 3}, `u_init` = x0/K, open-loop recording controller that steps `u_cmd` at k₀ > d | `y_true` constant up to k₀ + d, first changes at k₀ + d + 1 | M2 |
| T-MOD-06 ⚙ | Saturation | `u_applied` within limits; `sat[k]` iff `u_applied[k] ≠ u_cmd[k]` | M2 |
| T-MOD-07 ⚙ | Plant gain — F0 with K ∈ {0.5, 2}, open loop, constant u inside the limits | `y_true` → K·u within 1e-9 | M2 |
| T-MOD-08 ⚙ | Update order and trace convention (recording controller) | `act` sees `y_meas[k]` from the pre-update state; `observe_applied` runs after `act` and before `plant.step`; trace length N; `x_final` stored separately | M2 |
| T-MOD-09 ⚙ | Delay-buffer initialization — F0 with d ∈ {1, 3}, K > 0, `u_init` = x0/K inside the limits, r ≡ x0, `pid_fixed` with I[0] = `u_init` | `u_eff[k] = u_init` for k < d; `y_true ≡ x0` for all k (no start-up transient) | M2 |
| T-MOD-10 ⚙ | Disturbance entry point, recurrence only | Test the recurrence directly with α = 0 and a single pulse w[s] = δ: x[s+1] − x[s] = δ. Verify separately that the production plant configuration rejects α = 0. | M2 |
| T-PHY-01..06 ⚙ | Tier 2: F = ṁvₑ; P_jet = ½Fvₑ; steady-state F = 2ηP/vₑ; Isp = vₑ/g₀ (sourced); time-step convergence; power bounds and rate limit | TRD §4; tolerances fixed in M7 | M7 (only if G3 passes) |

## 5. Controllers and tuning (T-CTL, T-TUN)
| ID | Test | Pass condition | Milestone |
|---|---|---|---|
| T-CTL-01 ⚙ | `legacy_ffp` law | `u_cmd = r + Kp(r − y_meas)` | M2 |
| T-CTL-02 ⚙ | **P-only PID:** Ki = Kd = 0 | `u_cmd = Kp·e + I[0]` exactly, on every step, including saturated steps (integrator disabled, TRD §3.6); with `u_init = 0` this is pure P | M2 |
| T-CTL-03 ⚙ | Integral action — F0 with constant w ≠ 0, PID with Ki > 0 from the stable fixture table, no saturation (asserted) | Final \|e\| ≤ 1e-6 | M2 |
| T-CTL-04 ⚙ | Back-calculation anti-windup — F0 with narrow limits forcing saturation for a known interval, Ki > 0, Kp > 0 | Per saturated step, ΔI = dt·Ki·e + (dt/Tt_eff)·(u_applied − u_cmd), with Tt_eff = max(Tt, dt) from the TRD §3.6 rule; post-saturation overshoot lower than with anti-windup disabled (Tt = ∞) | M2 |
| T-CTL-05 ⚙ | `reset()` restores the initial state | Repeated episodes identical | M2 |
| T-CTL-06 ⚙ | Every **registered** controller runs on every suite scenario | Finite outputs | M3 (legacy_ffp, pid_fixed); M4 (+ B1, B2, C, C_nom) |
| T-CTL-07 ⚙ | Saturation feedback | `observe_applied` receives the clipped `u_applied` | M2 |
| T-CTL-08 ⚙ | Bumpless start, no derivative kick — F0 (so y_meas[0] = y_true[0] = r[0]), Tf > 0 | u_cmd[0] = u_init; a later setpoint step adds no D-term impulse | M2 |
| T-CTL-09 ⚙ | Ki = 0 integrator frozen | I unchanged across a forced-saturation interval | M2 |
| T-CTL-10 ⚙ | **Derived constants and validation (TRD §3.6):** Tt = √(Ti·Td) or Ti; Tt_eff = max(Tt, dt) (a case with Tt < dt uses dt); Tf = Td/10 (Tf = 0 when Kd = 0); explicit Tt/Tf overrides honoured; `ConfigError` for each invalid case listed in TRD §3.6 (including Ki > 0 with Kp = 0 and no explicit Tt, and Kd > 0 with Kp = 0 and no explicit Tf) | Pass | M2 |
| T-TUN-01 ⚙ | Budget accounting | B2 and C each perform exactly M candidate evaluations = M·n_T `run_episode` calls; B1 makes 0; C_nom makes M·n_T | M4 |
| T-TUN-02 ⚙ | Split access | Before G2, tuners accept dev inputs only; tune inputs need a valid prereg lock (fixture lock in tests) | M4 |
| T-TUN-03 ⚙ | Tuner determinism | Same seed → same gains | M4 |
| T-TUN-04 ⚙ | Optimizer sanity on a synthetic objective with a known optimum | Within tolerance | M4 |
| T-TUN-05 ⚙ | **Parity:** B2 and C share the gain bounds, the objective object and the tuning batch `T` | Equal | M4 |
| T-TUN-06 ⚙ | **Identical schedule and failure accounting:** the episode keys evaluated per candidate are identical, in order, for B2 and C; an injected failing episode counts against the budget and gives J = +∞ for both tuners; failures are logged | Pass | M4 |
| T-TUN-07 ⚙ | **B1 rule (U-05, Accepted 2026-11-25):** for fixture nominal values, τ = −dt/ln(1 − α_nom) and θ = d_nom·dt reproduce the discrete plant's step response exactly (derivation); the B1 gains equal the C-05 Table II PID expressions (eq 74, p. 257; Table II, p. 259) mapped by Kp = kc, Ki = kc/τI, Kd = kc·τD, with expected values taken only from the Verified source; with θ_nom = 0 the gains equal Table I entry A (PI, Kd = 0); zero `run_episode` calls; B1 and C_nom read the same nominal values; α_nom = 1 refused | Pass | M4 |
| T-TUN-08 ⚙ | **CEM conformance (ADR-006 A1, A6):** G = M/P iterations with P·G = M (a config where P does not divide M is refused); one P×3 draw per iteration from `default_rng(tuning_seed)`; clipping to the unit cube; elite ranking by (J, gains) with +∞ last; σ floor applied; no early stop; the returned candidate is the best evaluated one (never the final mean) | Pass | M4 |
| T-TUN-09 ⚙ | **Grid and bounds (A2, A3):** n_Kp·n_Ki·n_Kd = M, otherwise refused; linear spacing including both bounds; lexicographic order; bounds with lo_Kp ≤ 0, lo ≥ hi or non-finite values refused; every box point constructs a valid `PIDConfig` | Pass | M4 |
| T-TUN-10 ⚙ | **Tuning provenance, replay and gains-lock checks (A4, A7, A9, A10):** fixture runs publish the schema-v3 candidate log, summary, hashes and both budget units. Fresh Python processes reproduce the exact payload bytes. Verification rejects incorrect budgets, non-finite selections, retagged payloads with fabricated B2/C/C_nom scores or failure flags, altered CEM elite trajectories, wrong sample seeds, and mismatched code, configuration or runtime identities. An uncommitted run, forged capability or interrupted replay cannot authorize held-out evaluation. Replay after gains tagging reads only the locked tune run and writes no evidence. **Fixture locks and synthetic inputs only.** | Pass | M4 |

## 6. Metrics and statistics (T-MET, T-STA) — synthetic signals
| ID | Check | Milestone |
|---|---|---|
| T-MET-01 ⚙ | IAE as a left Riemann sum over k = 0..N−1; `x_final` excluded | M3 |
| T-MET-02 ⚙ | Overshoot % on the step window W (ADR-008 §2–3): known peak → expected %; none → 0; down-steps use σ; A < ε → N/A | M3 |
| T-MET-03 ⚙ | Settling time T_s = (k* − s)·dt measured from the step: entry and staying → k* − s; re-exit → later entry; never → \|W\|·dt flagged not settled; A < ε → N/A | M3 |
| T-MET-04 ⚙ | Total variation \|u[0] − u_init\| + Σ\|Δu_applied\| (initial jump included) | M3 |
| T-MET-05 ⚙ | Saturation fraction | M3 |
| T-MET-06 ⚙ | Constraint-violation count — **Tier 2 only** (ADR-008) | M7 (only if G3 passes) |
| T-MET-07 ⚙ | Metrics use `y_true`, not `y_meas` | M3 |
| T-MET-08 ⚙ | Windows and episode status: step s and window end e detected per ADR-008 §2; step family with a disturbance or stochastic w in W refused; \|W\| < L_min refused; disturbance families give overshoot/settling N/A; a raising or non-finite episode is `failed`, never a number | M3 |
| T-STA-01 ⚙ | Bootstrap CI reproducible for a fixed seed | M3 |
| T-STA-02 ⚙ | Coverage sanity on synthetic data | M3 |
| T-STA-03 ⚙ | Sign convention: Δ = C − B2; "C better" → negative | M3 |
| T-STA-04 ⚙ | **Failure encoding (ADR-008 §5):** ok/ok → finite Δ; C-only failed → +∞; B2-only failed → −∞; both failed → 0 and counted; no NaN anywhere; failure counts and rates and the discordant table match the inputs; failed values are never dropped | M3 |
| T-STA-05 ⚙ | **Order statistics:** lower median at index ⌈n/2⌉ − 1; inverted-CDF quantiles (no interpolation) with ±∞ present; bootstrap resampling stratified by family, preserving per-family counts; seeded reproducibility | M3 |

## 7. Comparison, schedule, protocol integrity, provenance and UI
| ID | Test | Pass condition | Milestone |
|---|---|---|---|
| T-CMP-01 ⚙ | Paired design in results | Same `EpisodeInputs.sha256` for every controller row per key | M3 |
| T-CMP-02 ⚙ | Dev / tune / test disjointness | Pairwise-disjoint keys; distinct `split_id`s | M3 |
| T-CMP-03 ⚙ | `summary.json` = recomputation from `episodes.csv` | Equal | M3 |
| T-CMP-04 ⚙ | Failure list = E-P episodes with Δ(C − B2) > 0 | Equal | M5 |
| T-CMP-05 ⚙ | E-S grid complete, each cell with its override hash | Complete | M5 |
| T-CMP-06 ⚙ | Tier 2 schema parity | Validates against the Tier 1 schema | M7 (only if G3 passes) |
| T-CMP-07 ⚙ | Primary contrast C − B2 computed on E-P only; B1 contrasts descriptive | `summary.json` fields | M5 |
| T-CMP-08 ⚙ | **Schedule completeness:** the evaluator runs exactly the blocks, families and controllers declared in `experiments/tier1-v1.toml`; E-P uses only `primary` families; nothing extra is run | Fixture schedule at M3; real schedule at M5 | M3, M5 |
| T-SCN-01 ⚙ | Suite loads; version, hash and scenarios present | | M3 |
| T-SCN-02 ⚙ | Any suite edit changes its hash | | M3 |
| T-SCN-03 ⚙ | After G2, CI fails if any G2-immutable file hash (TRD §7.5) differs from the prereg lock | | M3 (fixture lock); enforced from G2 |
| T-SCN-04 ⚙ | Every family has `role` ∈ {primary, supplementary}; at least one primary | | M3 |
| T-SCN-05 ⚙ | **U-17 suite checks:** every family declares `u_init_rule` and response type (both hashed; rule in the manifest); `u_init_clipped` recorded per episode; a primary step family with clipping refused; `equilibrium` requires `r_initial == x0` | | M3 |
| T-INT-01 ⚙ | **Ancestry checker on fixture repositories:** a fixture repo with tags `prereg` → tuning results → `gains` → test results → `results` passes; each wrong order fails, as does a test manifest missing a lock | Pass | M3 |
| T-INT-02 ⚙ | **Lock requirements by split:** tune without a prereg lock → refused; tune with a prereg lock and **no** gains lock → allowed, manifest gains fields `null`; test without a gains lock → refused | Pass | M3 |
| T-INT-03 ⚙ | Hash mismatch on any G2-immutable item → tune and test refused | Raises | M3 |
| T-INT-04 ⚙ | Dirty tree → tune and test refused | Raises | M3 |
| T-INT-05 ⚙ | **Attempt before inputs:** a `started` entry is written to `ATTEMPTS.jsonl` before the first test-split `EpisodeInputs` is generated (instrumented generator); a `completed` entry is written with `run_id` and hashes | Order verified | M3 |
| T-INT-06 ⚙ | The guarded evaluator samples only the registered test keys after writing the attempt record. Public and private sampling paths reject missing, forged, out-of-scope and expired capabilities before creating random streams. | Pass | M3 |
| T-INT-07 ✋ | Labels match the modelled variables and units | Reviewer checklist | M6 |
| T-INT-08 ⚙ | **Actual ancestry after evaluation:** `cli verify --ancestry` on the real repository after the test-results commit | Pass; output stored with the results | M5 |
| T-INT-09 ⚙ | **No silent repeat:** with any existing entry in `ATTEMPTS.jsonl`, a test run is refused; with `--rerun --deviation <id>`, it is allowed only if `<id>` exists in the fixture RESEARCH_LOG, and the new attempt is appended (never overwritten) | Pass | M3 |
| T-INT-10 ⚙ | **Interrupted attempt:** a simulated crash after `started` leaves the entry in place; the authorized re-run reproduces the same `episode_inputs_sha256` | Pass | M3 |
| T-INT-11 ⚙ | **No reuse of exposed cases:** a new protocol version whose test `split_id` appears in another `protocol/*.prereg.toml` is refused | Raises | M3 |
| T-INT-12 ⚙ | **Gains-lock ancestry:** a test run on a commit that does not descend from the gains tag, or with a gains lock that mismatches the tuning manifests, is refused | Raises | M3 |
| T-PRV-01 ⚙ | Manifest schema v3, with split-dependent lock fields (TRD §6) | | M3 |
| T-PRV-02 ⚙ | `payload_sha256` matches the files | | M3 |
| T-PRV-03 ⚙ | Every `Parameter` has `dtype`, unit and tag; E has a `source_id`; `int` parameters use `fixed`/`int_uniform` with integer bounds (the delay `d` is `int_uniform`); declared constraints are enforced (K > 0, 0 < α ≤ 1, d ≥ 0); exempt values (ADR-005 Amendment 1) live only in the legacy path or in `tests/` | Pass | M2 |
| T-PRV-04 ⚙ | Every `source_id` used in configs refers to an entry of `docs/citations.toml` with `status = "verified"` (U-09, Accepted 2026-11-25). Tier 1 uses: the B1 tuning rule (C-05) and the CEM optimizer (C-18, the primary methodology reference under U-06; C-06 optional if it becomes accessible and verified) | | M4 |
| T-PRV-05 ⚙ | **Register schema (U-09, Accepted 2026-11-25):** `docs/citations.toml` parses; IDs unique and well-formed; status and `record_check` values from the allowed sets; every `verified` entry has `verified_by`, an ISO `verified_on`, a DOI or URL and a non-empty `locator` on every claim; IDs and statuses agree with the human-readable RESEARCH_LOG table, which mirrors the authoritative `docs/citations.toml` | | M4 |
| T-UI-01 ⚙ | Banner: title + subtitle + status line on first render | AppTest | M6 |
| T-UI-02 ⚙ | Tier 1 axes labelled "dimensionless" | AppTest | M6 |
| T-UI-03 ⚙ | No "final tracking error" headline metric | AppTest | M6 |
| T-UI-04 ⚙ | Forbidden-term scan of all app text **excluding the exact registered title string** (TRD §9.1), and only when subtitle and status line are present in the same view: "AI-powered", "AI controller", "fusion engine simulator", "validated", "machine learning", "neural" | AppTest | M6 |
| T-UI-05 ✋⚙ | Telemetry disabled ⚙; offline launch ✋ | | M1, M6 |
| T-UI-06 ⚙ | Tier 2 units and the caption "follows from assumed inputs" | AppTest | M7 (only if G3 passes) |

### M3 pytest traceability

| Contract IDs | Pytest functions |
|---|---|
| T-MET-01, T-MET-04, T-MET-05, T-MET-07 | `test_t_met_01_04_05_07_true_output_left_riemann_and_applied_command` |
| T-MET-02, T-MET-03 | `test_t_met_02_signed_overshoot`, `test_t_met_03_settling_from_step_and_censoring` |
| T-MET-08 | `test_t_met_08_window_and_disturbance_na`, `test_t_met_08_nonfinite_trajectory_is_failed`, `test_t_cmp_08_exact_dev_schedule_and_t_met_08_raising_runner`, `test_t_met_08_t_sta_01_04_mixed_families_keep_failed_step_metrics_na` |
| T-STA-01, T-STA-05 | `test_t_sta_01_05_order_statistics_and_stratified_counts`, `test_t_met_08_t_sta_01_04_mixed_families_keep_failed_step_metrics_na` |
| T-STA-02 | `test_t_sta_02_synthetic_coverage_sanity` |
| T-STA-03, T-STA-04 | `test_t_sta_03_04_pairing_and_failures`, `test_t_met_08_t_sta_01_04_mixed_families_keep_failed_step_metrics_na`, `test_applicable_step_metric_failures_remain_in_order_statistics` |
| T-SCN-01, T-SCN-02, T-SCN-04, T-REP-11 (suite portion) | `test_t_scn_01_02_04_and_t_rep_11_explicit_family_indices` |
| T-SCN-03, T-INT-03 | `test_t_scn_03_and_t_int_03_committed_frozen_changes_rejected` |
| T-SCN-05 | `test_t_scn_05_validation_without_sampling`, `test_t_scn_05_clipping_and_rules_in_outputs` |
| T-REP-02, T-REP-03, T-CMP-01, T-CMP-03, T-CTL-06 | `test_t_rep_02_cmp_01_03_and_t_ctl_06_dev_runs` |
| T-REP-05 | `test_t_rep_05_analytic_metric_reference` (same tolerance on the macOS and Windows CI jobs) |
| T-CMP-02, T-INT-06 | `test_t_cmp_02_split_keys_and_t_int_06_public_sampler_refuses`, `test_test_sampler_requires_an_active_attempt_and_exact_scope` |
| T-CMP-08 | `test_t_cmp_08_exact_dev_schedule_and_t_met_08_raising_runner`, `test_t_int_05_09_10_attempt_order_interruption_and_repeat` |
| T-INT-01 | `test_t_int_01_12_tag_ancestry_and_tuning_manifest_integrity`, `test_t_int_05_09_10_attempt_order_interruption_and_repeat` |
| T-INT-02, T-PRV-01, T-PRV-02 | `test_t_int_02_and_t_prv_01_02_split_fields_and_payloads`, `test_t_int_02_tune_closed_after_matching_gains_tag`, `test_t_int_05_09_10_attempt_order_interruption_and_repeat`, `test_failed_publication_leaves_no_empty_result_directories` |
| T-INT-04 | `test_t_int_04_dirty_tree_and_missing_gains_refused` |
| T-INT-05, T-INT-09, T-INT-10 | `test_t_int_05_09_10_attempt_order_interruption_and_repeat` |
| T-INT-11 | `test_t_int_11_reused_test_split_id_refused`, `test_t_int_11_history_remembers_retired_prereg_locks`, `test_t_int_11_unrelated_or_invalid_tags_do_not_reserve_split_ids` |
| T-INT-12 | `test_t_int_01_12_tag_ancestry_and_tuning_manifest_integrity` |

### M4 pytest traceability

| Contract IDs | Pytest functions |
|---|---|
| T-TUN-01, T-TUN-05, T-TUN-06 | `test_t_tun_01_05_06_b2_and_c_share_budget_runner_and_order`, `test_t_tun_01_07_c_nom_uses_b1_nominal_and_preserves_exogenous_batch`, `test_t_tun_10_seed_budget_artifacts_and_guarded_gains_chain` |
| T-TUN-02 | `test_preliminary_objective_rejects_protected_keys`, `test_t_int_02_and_t_prv_01_02_split_fields_and_payloads`, `test_t_int_04_dirty_tree_and_missing_gains_refused`, `test_t_int_02_tune_closed_after_matching_gains_tag` |
| T-TUN-03, T-TUN-04 | `test_t_tun_03_04_seeded_cem_reproduces_a_synthetic_optimum`, `test_t_tun_04_seeded_cem_converges_near_an_interior_optimum`, `test_b2_finds_evaluated_optimum_of_synthetic_objective_deterministically` |
| T-TUN-07 | `test_t_tun_07_b1_closed_form_and_exact_sampled_step`, `test_t_tun_07_b1_refuses_singular_alpha_and_non_tier1_dt`, `test_b1_guard_checks_positive_delay_region_and_keeps_zero_delay_pi`, `test_b1_rejects_exactly_epsilon_over_theta_point_eight` |
| T-TUN-08 | `test_t_tun_08_draw_shape_elites_updates_clipping_and_best_seen`, `test_cem_refuses_invalid_settings`, `test_cem_rejects_invalid_budget_or_seed_before_simulation` |
| T-TUN-09 | `test_t_tun_09_grid_is_linear_inclusive_and_lexicographic`, `test_t_tun_09_invalid_gain_bounds_rejected`, `test_t_tun_09_invalid_grid_budget_does_not_call_objective`, `test_grid_interior_is_bit_exact_to_proposed_a2_expression` |
| T-TUN-10 | `test_tuning_integration.py` covers seed, budget, publication and gains-lock checks. `test_tuning_replay.py` covers coordinated fabrication, elite trajectory, runtime pins and changes, stale and mismatched capabilities, missing and interrupted replay, and exact cross-process replay. The real profile sampler reproduces the ordered batch byte for byte using a separate fixture seed in a disposable repository. `test_runtime_fingerprint.py` covers the policy-v2 interpreter identity: fresh-process stability, platform library layouts, relocation, rebuilt or unidentifiable runtimes and refused v1 manifests. Darwin framework cases check separate launcher, app and library digests, resolution of path aliases, same-name library conflicts, and authorization refusal when any binary changes. A separate Darwin executable case tests pin changes for an ordinary executable filename and pin compatibility when the executable and launcher are byte-identical. |
| T-CTL-06, T-REP-07 | `test_t_ctl_06_t_rep_07_dev_controller_set_runs_on_every_paired_family` |
| T-PRV-04, T-PRV-05 | `test_t_prv_04_05_authoritative_citation_register_and_method_links` |

## 8. Claims and branding checklist (Gate G4 — ✋, both teammates sign)
**Title exemption.** The exact registered title is not itself checked as an empirical claim, provided the subtitle and status line appear with it. Every other statement is checked.
- [ ] Every appearance of the title carries the subtitle **and** a current status line.
- [ ] No imagery, icon or name suggests a real vehicle, reactor, flight hardware or an affiliation.
- [ ] Nothing says or implies a fusion plasma, reactor or engine simulation or validation.
- [ ] No "AI-powered", "AI controller", "machine learning", "neural network" or "learns". "AI-driven optimization" appears only with its ADR-004 definition and only if C was evaluated; otherwise it is marked "planned".
- [ ] Result statements use "optimization-based tuning vs. equal-budget grid search", and are about **tracking performance** only.
- [ ] **G4-E variant:** every shown result comes from the completed held-out attempt recorded in `ATTEMPTS.jsonl` (`run_id`), with CI, failure cases and null/negative findings; supplementary blocks are labelled; any repeated or interrupted attempt is disclosed.
- [ ] **G4-I variant:** no tune- or test-split numbers are shown; the materials list accepted vs. pending milestones and say "experiments pending"; live runs are labelled "dev split · illustrative · not evidence"; any started but uncompleted held-out attempt is disclosed.
- [ ] Every citation shown has status "Verified".
- [ ] Tier 2 result statements appear only if G3 passed **and** M7 (including its own held-out evaluation and claims review) completed before G4, using the TRD §9.2 Tier 2 wording (assumed inputs, black-box source, not fusion physics); otherwise at most "designed, not implemented".
- [ ] The limitations slide lists the [S] assumptions, the [F] items, and the held-out-protection limitation (TRD §7.6).

## 9. Demo rehearsal (✋, protected period)
- Offline runs of the legacy demo and dev-split illustrative episodes **are allowed**.
- Tune and test runs are **not allowed**.
- Backup recording; timed 90-second script; 15-question Q&A.
