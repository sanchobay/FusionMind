# TRD — Technical Requirements Document
**Version:** 0.5 | **Date:** 2026-11-23 | **Status:** Draft — Tier 1 scope approved (ADR-002; Amendment 1 proposed); architecture, simulation contracts and protocol proposed (ADR-005 … ADR-013)

*FusionMind — a reduced-order, fusion-propulsion-inspired control and optimization study.*

Evidence labels: **[E]** established physics or method · **[S]** simplifying assumption · **[F]** future research.

## 1. Current implementation
The repository contains the Tier 1 simulation core, development harness and controller-tuning components. The Streamlit entry point runs the V0.1 legacy demo. Tier 1 comparative experiments are pending.

### V0.1 legacy demo
- `app.py` (Streamlit) → `src/fusionmind/model.py::simulate(target, disturbance, steps=80)` → DataFrame with columns `step, target, response, command, disturbance`.
- **V0.1 step order** (needed by the golden test):
  1. setpoint `r = 20` if `step < 8`, else `target`;
  2. `command = clamp(r + 0.7·(r − x), 0, 100)`, computed from the **true** state;
  3. `perturbation = −1.7` for `30 ≤ step < 44` when enabled;
  4. `x ← clamp(x + 0.12·(command − x) + perturbation, 0, 100)`;
  5. the row for `step` stores **the post-update state** — so row k holds x[k+1] in the convention of §3.3 — together with `command[k]` and `perturbation[k]`. The initial state x[0] = 20 is not recorded.
- The V0.1 controller is feedforward + P, not pure P; its closed-loop pole is 1 − α(1+Kp). All its constants are hard-coded [S].
- The editable package is imported as `fusionmind`. The project uses Python 3.11 and the pinned dependency lock (ADR-010).

## 2. Target architecture (ADR-009)
```
configs/ (TOML, versioned) ─► typed frozen configs ─► Evaluator ─► results/<suite>/<split>/<run_id>/{episodes.csv, summary.json, manifest.json}
                                                        │   ▲
              EpisodeInputs (pre-generated, exogenous) ─┤   │ Metrics ─► Statistics (paired bootstrap)
                                                        ▼   │
                                     Runner: Scenario · Plant · Actuator(sat, delay) · Controller
protocol/ (pre-registration lock files, from G2) ─► Evaluator split guard + held-out attempt log (§7.6)
app.py ─► reads committed results; runs single illustrative dev-split episodes only
cli: python -m fusionmind.cli {evaluate, tune, freeze-gains, figures, verify}
```
**Layering rules:**
- The model, runner, metrics, statistics and evaluator never import Streamlit.
- `app.py` contains no model equations.
- No module keeps global random state.

### 2.1 Proposed package layout (created from M1 onward, not now)
```
src/fusionmind/
  parameters.py  config.py                     # Parameter, EvidenceTag, loading, canonical hashing
  plants/ base.py surrogate.py                 # Tier 1
  controllers/ base.py legacy_ffp.py pid.py
  tuning/ nominal.py grid.py cem.py
  scenarios/ base.py suite.py
  sim/ inputs.py actuator.py runner.py
  metrics.py stats.py provenance.py protocol.py evaluator.py cli.py
  model.py                                     # V0.1 compatibility wrapper (golden test)
  [optional Tier 2, only after G3] physics/rocket.py plants/propulsion_chain.py
configs/  parameters/tier1.toml  suites/tier1-v1.toml  controllers/tier1.toml  experiments/tier1-v1.toml
protocol/ tier1-v1.prereg.toml  tier1-v1.gains.toml   # created at G2 / G2b
tests/  results/
```

## 3. Simulation contracts
### 3.1 Time and timestamp convention
- Time is discrete: k = 0, 1, …, N−1, where N = `horizon_steps`.
- t_k = k·dt. The dimensionless Tier 1 surrogate requires dt = 1 and the unit is "step". An optional Tier 2 would use seconds.
- Store dt in `EpisodeInputs`. The runner rejects a requested dt that differs from the stored value before resetting the controller.
- Each sample is taken at the **start** of interval [t_k, t_{k+1}).
- The applied command and the disturbance are held constant over that interval (zero-order hold).
- A setpoint "change at step s" means r[k] takes the new value for all k ≥ s.
- Trace arrays have length N and hold **pre-update** values at index k. The terminal state x[N] is stored separately as `x_final`.
- Metrics sum over k = 0 … N−1 as a left Riemann sum (ADR-008).

### 3.2 Exogenous inputs are pre-generated (paired design, ADR-011)
Before an episode starts, its scenario builds an immutable `EpisodeInputs` object using the configured inputs, suite seed and **episode key** `(suite_version, split_id, scenario_index, sample_index)` (ADR-011 §1). The controller plays no part in sampling.

```python
@dataclass(frozen=True)
class EpisodeInputs:
    key: EpisodeKey
    plant_params: PlantParams          # α, K, d, bounds … sampled once
    setpoint: np.ndarray               # r[0..N-1]
    disturbance: np.ndarray            # w[0..N-1]   deterministic profile + optional stochastic part
    meas_noise: np.ndarray             # v[0..N-1]
    x0: float
    u_init: float                      # pre-episode applied command (§3.4)
    dt: float                          # positive time step; 1 for the Tier 1 surrogate
    sha256: str                        # hash of all fields above
```

**Random streams:** `SeedSequence(entropy=suite_seed, spawn_key=(split_id, scenario_index, sample_index))` is spawned into **three independent child streams**, in the order `params`, `disturbance`, `noise` (ADR-011 §2). Consequences:
- changing only `suite_version` changes the episode identity and hash while leaving the random draws unchanged;
- parameters are visited in ascending, case-sensitive name order. Fixed parameters consume no draws. Changing which parameters draw, their order or their distribution can shift later draws within the parameter stream;
- adding noise does not change the sampled parameters;
- a controller can never consume random numbers from the plant streams.

**Rules:**
- Disturbances are **exogenous**: they may depend on k and on the episode streams, never on the state or the command.
- **Immutability of array contents:**
  - The `EpisodeInputs` constructor copies every array (`np.array(x, dtype=np.float64, copy=True, order="C")`) and then sets `arr.flags.writeable = False`.
  - `sha256` follows ADR-011 §4: a canonical JSON header (key, plant_params, x0, u_init, dt, array names/dtypes/shapes), a newline, then the little-endian array bytes of `setpoint`, `disturbance`, `meas_noise`.
  - Trace arrays are made read-only when an episode finishes.
  - Code needing a modified array must copy it explicitly. Writing to a frozen array raises `ValueError` (T-REP-10).
- Controllers must be deterministic. Any controller randomness (e.g. inside a stochastic policy) needs its own stream, recorded in the manifest.

### 3.3 Interfaces (proposed; `typing.Protocol`)
```python
class Plant(Protocol):
    def initial_state(self, p: PlantParams, x0: float) -> PlantState: ...
    def step(self, s: PlantState, u_eff: float, w: float, p: PlantParams, dt: float) -> PlantState: ...
    def output(self, s: PlantState) -> float: ...                  # true controlled variable y_true

class Actuator:                                                     # owned by the runner, not the controller
    def __init__(self, u_min: float, u_max: float, delay_steps: int, u_init: float): ...
    def apply(self, u_cmd: float) -> tuple[float, bool]: ...        # (u_applied, saturated)
    def delayed(self, u_applied: float) -> float: ...               # FIFO push/pop → u_eff

class Controller(Protocol):
    name: str
    def reset(self, limits: tuple[float, float], u_init: float, r0: float, y0: float, dt: float) -> None: ...
    def act(self, k: int, r: float, y_meas: float) -> float: ...   # returns u_cmd (unsaturated)
    def observe_applied(self, k: int, u_cmd: float, u_applied: float) -> None: ...   # saturation feedback

class Scenario(Protocol):
    id: str; horizon_steps: int; dt: float
    def build_inputs(self, key: EpisodeKey, streams: Streams) -> EpisodeInputs: ...

class Tuner(Protocol):
    name: str
    def tune(self, episodes: Sequence[EpisodeInputs], budget_episodes: int, seed: int) -> TunedGains: ...
```

**Replacement for the `Tuner` interface (ADR-006 Amendment 2, A4–A6; Accepted 2026-11-25). It supersedes the signature above.** The budget unit is the candidate evaluation, not the episode. The shared objective owns the ordered batch `T`, so B2, C and C_nom cannot see different episodes (T-TUN-05). B1 is not a `Tuner`: it uses no objective and no budget.
```python
class Objective(Protocol):                     # one object per tuning run; C_nom's differs only by nominal parameters
    def __call__(self, gains: Gains) -> CandidateResult: ...        # J (+inf on any failure), episodes run, failures
class Tuner(Protocol):
    name: str
    def tune(self, objective: Objective, bounds: GainBounds, budget_candidates: int,
             seed: int | None) -> TuningResult: ...                # selected gains, J, candidate log, budget_used, episodes_used
def nominal_gains(nominal: PlantParams, rule: NominalRule, dt: float) -> Gains: ...   # B1 (U-05)
```

### 3.4 Actuator saturation and transport delay
- `u_applied[k] = clip(u_cmd[k], u_min, u_max)`, and `saturated[k] = (u_applied[k] ≠ u_cmd[k])`. Reject a non-finite command before clipping or sending feedback. Any rate limit is applied after clipping and also sets the flag.
- **Delay:** the plant receives `u_eff[k] = u_applied[k − d]`, where d ≥ 0 is an integer number of steps sampled per episode. d = 0 means no delay.
- **Delay-buffer initialization:** the FIFO holds d entries, all initialized to `u_init`. So for k < d, `u_eff[k] = u_init`.
- **Initial command (U-17):** Tier 1 defaults to `u_init_rule = "equilibrium"`. After sampling K for each episode, set `u_init = clip(x0 / K, u_min, u_max)`. If clipping changes the value, the applied initial command cannot hold x0 at equilibrium. A scenario may declare `u_init_rule = "fixed"` with an explicit `u_init` within the actuator limits. **M3 requirements (accepted with U-17):**
  - (a) `u_init_rule` is declared per scenario family in the suite file (hashed at G2) and recorded in the manifest;
  - (b) every episode records `u_init_clipped` (true if clipping changed x0/K); a primary step family with any clipped episode is refused at suite load;
  - (c) under `equilibrium`, suite validation requires `r_initial == x0`, so the plant starts at rest.
- **Saturation feedback:** after clipping, the runner calls `controller.observe_applied(k, u_cmd, u_applied)` before step k+1. Controllers must not compute the saturated value themselves.

### 3.5 Per-step update order (normative)
For k = 0 … N−1:
1. `y_true[k] = plant.output(s[k])`
2. `y_meas[k] = y_true[k] + v[k]`
3. `u_cmd[k] = controller.act(k, r[k], y_meas[k])`
4. `u_applied[k], sat[k] = actuator.apply(u_cmd[k])`
5. `controller.observe_applied(k, u_cmd[k], u_applied[k])` — anti-windup update
6. `u_eff[k] = actuator.delayed(u_applied[k])`
7. `s[k+1] = plant.step(s[k], u_eff[k], w[k], p, dt)`
8. Record row k: `k, t_k, r, y_true, v, y_meas, u_cmd, u_applied, u_eff, w, sat`. Here `v[k]` and `w[k]` are copies of `EpisodeInputs.meas_noise[k]` and `.disturbance[k]`, so traces can be checked against the inputs (T-REP-07).

After the loop, record `x_final = output(s[N])`.

**Consequence:** a change in `u_cmd` at step k₀ first affects `y_true` at step k₀ + d + 1 (test T-MOD-05).

### 3.6 PID with anti-windup (U-16, adopted 2026-11-24; identical for every compared PID controller)
Parallel-form gains `Kp, Ki, Kd ≥ 0`, time step `dt > 0`, actuator limits `u_min < u_max`.

**State:** integrator `I`, derivative term `D`, previous measurement `y_prev`, and the cached error `e` and command `u_cmd`.

**`reset(limits, u_init, r0, y0, dt)`:** `I = u_init` (bumpless start), `D = 0`, `y_prev = None`.

**`act(k, r, y)`** (y = y_meas[k]):
```
e      = r − y
if y_prev is None: y_prev = y                       # so D[0] = 0
D      = a·D − b·(y − y_prev),   a = Tf/(Tf + dt),  b = Kd/(Tf + dt)    # derivative on measurement, filtered
y_prev = y
u_cmd  = Kp·e + I + D                                # uses I before this step's update; cache e, u_cmd
```

**`observe_applied(k, u_cmd, u_applied)`** (called by the runner after clipping, TRD §3.5):
The supplied `u_cmd` must match the command cached by `act`.
```
if Ki > 0:  I ← I + dt·Ki·e + (dt/Tt_eff)·(u_applied − u_cmd)      # back-calculation
if Ki = 0:  I unchanged (integrator disabled; no back-calculation)
```

**Derived constants:** fixed rules, never tuned; computed once at `reset`.
- `Ti = Kp/Ki` (when Ki > 0); `Td = Kd/Kp` (when Kd > 0).
- `Tt = √(Ti·Td)` if Kd > 0, else `Tt = Ti`. Then **`Tt_eff = max(Tt, dt)`**, which keeps the tracking factor `dt/Tt_eff ≤ 1`.
- `Tf = Td/N` with **N = 10** (tag [S], a structural constant per ADR-005 Amendment 1). If Kd = 0, then D ≡ 0 and Tf is irrelevant (set Tf = 0).
- **Explicit overrides:** a config may give `Tt` (> 0) or `Tf` (≥ 0) explicitly. They are tagged [S] and recorded in the manifest.

**Validation (refuse at load, `ConfigError`):**
- any gain < 0, dt ≤ 0, u_min ≥ u_max, N ≤ 0;
- **Ki > 0 with Kp = 0 and no explicit Tt** (Ti undefined);
- **Kd > 0 with Kp = 0 and no explicit Tf** (Td undefined);
- explicit Tt ≤ 0 or Tf < 0.

**"Anti-windup disabled"** (comparison reference in T-CTL-04 only) means the tracking term is omitted (Tt = ∞).

**Legacy:** `legacy_ffp` implements `u_cmd = r + Kp·(r − y_meas)` exactly. It has no integrator, so `observe_applied` is a no-op.

**Tests:** T-CTL-02, T-CTL-04, T-CTL-07, T-CTL-08, T-CTL-09, T-CTL-10.

### 3.7 Tier 1 surrogate plant (all [S] — abstract, dimensionless)
`x[k+1] = x[k] + α·(K·u_eff[k] − x[k]) + w[k]`.
- Validation: `0 < α ≤ 1`, `K > 0`, delay `d` an integer ≥ 0 (ADR-005 Amendment 1).
- Optional state bounds `[x_min, x_max]` exist **only** for the legacy-compatibility configuration. With bounds, `x[k+1]` is clipped after the update.
- α, K, d, the noise standard deviation and the disturbance profiles are declared in `configs/parameters/tier1.toml` with tag [S]. **No values are fixed here.**

### 3.8 Legacy compatibility (golden test T-MOD-01)
- **Configuration:** K = 1, d = 0, v ≡ 0, state bounds [0, 100], α = 0.12, x0 = 20, controller `legacy_ffp` with Kp = 0.7, the V0.1 setpoint and disturbance profiles.
- `u_init` is irrelevant because d = 0.
- **Mapping to the V0.1 columns:**
  - `response[k] = y_true[k+1]` (for k = N−1, use `x_final`);
  - `command[k] = u_applied[k]`;
  - `target[k] = r[k]`;
  - `disturbance[k] = w[k]`.

## 4. Optional Tier 2 (future work unless Gate G3 passes — ADR-002 amendment, ADR-013)
If G3 passes, the plant follows the same contracts (§3). The table below is a **design only**; no Tier 2 work is scheduled before the finals unless G3 passes.

| Element | Relation | Tag |
|---|---|---|
| Power source | First-order lag to the commanded power, plus a rate limit, bounds and an exogenous fluctuation ξ[k]. A black box — **not** plasma physics. | [S] |
| Conversion | `P_jet = η·P`, with η sampled per episode | [S] |
| Thrust | `F = ṁ·vₑ` and `P_jet = ½·ṁ·vₑ²` ⇒ `F = 2·P_jet/vₑ` | [E] |
| Specific impulse | `Isp = vₑ/g₀`, with g₀ from a cited standard (register C-13, not yet located) | [E] |
| Δv (stretch) | `Δv = vₑ·ln(m₀/m_f)` | [E] |
| Not modelled | Plasma, burn, magnetic nozzle, thermal, neutronics, structure | [F] |

## 5. Typed configuration (ADR-005)
`Parameter{name, dtype (float | int), value | range, distribution (float: fixed, uniform, loguniform; int: fixed, int_uniform), unit or "dimensionless", tag E/S/F, source_id, note, constraints}`. Exemptions for V0.1 constants, test fixtures and decided structural constants: ADR-005 Amendment 1.

**Rules:**
- Every numeric constant comes from a `Parameter` or a typed config (T-PRV-03).
- Tag E requires a `source_id` with status "Verified".
- Configs are frozen dataclasses loaded from TOML and validated at load time.
- **Canonical hash:** SHA-256 of the canonical JSON defined in ADR-011 §4.

## 6. Provenance (ADR-011)
Each run writes `summary.json` and `manifest.json` under `results/<suite>/<split>/<run_id>/`. Dev and test runs retain `episodes.csv`. Tune runs use `candidates.csv` with one row per candidate, its measured episode-call count, and any failures. Schema v3 records and verifies the payload set appropriate to the split.

**Lock fields depend on the split:**
| Split | `protocol_lock` / `protocol_hash` | `gains_lock` / `gains_hash` | `attempt_id` |
|---|---|---|---|
| dev | `null` | `null` | `null` |
| tune | **required** (the committed G2 lock) | **must be `null`** (the gains lock does not exist yet) | `null` |
| test | **required** | **required** (the committed G2b lock) | **required** — an entry in `results/<suite>/test/ATTEMPTS.jsonl` (§7.6) |

Manifest example (values synthetic; test run):
```json
{"schema_version":"3","run_id":"tier1-v1__test__a1b2c3d4","suite_version":"tier1-v1","split":"test",
 "suite_hash":"sha256:…","config_hashes":{"parameters":"…","controllers":"…","experiments":"…"},
 "protocol_lock":"protocol/tier1-v1.prereg.toml","protocol_hash":"sha256:…",
 "gains_lock":"protocol/tier1-v1.gains.toml","gains_hash":"sha256:…",
 "attempt_id":"tier1-v1/test/attempt-1","test_split_identity":{"suite_seed":0,"split_id":"…"},
 "code_commit":"0123abc","code_dirty":false,"episode_inputs_sha256":"sha256:…",
 "blocks":["E-P","E-S","E-A","E-X"],"budget_used":{"B2":0,"C":0,"C_nom":0},
 "python":"3.x.y","platform":"…","packages":{"numpy":"…"},"created_utc":"YYYY-MM-DDTHH:MM:SSZ",
 "payload_sha256":{"episodes.csv":"…","summary.json":"…"}}
```
- `created_utc`, the descriptive `platform` string, and `code_dirty` are excluded from payload reproducibility comparisons. New tune and test manifests also record `verification_environment`. This separate canonical identity governs protected execution and tuning replay (§7.3).
- Results with `code_dirty: true` are never presented.
- Figures come only from `cli figures <run_id>`.

The M3 harness records the suite seed, the initialization rules by family, the controller gains, and bootstrap settings in the manifest. `episodes.csv` records the per-episode input hash and clipping flag. Failed episodes retain their error message and use `failed` in metric columns. Applicable numeric values, `failed`, and `N/A` are distinct. The summary serializes infinite ordered differences as `+inf` or `-inf` and infinite confidence limits as signed `unbounded` strings.

For dev, `code_dirty` reflects tracked changes and non-ignored untracked files when the manifest is built, before publishing that run. For tune and test, `code_dirty: false` reflects the clean-tree check at authorization, before the run writes any outputs or attempt records. Use IAE for the full episode failure totals. Overshoot and settling time remain `N/A` for disturbance families, including failed episodes. Their medians, failure rates, paired counts, and confidence intervals use only applicable observations or pairs.

## 7. Controller evaluation and experimental protocol (ADR-006, ADR-007, ADR-008)
### 7.1 Research question scope (narrowed)
The Tier 1 question is about **tracking performance only**:
- **Primary outcome:** the paired difference in IAE (proposed; U-07) between C and B2.
- **Secondary, descriptive outcomes:** overshoot, settling time, control total variation and saturation fraction. These are **not** used in the decision rule.
- **No "constraint-violation" outcome exists in Tier 1.** The surrogate plant has no physically meaningful constraints, and inventing a constraint envelope would add an unsupported assumption. Constraint violations are a Tier 2-only metric (ADR-008).

### 7.2 Controllers
| ID | Structure | Tuning | Role |
|---|---|---|---|
| **C** | PID (§3.6) | Derivative-free population optimizer (proposed cross-entropy method), over the uncertainty distribution | Candidate |
| **B2** | PID (§3.6) | Grid search | **Primary comparator** |
| B1 | PID (§3.6) | Nominal-model analytic rule (U-05) | Additional reference (0 budget) |
| C_nom | PID (§3.6) | Same optimizer and budget as C, but every tuning episode uses the **nominal** plant parameters | Ablation only (block E-A) |
| legacy_ffp | V0.1 law | none | Sanity reference |
| pid_fixed | PID (§3.6) | Hand-set [S] | Harness check only; never reported |

### 7.3 Fair tuning: schedule, objective and budget accounting (C vs. B2)
- **Tuning batch.** A fixed, ordered list `T` of n_T tune-split episode keys, declared in `configs/controllers/tier1.toml` and hashed at G2. B2 and C both evaluate every candidate gain vector on **exactly the same `T`**, with the same `EpisodeInputs`. C_nom uses the same keys with parameters replaced by the declared nominal values.
- **Objective.** J(g) = mean primary metric over `T`. It is an identical function object for both tuners (T-TUN-05).
- **Search space.** Identical gain bounds for B2 and C.
- **Budget unit.** One *candidate evaluation* = n_T calls to `run_episode`.
  - The budget is **M candidate evaluations**, so M·n_T episodes.
  - B2 uses a grid of exactly M points (its per-gain resolution is declared at G2 so that the product equals M).
  - C uses exactly M candidate evaluations, including its initial population.
  - B1 uses 0.
- **Failed evaluations.** An episode that raises, or produces a non-finite output or metric, still **counts against the budget**. Its candidate gets J = +∞. The same rule applies to both tuners, and the failure is logged in the tuning manifest (T-TUN-06).
- **Selection.** Each tuner returns the candidate with the lowest J on `T`. Ties go to the lexicographically smallest gain vector. **No re-evaluation outside the budget.**
- **Precise tuner rules (ADR-006 Amendment 2, Accepted 2026-11-25).** The following are specified there: the CEM algorithm (A1), the grid construction (A2), the bounds validity with lo_Kp > 0 (A3), the budget unit and its equality check (A4), J (A5), the best-evaluated return (A6), the single frozen `tuning_seed` (A7), the frozen optimizer settings (A8), refusing J = +∞ at G2b (A9), the tuning-run outputs (A10), and the diagnostic-only status of tuning J (A11). B1 (U-05) uses the nominal values shared with C_nom, zero budget and no episode data.
- **B1 nominal validity.** The accepted `ε = τ_nom` rule satisfies `ε > τ/10`. For positive delay, C-05 Table II requires the recommended region `ε/θ > 0.8`, which also satisfies the weaker `ε > θ/2` and `ε > θ/3` guidance. A nominal configuration at or below the threshold is refused before sampling. The zero-delay calculation uses the Table I PI branch, where the delay ratios are inapplicable.
- **Tuning driver and provenance.** The `evaluate --split tune` entry point authorizes through the existing Git guard before sampling the frozen ordered batch. The `[tuning]` table declares `M`, `n_T`, `batch`, `bounds.lower`, `bounds.upper`, `nominal`, `grid`, `cem`, and one `tuning_seed`. C and C_nom each start NumPy's generator with that same seed. Their logged scores can produce different elites and later draws. The manifest records the settings and their hash, source attestations and the citation register hash from the authorized run commit, ordered input hashes, and both budget units. It labels the scores as tuning diagnostics.
- **Payload consistency and provenance.** The writer publishes all artifacts in one rename. The manifest and payloads must still match their original publication commit. Rewriting a candidate score together with the corresponding summary, manifest and lock can preserve hash consistency. Git ancestry establishes the relationships between the reviewed preregistration, code, tune results and gains revisions. Its guarantees depend on which revisions the reviewers trust.
- **Numerical replay.** Deterministic re-execution of frozen code independently of logged objective values. Replay uses the same simulator, objective and optimizer implementations as the original run. After committing a tune run, use `python -m fusionmind.cli verify --replay-tuning <run-directory>`. For a tune run, `verify --summary` also requires this replay. For dev and test runs, it checks internal payload and summary consistency. Replay reconstructs the ordered inputs from the tagged configuration and suite seed, checks their hashes, and re-executes the B2 grid and both seeded CEM trajectories. Recomputed scores drive elite selection and determine the selected gains. The candidate CSV and summary must match the committed canonical bytes exactly, including failure counts and diagnostics. No tolerance is applied.
- **Canonical verification environment.** Use a fresh, trusted CPython 3.11 process, install `requirements-lock.txt`, and use the frozen package source. The engineering fixtures were checked on macOS arm64 with CPython 3.11.18, NumPy 2.4.6 and pandas 3.1.1. Before G2, run `python -m fusionmind.cli verify --environment` on the execution environment. Record the printed identity with the preregistration notes and put its `verification_environment_sha256` in the preregistration lock. Policy `fusionmind-verification-v2` hashes the OS family, release and build identifiers, architecture and reported libc, Python implementation and exact version, exact NumPy and pandas versions, and a digest of NumPy's installed native libraries and enabled SIMD features. It also records the interpreter build: `sys.version`, the build tag and date, the compiler, the SHA-256 of the resolved base interpreter executable, and the SHA-256 of each shared libpython loaded by the process (on macOS from the dyld image list, on Linux from `/proc/self/maps`, on Windows from the module behind `sys.dllhandle`). A statically linked interpreter has no shared runtime entry. Binaries are keyed by file name, so a byte-identical runtime restored in another directory gives the same pin. An interpreter or loaded runtime that cannot be identified is refused. **Migration from v1:** no protected manifest or preregistration lock was created under v1, so v1 has no recorded artifacts. Protected manifests must now carry the v2 policy, and a v1 pin no longer authorizes anything. Recompute the pin with `verify --environment` before G2. The digest excludes absolute install paths. Protected authorization checks this pin before sampling. The environment recorded in a protected manifest must match the pin, and the local package source and versions must also satisfy the frozen code and dependency checks. Existing dev manifests retain their format.
- **Darwin framework identity.** The native process executable lookup distinguishes the running framework app from the shared libraries in the dyld image list. The base launcher retains its `python_executable` name and SHA-256. On Darwin, policy v2 adds `python_process_executable` with the running executable’s name and SHA-256 whenever its digest differs from the base executable’s digest, regardless of its filename. When both resolve to the same file or have identical bytes, the base digest covers both. The framework dylib remains in `python_libraries`. Resolved aliases yield one library entry, and different library digests under one file name are refused. The optional field is included in the canonical digest. Policy v2 and manifest schema v3 retain their version labels, and unaffected layouts retain their existing encoding. Compute Darwin pins with the corrected implementation before G2.
- **Runtime changes.** A changed reported OS or numerical build fails closed, even if package version labels still match. System libraries such as macOS Accelerate can change independently of NumPy. Before G2, preserve a trusted bootable environment or compatible guest image and the exact interpreter and wheels, then confirm that a fresh process in the restored environment prints the same pin. Run tuning, replay and held-out evaluation in that environment. Reproduce the recorded pin if the host is updated. If the registered environment cannot be restored after G2, follow the protocol-version and deviation rules in §7.5–§7.6. The fingerprint does not attest to every system library or arbitrary in-process changes. Exact replay remains mandatory; bit-exactness across platforms or changed builds has not been established.
- **Proposed replacement for Runtime changes.** Repository adoption takes effect when a reviewed PR that explicitly adopts the change and cites the December 8 §1.2 record is merged. Until then, the Runtime changes rule above applies in full. The [December 8 in-person confirmation](RESEARCH_LOG.md#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection) documents the proposal.

  For Tier 1, the canonical environment may be the existing MacBook on its recorded macOS build. Before G2, preserve the exact CPython 3.11 distribution, the complete set of applicable dependency and build-backend wheels, `requirements-lock.txt`, and the source revision. Record SHA-256 hashes for the preserved artifacts. Rebuild the Python environment offline in a fresh directory on that Mac using those artifacts. Require the full `fusionmind-verification-v2` fingerprint to match exactly in a fresh process, including interpreter and native-library identities. With fixed synthetic fixture seeds, require identical ordered input hashes and byte-for-byte tuning candidate logs and summaries across the original and rebuilt environments.

  Preregister the verified fingerprint and use it for tuning, replay, and held-out evaluation. Fixed experiment seeds, preregistration and gains locks, byte-for-byte replay, artifact and ancestry verification, and held-out access and attempt controls remain mandatory. A runtime mismatch blocks protected work before sampling. If the registered runtime cannot be recovered after G2, stop and apply §§7.5–7.6. The demonstration establishes repeatability on the recorded Mac and OS build. Full OS restoration and cross-platform repeatability remain outside the demonstrated scope.

  The [December 7 rehearsal record](RESEARCH_LOG.md#2026-12-07-asiaalmaty--g2-proposal-approvals-and-c-20-attestation-recorded-2026-12-08-transcribed-from-the-team-record) documents this result for the offline rebuild and the synthetic fixtures exercised.

  **Adoption.** The PR from branch `g2/adoption` (prepared 2026-12-10) explicitly adopts this replacement and cites the [December 8 §1.2 record](RESEARCH_LOG.md#2026-12-08-asiaalmaty--in-person-confirmation-and-delivery-selection). It takes effect when that reviewed PR is merged. From then on it replaces the Runtime changes rule above for Tier 1: the canonical environment is the recorded MacBook on its recorded macOS build. Before G2, preserve the CPython 3.11 distribution, the wheels, `requirements-lock.txt` and the source revision, record their SHA-256 hashes, rebuild offline and match the full fingerprint in a fresh process.
- **Gains and held-out guards.** Check the proposed gains lock with `verify --gains-lock <draft.toml>` before tagging. The shared ancestry check requires a matching replay and finite winning objectives before it accepts the lock or authorizes held-out evaluation. After the gains tag exists, CLI replay verifies the run named by that tag without reopening tuning. Replay reads only the registered tune batch, writes no evidence, and counts separately from the optimization budget. The verdict is used once for the current operation and is recomputed on a later invocation. The existing schema-v3 payloads are retained.

### 7.4 Splits and complete experimental schedule
- **Three disjoint splits:** dev, tune and test. The **test split identity** is the pair `(suite_seed, test split_id)`.
- **Scenario roles:** every scenario family in the suite has `role = "primary"` or `"supplementary"` (T-SCN-04). Which families are primary is decided at G2 (U-19).
- **The complete schedule** is declared in `configs/experiments/tier1-v1.toml` and frozen at G2:
| Block | Split | Families | Controllers | Use |
|---|---|---|---|---|
| T-tune | tune | batch `T` | B2, C, C_nom (+ B1 computed) | Produces the gains lock (G2b) |
| **E-P primary** | test | primary only | C, B2, B1, legacy_ffp | **Primary contrast C − B2 (decision rule)**; C − B1 and B2 − B1 descriptive |
| E-S sensitivity | test keys of primary families, with parameter overrides on a pre-registered ordered grid (≥ 2 parameters) | primary | C, B2, B1 | Supplementary, descriptive |
| E-A ablation | test | primary | C vs. C_nom | Supplementary, descriptive |
| E-X stress | test | supplementary only | C, B2, B1, legacy_ffp | Supplementary, descriptive |
- All test blocks run in **one** held-out evaluation attempt (§7.6).
- **Statistics:** as defined normatively in ADR-008 §4–§5:
  - failure accounting;
  - aggregate lower medians, with failures ordered as +∞;
  - successful-episode medians (descriptive);
  - paired Δ (C − B2) over all E-P keys, with ±∞ for discordant failures and 0 for both-failed pairs;
  - lower-median statistic, with a family-stratified paired percentile bootstrap (non-interpolating quantiles);
  - the failure list and discordant-failure table.

  Per-family values are descriptive. Sample sizes, M, n_T, the number of resamples, ε, L_min, the thresholds and the decision rule are fixed at G2 (U-08).

Each paired bootstrap starts a fresh generator with the same recorded per-split seed. Analyses with the same ordered members per stratum reuse the resampling indices, so their intervals are statistically dependent. Eligibility changes, such as N/A omissions or the both-ok filter, can change stratum membership and sizes. The intervals are per contrast and metric.

### 7.5 Configuration mutability and the locks
| File(s) | Before G2 | After G2 | After G2b |
|---|---|---|---|
| `configs/suites/tier1-v1.toml`, `configs/parameters/tier1.toml`, `configs/controllers/tier1.toml` (bounds, M, n_T, `T`, nominal values, PID structure constants; added by ADR-006 Amendment 2 (Accepted 2026-11-25): grid counts, CEM settings P/E/σ₀/σ_min, `tuning_seed`, B1 ε rule (written λ in earlier drafts), `source_id`s), `configs/experiments/tier1-v1.toml` | Editable | **Immutable** (hashed in the prereg lock; T-SCN-03) | Immutable |
| Code of the plant, runner, actuator, controllers, tuners, metrics, stats and evaluator | Editable | **Immutable** (commit recorded in the prereg lock) | Immutable |
| `protocol/tier1-v1.prereg.toml` | Created at G2 | Immutable | Immutable |
| `protocol/tier1-v1.gains.toml` (gains of B1, B2, C, C_nom + tuning `run_id`s and hashes) | — | Created at G2b | Immutable |
| UI code, figure styling, docs, `configs/ui/*` | Editable | Editable | Editable until G4 |
Any change to an immutable item requires a new protocol version (`tier1-v2`) and a deviation entry in the research log.

The preregistration TOML records `suite_version`, `suite_seed`, `test_split_id`, the full `code_commit`, `verification_environment_sha256`, and a `[files]` table mapping frozen configuration paths to SHA-256 hashes of their committed bytes. The gains TOML records the `protocol_hash`, a `[tuning_manifests]` table mapping the joint tuning manifest path to its SHA-256 hash, and `[gains.<controller>]` tables for the four selected gains. CI checks the nearest reachable preregistration tag with `python -m fusionmind.cli verify --frozen`. The protected runtime checks the execution environment against the pin.

Run the draft harness with `python -m fusionmind.cli evaluate --split dev`. To reproduce its summary and verify the payload hashes, run `python -m fusionmind.cli verify --summary <run-directory>`. The draft schedules no executable protected runs and supplies no final G2 or G2b values. The suite loader checks the endpoints of the configured gain range for primary step families, so it can reject possible clipped starts without drawing protected samples.

### 7.6 Canonical experimental workflow (normative; the single source for ADR-007 and IMPLEMENTATION_PLAN)
All steps happen on `main`, via merged PRs. One designated operator (the developer) runs steps 2 and 4; the second teammate reviews each step's PR.

| Step | Action | Run-time guard (enforced by the CLI) | Committed artifacts | Gate |
|---|---|---|---|---|
| 0 | Development and harness checks | dev split only; tune and test refused | dev results (optional) | — |
| 1 | **Protocol freeze** | — | `protocol/tier1-v1.prereg.toml` (hashes of every G2-immutable item, §7.5, plus the code commit), and the pre-registration entry in RESEARCH_LOG; Git tag `tier1-v1-prereg` | G2 |
| 2 | **Controller tuning** (block T-tune) | Clean tree; prereg lock committed; HEAD descends from `tier1-v1-prereg`; all hashes and the environment pin match. Publication revalidates the frozen scope and ordered batch immediately before rename. Tuning closes once the suite's gains tag exists. | `results/tier1-v1/tune/<run_id>/` (manifests: protocol hash set, gains fields `null`) | — |
| 3 | **Gains freeze** | `cli verify --gains-lock <draft.toml>` verifies the committed tuning evidence, including frozen-code numerical replay and finite selected objectives | `protocol/tier1-v1.gains.toml` (gains of B1, B2, C, C_nom and the committed joint tuning manifest hash); tag `tier1-v1-gains` | G2b |
| 4 | **Held-out evaluation** (blocks E-P, E-S, E-A, E-X, in one invocation) | Clean tree; HEAD descends from `tier1-v1-gains`; both locks, the runtime pin and tuning replay must pass. The test `split_id` cannot occur in another protocol. If `results/tier1-v1/test/ATTEMPTS.jsonl` contains an earlier entry, `--rerun --deviation <id>` must name a RESEARCH_LOG deviation entry. After the CLI writes and flushes a `started` record, the sampler can generate only the registered test keys for that attempt. The capability is revoked when sampling ends, including on interruption. A successful run adds a `completed` record with the run ID and payload hashes. | `results/tier1-v1/test/<run_id>/` and `ATTEMPTS.jsonl` | — |
| 5 | **Results commit** | `cli verify --ancestry` (tag and commit order: prereg ⊑ tuning results ⊑ gains ⊑ test results; every manifest references the right locks) and `cli verify --summary` (summary = recomputation from `episodes.csv`) | Results commit; tag `tier1-v1-results`; the verify output stored with the results | — |
| 6 | **Evidence review** | — | Evidence pack generated from the test `run_id`; claims checklist | G4-E |

Here "⊑" means "is an ancestor of".

**Disclosure rules:**
- `ATTEMPTS.jsonl` is committed with the results, **including** when a run was interrupted or failed. Commit it immediately with a deviation entry if no results exist.
- Every attempt other than a single `started` → `completed` pair must appear in the RESEARCH_LOG "Held-out evaluation log" and on the limitations slide. This covers interrupted runs, repeated runs and any later full reproduction run.
- A re-run after an interruption uses the same locks. Inputs are deterministic, so `episode_inputs_sha256` must match the interrupted attempt's value if it was recorded.

**Protocol versions:**
- Changing any G2-immutable item after step 1 means a new version (`tier1-v2`), with its own prereg lock **and a new, previously unused test `split_id`**. The cases already exposed are never reused as held-out data.
- The guard checks current prereg locks and locally available sibling version tags such as `tier1-v2-prereg`. A historical tag supplies evidence through its matching committed lock path and matching `suite_version`, even if the lock was later moved or removed.
- The superseded version's results, if any, stay reported.

**Testing the workflow before real results exist:**
- In M3, the guards and the ancestry checker are tested against fixture git repositories and fixture locks (T-INT-01..05, T-INT-09..12).
- The check on the real repository (T-INT-08) runs at step 5.

**Limitation (stated in materials):**
- These are procedural safeguards with an audit trail, for a two-person team with one operator.
- They prevent *accidental* early access to held-out data and make repeats visible. They do **not** prevent deliberate manual access: the seeds are in the repository and local files can be read.
- There is no technical concurrency control. The single-operator rule covers that.

## 8. Stack and quality (ADR-010, ADR-012 — proposed)
- **Python:** 3.11 (`>=3.11,<3.12`); pip with a fully pinned `requirements-lock.txt` (ADR-010).
- **Dependencies:** numpy, pandas, streamlit (TOML via stdlib `tomllib`). scipy only with a PR justification. **No** ML frameworks or `cma` without a new ADR.
- **Development:** pytest, ruff.
- **CI:** macOS + Windows.
- **Environment:** `requirements-lock.txt` used for CI and the demo laptop; Streamlit telemetry disabled.

## 9. Research integrity and claims policy (ADR-003, ADR-004)
### 9.1 Branding rule
The registered title is a **name for the research direction**, not a description of results.
- Wherever the title appears (README, app header, slides, abstract, poster, video), it must be accompanied by:
  1. the subtitle *"A reduced-order, fusion-propulsion-inspired control and optimization study."*; and
  2. a status line stating what is **implemented now**, e.g. "Research prototype · no fusion or plasma simulation · optimization-based tuning: [implemented and evaluated | not yet implemented]".
- Logos, icons, imagery or names must not suggest a real vehicle, reactor, flight hardware, or an affiliation with any agency or laboratory. The V0.1 🛰️ page icon is to be replaced in M6.
- **Title exemption:** the exact registered title string is **exempt** from empirical-claim checks and forbidden-term scans (T-UI-04, TEST_PLAN §8), **provided** the subtitle and the status line appear in the same view, slide or page. The title is a registered name, not a claim. All other text is checked in full.

### 9.2 Allowed and forbidden statements
| May state (only when implemented, tested and evaluated) | Must not state or imply |
|---|---|
| "A reduced-order, fusion-propulsion-inspired control and optimization study." | "We simulated fusion plasma / a fusion reactor / a fusion engine." "Fusion engine simulator." |
| "Controller gains were tuned by derivative-free, population-based optimization and compared with equal-budget grid search." | "AI-powered", "AI controller", "machine learning", "neural network", "the AI learns" (ADR-004). |
| "In this project, the title's 'AI-driven optimization' refers to derivative-free optimization-based controller tuning (ADR-004)." — only once C is implemented and evaluated; before that: "planned". | Any present-tense AI claim before C exists, or any implication that the AI was validated on a fusion system. |
| Tracking-performance results (primary: C vs. B2) with CIs, protocol, failure cases, and null or negative findings. | "Validated", "realistic", "flight-ready", "breakthrough", "first", or any performance number for a propulsion system. |
| "AI control of fusion plasmas is an active research area [verified citation]." | "Our method could control a real fusion device." |
| Only if G3 passed **and** M7 (including its own held-out evaluation and claims review) completed before G4: "In an optional reduced-order extension, thrust and Isp are computed with established relations from **assumed** power-source inputs; the power source is a black box, not fusion physics." | Tier 2 numbers presented as predictions or as fusion-engine performance; any Tier 2 result claim if G3 did not pass or M7 was incomplete. Without M7, at most: "a Tier 2 extension is designed but not implemented". |

**Result statements** use the technical name ("optimization-based tuning"), never "AI". Every use of "AI", "intelligent" or "optimization" in materials must point to a module, a test ID and a `run_id`, or be marked "planned".

## 10. Folder ownership
- `app.py` — interface.
- `src/fusionmind/` — models, controllers, tuning, evaluation.
- `configs/` — versioned parameters and suites.
- `protocol/` — pre-registration and gains locks; append-only after commit.
- `results/` — committed evidence.
- `tests/` — automated tests.
- `docs/` — decisions, methods, logs.
