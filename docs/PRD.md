# PRD — Product Requirements Document
**Version:** 0.4 | **Date:** 2026-11-23 | **Status:** Draft — Tier 1 scope approved (ADR-002; Amendment 1 proposed: Tier 1 is the finals deliverable); requirements proposed

*FusionMind — a reduced-order, fusion-propulsion-inspired control and optimization study.*

## 1. Product vision
A local, reproducible research tool and dashboard that:
1. runs a frozen scenario suite against several controllers;
2. compares a classical baseline with optimization-based tuning using pre-registered metrics and uncertainty estimates;
3. shows judges exactly which parts are established physics [E], simplifying assumptions [S] and future work [F].

The dashboard **displays committed results**. It does not create new evidence at presentation time.

## 2. Current state (V0.1, before this PRD)
`app.py` is a dimensionless toy demo (a single feedforward+P controller, one disturbance pulse). Its headline metric "final absolute tracking error" reads ≈ 0 in every configuration, so it carries no information. That demo is kept as **Legacy mode** until FR-T1-12 replaces it.

## 3. Personas and demo story (≈ 90 s)
**Judge:**
1. Reads the title and subtitle banner and the "what we do / do not claim" panel.
2. Picks a scenario and two controllers, then sees the response, command and saturation side by side.
3. Opens the results table: median paired difference with 95% CI, worst cases, failure list.
4. Opens the assumptions panel: every parameter with unit, [E]/[S]/[F] tag and source.
5. Hears the status line: what is implemented, what is planned, and what is never claimed (TRD §9).
6. (Only if G3 passed) Sees Tier 2 thrust tracking in physical units, labelled as following from *assumed* inputs.

## 4. Priorities
- **P0** — Tier 1 MVP, required for the finals; must be done by Evidence freeze (G4-E; on the fallback path, G4-I applies and FR-T1-05/06/07 are replaced by the infrastructure pack).
- **P1** — Tier 1 improvement, built only if all P0 are done and there is time before G4.
- **Opt** — optional Tier 2, built only if feasibility Gate G3 passes (ADR-013). **Default: not built.**
- **P2** — stretch goal; only after P0 and P1.
- **Out** — not in this project.

## 5. Functional requirements — Tier 1 (P0)
| ID | Requirement | Acceptance criteria (automatable where marked ⚙) | Test IDs |
|---|---|---|---|
| FR-T1-01 | **Versioned scenario suite.** The user can select a frozen suite (e.g. `tier1-v1`) and a scenario inside it. | ⚙ The suite file loads; its version string and content hash are displayed; changing the file changes the hash. | T-SCN-01..03 |
| FR-T1-02 | **Controller registry** (ADR-006): candidate **C** (PID tuned by derivative-free optimization); **primary comparator B2** (the same PID tuned by grid search with the identical budget, gain bounds and objective); **additional reference B1** (nominal-model PID tuning, no simulation budget); `legacy_ffp` (sanity reference). `C_nom` (C's optimizer tuned on nominal parameters) is used only for the ablation. `pid_fixed` exists only for harness checks and is never shown as a baseline. | ⚙ Every registered controller runs on every scenario; a controller that is not implemented cannot appear in the UI; B2/C parity holds. | T-CTL-01..08, T-TUN-05 |
| FR-T1-03 | **Single-run time-series view** of a **dev-split** episode: setpoint, true response, measured response, commanded and applied command, saturation markers; axes labelled "dimensionless" with "step" as the time unit. | ⚙ AppTest: chart elements present; labels contain "dimensionless". | T-UI-02 |
| FR-T1-04 | **Side-by-side comparison** of two controllers on identical `EpisodeInputs`: the same sampled plant parameters, setpoint, external disturbance and measurement-noise sequence. | ⚙ Both runs report the same `EpisodeInputs.sha256`; the recorded disturbance and noise columns are equal. | T-CMP-01, T-REP-07 |
| FR-T1-05 | **Results table** loaded from the committed held-out evaluation (the completed attempt in `ATTEMPTS.jsonl`), **block E-P (primary families) only**, with supplementary blocks E-S/E-A/E-X shown separately and labelled: per metric, the median for each controller; the **primary contrast C − B2** (median paired difference, 95% bootstrap CI, worst case); secondary contrasts against reference B1. Shows suite version, protocol and gains lock hashes, and code version. | ⚙ The table equals a recomputation from `episodes.csv`; provenance and lock fields are non-empty. | T-CMP-03, T-CMP-07, T-PRV-01/02 |
| FR-T1-06 | **Failure-case list:** every held-out episode where candidate C is worse than primary comparator B2 on the primary metric. | ⚙ The count equals the number of episodes with a positive paired difference (sign convention in TRD §7). | T-CMP-04 |
| FR-T1-07 | **Sensitivity results:** the primary metric vs. at least 2 pre-registered swept uncertain parameters, for each controller. Shown as figures in the evidence pack (P0); an interactive tab is P1. | ⚙ The sweep grid is loaded from the results file; each cell links to its config hash. | T-CMP-05 |
| FR-T1-08 | **Scope banner:** title + mandatory subtitle + **status line** of what is implemented now (TRD §9.1), visible without scrolling. There is no forbidden branding ("AI-powered", "AI controller", "fusion engine simulator", "validated"…) and no spacecraft or reactor imagery. The exact registered title is exempt from the scan when shown with the subtitle and status line (TRD §9.1). | ⚙ AppTest: banner and status line present; forbidden-term scan passes. | T-UI-01, T-UI-04 |
| FR-T1-09 | **Assumptions panel:** every model and protocol parameter with value or range, unit (or "dimensionless"), [E]/[S]/[F] tag, and source ID or "assumed". | ⚙ The panel is generated from the typed config; a test fails if any parameter lacks a tag. | T-PRV-03 |
| FR-T1-10 | **Export:** per-episode results (CSV) and manifest (JSON) with provenance. | ⚙ The exported manifest validates against the schema in TRD §6. | T-PRV-01 |
| FR-T1-11 | **Command-line evaluation:** one command runs a suite and writes the results plus manifest; one command regenerates all figures from committed results. | ⚙ Two runs give identical result payloads (T-REP-02). | T-REP-02, T-REP-04 |
| FR-T1-12 | **Retire the uninformative metric.** The UI must not show final-step error as a headline metric; it is replaced by the metrics defined in ADR-008. | ⚙ AppTest: no element titled "final" tracking error. | T-UI-03 |
| FR-T1-13 | **Legacy mode** keeps the V0.1 behaviour reachable, explicitly labelled "legacy toy demo", until the M6 UI is accepted. | ⚙ Golden test T-MOD-01 passes. | T-MOD-01 |
| FR-T1-14 | **Workflow guards and held-out disclosure** (TRD §7.6): tune runs need the committed prereg lock only; test runs need both locks, an unused test `split_id` and no earlier attempt (or an explicit `--rerun --deviation`); every held-out attempt is written to `ATTEMPTS.jsonl` before any held-out input is generated. In addition, the evaluator refuses tune- and test-split runs without a valid committed protocol lock (and, for test, a gains lock), on a dirty tree, after any locked-hash change, or on a second test run. | ⚙ Guard tests pass. | T-INT-01..06, T-INT-08..12 |
| FR-T1-15 | **Simulation contracts:** the runner follows TRD §3 (exogenous pre-generated inputs, actuator saturation feedback to the controller, anti-windup, delay buffer initialized to `u_init`, normative update order, t_k = k·dt). | ⚙ Contract tests pass. | T-MOD-04..10, T-CTL-04, T-CTL-07, T-CTL-08, T-REP-07..09 |
| FR-T1-16 | **Complete experiment schedule:** every block (T-tune, E-P, E-S, E-A, E-X), family role and evaluated controller configuration (including C_nom) is declared in `configs/experiments/tier1-v1.toml` and the controller config before G2, then frozen. | ⚙ Schedule executor runs exactly the declared blocks; hashes frozen at G2. | T-CMP-08, T-SCN-03, T-SCN-04 |

## 6. Functional requirements — Tier 2 (Opt: only if Gate G3 passes; default not built; separate pre-registration and held-out identity; UI, tests, documentation and claims review must be complete before G4)
| ID | Requirement | Acceptance criteria | Test IDs |
|---|---|---|---|
| FR-T2-01 | **Propulsion-chain scenario:** thrust-target tracking through an uncertain, rate-limited parametric power source, at a fixed exhaust velocity per scenario. | ⚙ Steady-state thrust equals 2·η·P/vₑ within numerical tolerance for constant power (T-PHY-03). | T-PHY-01..06 |
| FR-T2-02 | **Physical units display:** thrust [N], jet power [W], exhaust velocity [m/s], specific impulse [s]. Every displayed number carries the caption "follows from assumed inputs". | ⚙ AppTest: unit strings and the caption are present. | T-UI-06 |
| FR-T2-03 | **Thrust–Isp trade-off view** at fixed jet power (analytic, [E]). | ⚙ The plotted curve satisfies F·vₑ = 2·P_jet at every point. | T-PHY-02 |
| FR-T2-04 | **Controller comparison on Tier 2** using the same harness, metrics and statistics as Tier 1. | ⚙ The Tier 2 results file has the same schema as Tier 1. | T-CMP-06 |
| FR-T2-05 | **Tier 2 sensitivity:** the primary metric vs. assumed efficiency, source time constant and fluctuation amplitude. | ⚙ As FR-T1-07. | T-CMP-05 |
| FR-T2-06 | **Parameter provenance:** every Tier 2 parameter tagged; values taken from literature need a verified citation (RESEARCH_LOG register status "Verified"). | ⚙ A test fails if a parameter tagged with a source ID references an unverified entry. | T-PRV-04 |

## 7. Stretch (P2) and out of scope
| ID | Item | Priority | Condition |
|---|---|---|---|
| FR-S-01 | Δv history from the Tsiolkovsky equation with propellant depletion | P2 | Tier 2 complete |
| FR-S-02 | Variable-exhaust-velocity scheduling (choose Isp over time at fixed power) | P2 | Tier 2 complete; new ADR |
| FR-S-03 | Controller trained by derivative-free random search (reinforcement-learning sense, ADR-004) | P2 | All P0 complete; equal-budget protocol extended |
| FR-S-04 | Polished scientific diagrams | P2 | After results are frozen |
| — | 0-D plasma burn model (Scope C) | Out | Future work |
| — | Neural-network / deep-learning controllers | Out | Future work |
| — | Real-device data or validation | Out | Not available |

## 8. Non-functional requirements
| ID | Requirement | Verification |
|---|---|---|
| NFR-01 | Runs fully offline once installed; no login, API keys or telemetry (Streamlit usage stats disabled). | T-UI-05, offline dry run |
| NFR-02 | Supports macOS and Windows; Python 3.11 per ADR-010 (proposed). | CI matrix (T-REP-05) |
| NFR-03 | Deterministic: identical config + seed → identical result payload on the same machine; ≤ 1e-12 relative difference across OSes. | T-REP-01..03 |
| NFR-04 | Every chart axis has a unit or is labelled dimensionless. | T-UI-02, T-UI-06 (Tier 2 only), manual check T-INT-07 |
| NFR-05 | Full Tier 1 suite evaluation finishes in ≤ 10 min on a team laptop (*proposed target; measure in M3*). | Timing recorded in M3 |
| NFR-06 | The UI displays committed results only; recomputation in the UI is limited to single illustrative **dev-split** runs. | Code review; T-INT-06 |
| NFR-07 | All code, configs and results committed to version control; no virtual environments or secrets. | `.gitignore`, PR review |

## 9. UX layout
- **Header:** title, subtitle, status line, scope banner (FR-T1-08).
- **Sidebar:** tier selector (Tier 2 hidden unless implemented), suite, scenario, controllers A/B, seed.
- **Main tabs:**
  1. **Run** — time series.
  2. **Results** — table + failures.
  3. **Sensitivity**
  4. **Assumptions & sources**
  5. **What we do / do not claim** — mirrors TRD §9.
  6. **Legacy demo** — until retired.

## 10. Definition of done
A requirement is done when it is:
- implemented;
- covered by the test IDs listed, all passing in CI;
- documented, including assumptions and tags;
- reproducible from committed configs;
- reviewed by the second teammate or recorded as "self-reviewed, pending" in the PR;
- consistent with the claims policy (ADR-003).
