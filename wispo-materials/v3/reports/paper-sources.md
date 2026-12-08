# Sources of the paper

This file gives the facts behind the paper `_tools/templates/Paper.md` (built into `paper/FusionMind-paper.md`). Each section of the paper names its facts in a comment line `<!-- sources: P.. -->`.
Nothing was read from `results/tier1-v1/test` or `results/tier1-v1/tune`. No tuning run and no test run was started for this file.
The three working trees (`jury`, `openbench`, `explore`) hold new code that is not committed and not reviewed by a person. Their line numbers can move until the owner commits them.

How to read a line: `where: file:line` — “words copied from that line”. A range `file:first-last` joins those lines with spaces.
The quotes are checked by a script: `_tools/check_sources_v3.py` opens each file, reads the line and looks for the quoted words.
Claims about the cited literature (Section 2 and the sentences with [n]) rest on the reference list, not on this file.

Where the files are:

| Label | Place |
|---|---|
| `main` | branch `origin/main` of `C:\Projects\FusionMind` (commit `6de9fde`), read with `git show` |
| `package` | `C:\Projects\FusionMind-sanzhar-package\FusionMind-WISPO-G4-I-2026-12-07\` |
| `kit` | the folder above this one (version 1) |
| `v3` | the folder of version 3 (`C:\Projects\FusionMind-presentation\v3\`) |
| `jury` | working tree `C:\Projects\FusionMind-wt\feature\jury-mode` (not committed; not cited in this file) |
| `openbench` | working tree `C:\Projects\FusionMind-wt\feature\open-benchmark` (not committed) |
| `explore` | working tree `C:\Projects\FusionMind-wt\feature\exploratory-tuners` (not committed) |

## Facts

### P01 · Title, subtitle, contribution line and status line
Used in: title block; 1 (the title names a direction).
- `main: README.md:3` — “FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration”
- `main: README.md:8` — “The registered title names the research direction.”
- `main: docs/TRD.md:384` — “not a description of results”
- `main: docs/TRD.md:386` — “A reduced-order, fusion-propulsion-inspired control and optimization study.”
- `main: docs/TRD.md:387` — “a status line stating what is **implemented now**”
- `main: docs/TRD.md:389` — “the subtitle and the status line appear in the same view, slide or page”
- Contribution line: `v3: REFRAME.md:7` — “A fair, checkable comparison of two ways to tune a controller, built to catch cherry-picked results and edited files.”
- Status line before a result: `v3: _tools/kit.py:48` — “Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending”; `package: 01-Jury-materials/Poster-text.md:5` — “controller tuners implemented · experiments pending”
- Status line with a result: `v3: _tools/kit.py:52` — “controller tuners implemented and evaluated on unseen cases”
- The tuners exist: `package: 03-Team-review/retained-records/2026-12-07-prior-engineering-report.txt:10` — “M4 tuners merged in PR #5 with PR #6 hardening”
- The status line of the README on `main` is older: `main: README.md:6` — “optimization-based tuning: **not yet implemented**”; `package: 03-Team-review/retained-records/2026-12-07-prior-engineering-report.txt:12` — “README and older status descriptions predate implemented M2–M4 code.”
- Status: the contribution line is proposed (V01); the science owner's yes is still awaited.

### P02 · Authors, team code and roles
Used in: title block (authors, affiliation); Author contributions.
- `v3: _tools/briefs/paper.md:63-64` — “authors "Sanzhar Kuralbay, Yelzhan Turatbek, [name], [name]"; "[school, city], Kazakhstan"; "WISPO 2026 · team KAZ-WISPO-2026-0001"”
- `v3: _tools/deck_v1_lib.py:32` — “TEAM_CODE = "KAZ-WISPO-2026-0001"”
- `v3: _tools/deck_v1_lib.py:33` — “COUNTRY = "Kazakhstan"”
- `v3: _tools/deck_v1_lib.py:36` — “("Sanzhar Kuralbay", "model, searches, test rules"),”
- `v3: _tools/deck_v1_lib.py:37` — “("Yelzhan Turatbek", "dashboard, visual design"),”
- `v3: _tools/deck_v1_lib.py:38` — “("[name]", "[role]"),”
- `main: README.md:5` — “WISPO Bali Finals, December 2026”
- Limit: the roles, the other two names and the school are set in the kit, not in a record of the project. “Kazakhstan” is read from the letters KAZ of the team code (F31). The team confirms the list, as the paper says.

### P03 · The one sentence about “AI-driven optimization”
Used in: 1 (second paragraph).
- `main: docs/TRD.md:396` — “In this project, the title's 'AI-driven optimization' refers to derivative-free optimization-based controller tuning (ADR-004).”
- `main: docs/TRD.md:396` — “only once C is implemented and evaluated; before that: "planned".”
- `main: docs/TRD.md:401` — “use the technical name ("optimization-based tuning"), never "AI".”
- `main: docs/TRD.md:401` — “or be marked "planned".”
- `main: docs/ADR-004.md:8` — “One explanatory sentence only, and only after C is evaluated”
- The paper says the sentence once and adds “Its evaluation is planned and has not been run.”: the “planned” mark of TRD line 396. ADR-004 line 8 (status: proposed) allows the sentence only after the evaluation; the science owner decides (see `REFRAME.md`, section 5, point 3).

### P04 · Nothing physical is simulated; one equation without units
Used in: abstract; 1; 3.1; 6 (the model); 8.
- `main: README.md:23` — “This project does **not** simulate fusion plasma, a fusion reactor or a fusion engine.”
- `main: README.md:23` — “Nothing here has been validated against any real device.”
- `main: docs/TRD.md:199` — “Tier 1 surrogate plant (all [S] — abstract, dimensionless)”
- `main: docs/TRD.md:224` — “Plasma, burn, magnetic nozzle, thermal, neutronics, structure”
- `main: docs/ADR-008.md:9` — “Tier 1 quantities are dimensionless; time is in steps.”
- `package: 01-Jury-materials/Manuscript.md:37` — “Physical plasma, nozzle, thrust, hardware and energy modeling remain outside Tier 1.”
- A forbidden statement the paper does not make: `main: docs/TRD.md:398` — “"Our method could control a real fusion device."”

### P05 · Four unfair ways to win, and the answer to each
Used in: abstract; 1 (the numbered list); Table 1; Figure 3; 8.
- `v3: _tools/briefs/paper.md:67-68` — “more tries (equal budget, enforced in code)”
- `v3: _tools/briefs/paper.md:68-69` — “a test seen before (separate unseen cases, used once; a procedure with an audit trail, not a lock)”
- `v3: _tools/briefs/paper.md:69` — “the best of many runs (one registered final run, every attempt logged)”
- `v3: _tools/briefs/paper.md:69-70` — “an edited result file (fingerprints and a recomputation check)”
- More tries, in the project's documents: `main: docs/ADR-006.md:30` — “unequal budgets confound the method with the compute spent”
- A test seen before: `main: docs/ADR-006.md:134` — “Tuning J values are **diagnostics**”; `main: docs/ADR-007.md:35` — “Held-out results never feed back into any parameter, gain or configuration.”
- The best of many runs: `main: docs/ADR-006.md:114` — “No restarts, no runs with several seeds, no choosing between seeds.”; `main: docs/TRD.md:358` — “This covers interrupted runs, repeated runs and any later full reproduction run.”
- An edited result file: `main: docs/TRD.md:296` — “Rewriting a candidate score together with the corresponding summary, manifest and lock can preserve hash consistency.”
- The answers themselves: P11 and P12 (equal budget), P16 and P18 (unseen cases, used once; one final run and its journal), P20 (file check). The same list is V02 of `SOURCES-v3.md`.

### P06 · The model equation
Used in: 3.1, equation (1).
- `main: docs/TRD.md:200` — “x[k+1] = x[k] + α·(K·u_eff[k] − x[k]) + w[k]”
- `main: docs/TRD.md:201` — “Validation: `0 < α ≤ 1`, `K > 0`, delay `d` an integer ≥ 0”
- `main: src/fusionmind/plants/surrogate.py:9` — “return x + alpha * (K * u_eff - x) + w”
- What α does: `main: configs/parameters/tier1.toml:10` — “Fraction of the state-to-equilibrium difference applied per step.”
- w is the disturbance: `main: docs/ADR-008.md:7` — “w[k] = disturbance”
- `main: docs/TRD.md:55` — “The dimensionless Tier 1 surrogate requires dt = 1 and the unit is "step".”

### P07 · Limit, delay and measurement noise; each case fixed before the run
Used in: 3.1, equation (2); Figure 1.
- `main: docs/TRD.md:134` — “u_applied[k] = clip(u_cmd[k], u_min, u_max)”
- `main: docs/TRD.md:135` — “where d ≥ 0 is an integer number of steps sampled per episode”
- `main: docs/TRD.md:146` — “y_meas[k] = y_true[k] + v[k]”
- The controller gets the measurement: `main: docs/TRD.md:147` — “u_cmd[k] = controller.act(k, r[k], y_meas[k])”
- `main: docs/TRD.md:64` — “Before an episode starts, its scenario builds an immutable `EpisodeInputs` object”
- `main: docs/TRD.md:64` — “The controller plays no part in sampling.”
- `main: docs/TRD.md:70` — “α, K, d, bounds … sampled once”
- `main: docs/ADR-011.md:23` — “the raw little-endian bytes of `setpoint`, `disturbance` and `meas_noise`”
- `main: docs/TRD.md:87` — “Disturbances are **exogenous**: they may depend on k and on the episode streams, never on the state or the command.”

### P08 · The controller
Used in: 1 (what a controller is); 3.2, equation (3); Figure 1.
- `main: docs/TRD.md:158` — “identical for every compared PID controller”
- `main: docs/TRD.md:159` — “Parallel-form gains `Kp, Ki, Kd ≥ 0`”
- `main: docs/TRD.md:167` — “e = r − y”
- `main: docs/TRD.md:171` — “u_cmd = Kp·e + I + D”
- `main: docs/TRD.md:169` — “derivative on measurement, filtered”
- `main: docs/TRD.md:169` — “b = Kd/(Tf + dt)”
- `main: docs/TRD.md:177` — “I ← I + dt·Ki·e”
- `main: docs/TRD.md:177` — “back-calculation”
- `main: docs/TRD.md:149` — “anti-windup update”
- `main: docs/TRD.md:181` — “fixed rules, never tuned”
- `main: docs/TRD.md:184` — “with **N = 10**”
- One try is one triple of gains: `main: docs/ADR-006.md:74` — “Map each gain vector g = (Kp, Ki, Kd) to the unit cube”; `main: docs/ADR-006.md:78` — “Each one costs one candidate evaluation (A4).”

### P09 · The score of a run
Used in: 3.3, equation (4).
- `main: docs/ADR-008.md:27` — “dt · Σ_{k=0}^{N−1} \|r[k] − y[k]\| (full horizon)”
- `main: docs/ADR-008.md:7` — “y[k] = `y_true[k]` (**never** the noisy measurement)”
- `main: src/fusionmind/metrics.py:59` — “y, u = trace.y_true, trace.u_applied”
- `main: src/fusionmind/metrics.py:66` — “iae = float(inputs.dt * np.abs(r - y).sum())”
- `main: src/fusionmind/plants/surrogate.py:16` — “Tier 1 surrogate requires dt = 1”
- `main: docs/ADR-008.md:10` — “**Every metric is minimized** (lower is better).”
- `main: docs/ADR-008.md:38` — “An evaluation episode is **failed** if `run_episode` raises an error”
- `main: docs/ADR-008.md:38` — “or if any recorded y, u_cmd, u or `x_final` is non-finite.”
- `main: docs/ADR-008.md:40` — “**Failed episodes are never dropped.**”
- Status: `main: docs/ADR-008.md:27` — “**Proposed primary** (confirmation pending at G2, U-07)”

### P10 · The tuning score J, failed tries and the returned try
Used in: 3.4; 3.5.
- `main: docs/ADR-006.md:103` — “arithmetic mean of the primary metric over the n_T episodes of `T`, in declared order”
- `main: src/fusionmind/tuning/common.py:147` — “Reuse an ordered batch of immutable inputs for every candidate.”
- `main: src/fusionmind/tuning/common.py:254` — “values.append(metrics.iae)”
- `main: src/fusionmind/tuning/common.py:263` — “score = fmean(values)”
- `main: docs/TRD.md:291` — “Its candidate gets J = +∞.”
- `main: src/fusionmind/tuning/common.py:260` — “score = inf”
- `main: docs/ADR-006.md:109` — “Each tuner returns the **best candidate it actually evaluated**: lowest J”
- `main: docs/TRD.md:125` — “# J (+inf on any failure), episodes run, failures” (the search gets back a score, not a slope)
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:10` — “mean IAE is the shared tuning objective”

### P11 · The budget is counted in tries and is the same for both searches
Used in: 2 (equal budgets: the rule taken); 3.5; Table 1.
- `main: docs/TRD.md:122` — “The budget unit is the candidate evaluation, not the episode.”
- `main: docs/TRD.md:286` — “One *candidate evaluation* = n_T calls to `run_episode`.”
- `main: docs/TRD.md:287` — “The budget is **M candidate evaluations**”
- `main: docs/TRD.md:283` — “B2 and C both evaluate every candidate gain vector on **exactly the same `T`**”
- `main: docs/TRD.md:285` — “Identical gain bounds for B2 and C.”
- `main: docs/TRD.md:284` — “It is an identical function object for both tuners”
- `main: docs/ADR-006.md:97` — “B2, C and C_nom each use **exactly M**”
- `main: docs/TRD.md:291` — “still **counts against the budget**”
- `main: docs/TRD.md:292` — “**No re-evaluation outside the budget.**”
- `main: docs/ADR-006.md:5` — “compares two tuners with the **same** budget, search space and objective”
- What the equal budget does not show (Table 1): `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:35` — “These choices give no convergence guarantee.”; `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:14` — “Bounds permit candidate construction; their adequacy and closed-loop behavior remain empirical questions.”

### P12 · The budget is enforced in code
Used in: abstract (“enforced in code”); 1; 3.5; Table 1.
- `main: src/fusionmind/tuning/common.py:357` — “Enforce the candidate cap and select from the recorded evaluations.”
- `main: src/fusionmind/tuning/common.py:383` — “raise ConfigError("candidate budget exhausted")”
- `main: src/fusionmind/tuning/common.py:415` — “raise ConfigError("candidate budget was not fully used")”
- `main: src/fusionmind/tuning/common.py:416` — “selected = min(self._records, key=lambda record: record.rank)”
- Both searches use it: `main: src/fusionmind/tuning/grid.py:63` — “budget = CandidateBudget(self.name, objective, budget_candidates)”; `main: src/fusionmind/tuning/cem.py:76` — “budget = CandidateBudget(name, objective, budget_candidates)”
- Tests: `main: tests/test_preliminary_tuning.py:233` — “def test_shared_budget_tie_rule_and_budget_overrun_guard(dev_batch):”; `main: tests/test_preliminary_tuning.py:236` — “match="not fully used"”; `main: tests/test_preliminary_tuning.py:240` — “match="exhausted"”
- A failed try counts: `main: tests/test_preliminary_tuning.py:169` — “def test_b2_counts_raising_and_nonfinite_episodes_without_short_circuit(”; `main: tests/test_m4_source_tuners.py:146` — “def test_t_tun_01_05_06_b2_and_c_share_budget_runner_and_order(”

### P13 · Grid search
Used in: 1; 3.4 (grid search); Table 5.
- `main: docs/ADR-006.md:85` — “= **M exactly**. The config is refused otherwise.”
- `main: docs/ADR-006.md:86` — “Points are **linearly spaced, including both bounds**”
- `main: docs/ADR-006.md:87` — “B2 has no random element.”
- `main: src/fusionmind/tuning/grid.py:44` — “the product of grid axis counts must equal the candidate budget”
- `main: src/fusionmind/tuning/grid.py:61` — “B2 consumes no random seed.”
- `main: tests/test_preliminary_tuning.py:67` — “def test_t_tun_09_grid_is_linear_inclusive_and_lexicographic():”

### P14 · Cross-entropy search
Used in: 1; 2 (the cross-entropy method); 3.4 (cross-entropy search); Table 5.
- General scheme: `main: docs/ADR-006.md:57` — “sample candidates from a parametric density, keep an elite subset ranked by the objective, and re-estimate the density's parameters from the elites”
- `main: docs/ADR-006.md:57` — “This is source-checked in C-18 (de Boer et al., 2005)”
- `main: docs/ADR-006.md:74` — “Map each gain vector g = (Kp, Ki, Kd) to the unit cube”
- `main: docs/ADR-006.md:75` — “independent Gaussians per coordinate, mean μ = (0.5, 0.5, 0.5)”
- `main: docs/ADR-006.md:76` — “Population P per iteration, elite count E with 2 ≤ E < P, and exactly G = M/P iterations.”
- `main: docs/ADR-006.md:77` — “**clips** z to [0, 1]”
- `main: docs/ADR-006.md:79` — “Rank the iteration's candidates by (J, Kp, Ki, Kd) ascending.”
- `main: docs/ADR-006.md:80` — “μ ← mean of the elite z”
- `main: docs/ADR-006.md:80` — “No smoothing step, no early stopping and no restarts.”
- `main: docs/ADR-006.md:114` — “No restarts, no runs with several seeds, no choosing between seeds.”
- Code: `main: src/fusionmind/tuning/cem.py:119` — “rng = np.random.default_rng(seed)”; `main: src/fusionmind/tuning/cem.py:123` — “mu = np.full(3, 0.5)”; `main: src/fusionmind/tuning/cem.py:126` — “innovations = rng.standard_normal((self.population_size, 3))”; `main: src/fusionmind/tuning/cem.py:128` — “unit = np.clip(mu + sigma * innovations, 0, 1)”; `main: src/fusionmind/tuning/cem.py:140` — “mu = elite.mean(axis=0)”; `main: src/fusionmind/tuning/cem.py:141` — “sigma = np.maximum(elite.std(axis=0, ddof=0), self.sigma_min)”
- The project's own choices, not the tutorial's: `main: docs/ADR-006.md:53` — “[S] marks a FusionMind engineering choice.”; `main: docs/ADR-006.md:65` — “Independent Gaussian family per coordinate | [S]. Not stated in C-18”; `main: docs/ADR-006.md:68` — “Fixed G = M/P iterations instead of the quantile-based stopping rule (34) | [S]: keeps the budget exact”; `main: docs/ADR-006.md:69` — “clipping to the bounds, σ floor σ_min, ranking ties by gains | [S]”

### P15 · Limits of the method; no claim that cross-entropy search wins; the supporting rule
Used in: 2 (PID tuning rules; the cross-entropy method; equal budgets; fixing the analysis in advance); 3.4.
- `main: docs/ADR-006.md:82` — “there is no guarantee that the method will not get trapped in a local minimum. Its convergence results are asymptotic only”
- `main: docs/ADR-006.md:82` — “**No claim is made that C will outperform B2.** A null or negative result is valid (BRD §6).”
- `main: docs/ADR-006.md:174` — “**No superiority claim.**”
- `main: docs/citations.toml:385` — “it does not state a Gaussian/normal update for continuous problems”
- The supporting rule, which needs no search: `main: docs/ADR-006.md:141` — “The IMC-PID rule for a first-order-plus-dead-time (FOPDT) model, from C-05 (Rivera, Morari & Skogestad, 1986).”; `main: docs/ADR-006.md:148` — “**Zero** candidate evaluations.”; `main: docs/ADR-006.md:149` — “A supporting reference only.”
- The rule taken from the equal-budget studies: `main: docs/ADR-006.md:5` — “compares two tuners with the **same** budget, search space and objective”
- The plan is fixed inside the repository: `main: docs/TRD.md:347` — “and the pre-registration entry in RESEARCH_LOG”; `main: docs/ADR-007.md:5` — “The essential safeguards can be kept with a plain Git workflow.”

### P16 · Three sets of cases that do not overlap; paired cases
Used in: 3.1; 3.6; 4.1.
- `main: docs/TRD.md:304` — “**Three disjoint splits:** dev, tune and test.”
- `main: docs/ADR-007.md:8` — “dev, tune and test, pairwise disjoint”
- `main: docs/ADR-011.md:6` — “**dev = 0, tune = 1, test = 2**”
- Practice cases for development: `main: docs/TRD.md:346` — “dev split only; tune and test refused”; `main: docs/ADR-007.md:33` — “experimentation on the dev split is **unlimited**, but its results are **never confirmatory evidence**”
- Tuning cases for the searches: `main: docs/ADR-007.md:34` — “Tuning uses only the tune split, after G2.”
- Unseen cases for the final test: `main: docs/ADR-006.md:134` — “The only confirmatory evidence is the single held-out evaluation, block E-P.”
- What one case holds: `main: docs/ADR-011.md:11` — “params, disturbance, noise = (numpy.random.default_rng(c) for c in ss.spawn(3))”
- Families: `main: docs/ADR-008.md:14` — “Every scenario family declares a **response type** in the suite file”
- Paired cases: `main: docs/ADR-008.md:52` — “(C vs. B2, the same key for both)”; `package: 01-Jury-materials/Manuscript.md:25` — “The reserved stage evaluates controllers on paired cases with the same plant, disturbance and noise inputs.”

### P17 · The order of work
Used in: 3.6; Figure 3; 8 (the next steps).
- `main: docs/TRD.md:347` — “**Protocol freeze**”
- `main: docs/TRD.md:347` — “(hashes of every G2-immutable item, §7.5, plus the code commit)”
- `main: docs/ADR-007.md:23` — “G2 freezes the suite, the parameters, all controller and tuning configurations”
- Signed by the team: `main: docs/IMPLEMENTATION_PLAN.md:26` — “§1.1 approvals for G2 | Both”
- `main: docs/TRD.md:348` — “**Controller tuning** (block T-tune)”
- `main: docs/TRD.md:349` — “**Gains freeze**”
- `main: docs/TRD.md:349` — “(gains of B1, B2, C, C_nom and the committed joint tuning manifest hash)”
- `main: docs/TRD.md:350` — “**Held-out evaluation** (blocks E-P, E-S, E-A, E-X, in one invocation)”
- `main: docs/TRD.md:351` — “**Results commit**”
- `main: docs/TRD.md:351` — “the verify output stored with the results”
- `main: docs/TRD.md:342` — “One designated operator (the developer) runs steps 2 and 4; the second teammate reviews each step's PR.”
- `main: docs/ADR-007.md:27` — “the developer runs tuning and held-out evaluation; the teammate reviews”

### P18 · One final test; the journal; repeats
Used in: 3.6; Table 1; 5.1 (the state “unclear”).
- `main: docs/TRD.md:314` — “All test blocks run in **one** held-out evaluation attempt (§7.6).”
- `main: docs/ADR-007.md:21` — “every held-out attempt is appended to `ATTEMPTS.jsonl` before any test input is generated”
- `main: docs/TRD.md:350` — “the sampler can generate only the registered test keys for that attempt”
- `main: docs/TRD.md:350` — “`--rerun --deviation <id>` must name a RESEARCH_LOG deviation entry”
- `main: docs/TRD.md:357` — “`ATTEMPTS.jsonl` is committed with the results, **including** when a run was interrupted or failed.”
- `main: docs/TRD.md:358` — “This covers interrupted runs, repeated runs and any later full reproduction run.”
- `main: docs/TRD.md:362` — “The cases already exposed are never reused as held-out data.”
- `main: docs/ADR-007.md:32` — “A failure is never a reason to re-run the held-out split.”

### P19 · The safeguards are a procedure, not a lock
Used in: abstract; 1; 3.6; Table 1; 6 (the safeguards).
- `main: docs/TRD.md:371` — “These are procedural safeguards with an audit trail, for a two-person team with one operator.”
- `main: docs/TRD.md:372` — “They prevent *accidental* early access to held-out data and make repeats visible.”
- `main: docs/TRD.md:372` — “They do **not** prevent deliberate manual access: the seeds are in the repository and local files can be read.”
- `main: docs/TRD.md:373` — “There is no technical concurrency control.”
- `main: docs/ADR-007.md:28` — “They do not prevent deliberate manual access.”
- `package: 01-Jury-materials/Manuscript.md:37` — “A person with file and seed access could still bypass those safeguards”

### P20 · The file check
Used in: abstract; 1; 3.7; Table 1; 5.3.
- `main: docs/TRD.md:236` — “Each run writes `summary.json` and `manifest.json`”
- `main: docs/TRD.md:236` — “Dev and test runs retain `episodes.csv`.”
- `main: docs/TRD.md:255` — “"payload_sha256":{"episodes.csv"”
- `main: docs/ADR-011.md:35` — “payload hashes;”
- `main: docs/TRD.md:339` — “To reproduce its summary and verify the payload hashes, run `python -m fusionmind.cli verify --summary <run-directory>`.”
- `main: docs/TRD.md:351` — “`cli verify --summary` (summary = recomputation from `episodes.csv`)”
- `main: src/fusionmind/provenance.py:166` — “raise ProtocolError(f"payload hash mismatch: {name}")”
- `main: src/fusionmind/cli.py:119` — “raise ProtocolError("summary does not match episodes.csv")”
- `main: src/fusionmind/cli.py:122` — “parser.exit(2, f"{exc}\n")”
- Limit: a tuning run keeps a file with one row per try instead of the per-case file, and its check also re-runs the tuning: `main: docs/TRD.md:236` — “Tune runs use `candidates.csv` with one row per candidate”; `main: docs/TRD.md:297` — “For a tune run, `verify --summary` also requires this replay.”

### P21 · What the file check does not do
Used in: 3.7; Table 1; 6 (the file check and the repeats).
- `main: docs/TRD.md:296` — “Rewriting a candidate score together with the corresponding summary, manifest and lock can preserve hash consistency.”
- `main: docs/TRD.md:296` — “Git ancestry establishes the relationships between the reviewed preregistration, code, tune results and gains revisions.”
- `main: docs/TRD.md:296` — “Its guarantees depend on which revisions the reviewers trust.”
- `package: 03-Team-review/Engineering-evidence.md:16` — “The demonstration tests byte-level detection relative to a trusted manifest.”
- `package: 01-Jury-materials/Manuscript.md:31` — “Reviewed Git history and frozen-code replay provide additional controls.”
- The journal must be kept: `main: docs/TRD.md:357` — “`ATTEMPTS.jsonl` is committed with the results”

### P22 · The paired difference and the lower median
Used in: 4.2; Table 3 (“failed alone”); Table 4.
- `main: docs/ADR-008.md:11` — “Δ = m(C) − m(B2). Negative favours C.”
- `main: docs/ADR-008.md:56` — “| failed | ok | +∞ |”
- `main: docs/ADR-008.md:57` — “| ok | failed | −∞ |”
- `main: docs/ADR-008.md:58` — “**0** (a tie, counted as a "both-failed" pair)”
- `main: docs/TRD.md:319` — “with ±∞ for discordant failures and 0 for both-failed pairs”
- A case where both fail counts as a failure for both: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:22` — “C has c+j total failures, B2 has b+j.”
- `main: docs/ADR-008.md:48` — “the **lower median** (the order statistic at sorted index ⌈n/2⌉ − 1)”
- `main: docs/ADR-008.md:48` — “Only ordering is used; no arithmetic is done on ±∞.”
- `main: docs/ADR-008.md:60` — “**Statistic:** the lower median of Δ over all keys in E.”
- `main: src/fusionmind/stats.py:11` — “return ordered[(len(ordered) - 1) // 2] if ordered else None”
- Index ⌈n/2⌉ − 1 counted from 0 is position ⌈n/2⌉ counted from 1, as the paper says.

### P23 · The bootstrap interval
Used in: 4.2; Table 2; Table 4.
- `main: docs/ADR-008.md:61` — “**Uncertainty:** a paired percentile bootstrap.”
- `main: docs/ADR-008.md:62` — “drawn with replacement, **stratified by primary family**, from a recorded seed”
- `main: docs/ADR-008.md:63` — “each replicate is the lower median of Δ”
- `main: docs/ADR-008.md:64` — “the 95% CI is the empirical 2.5% and 97.5% quantiles of the replicates, using the **inverted-CDF (non-interpolating)** method”
- `main: docs/ADR-008.md:65` — “an endpoint may be ±∞ and is then reported as "unbounded".”
- `main: docs/ADR-008.md:66` — “**Always reported alongside:**”
- `main: docs/ADR-008.md:67` — “the discordant-failure table (C-only failed, B2-only failed, both failed)”
- `main: docs/TRD.md:320` — “family-stratified paired percentile bootstrap (non-interpolating quantiles)”
- `main: src/fusionmind/stats.py:16` — “return ordered[max(0, ceil(len(ordered) * q) - 1)]”
- `main: src/fusionmind/stats.py:36` — “for q in (0.025, 0.975)”

### P24 · The planned design values (Table 2)
Used in: 4.1 and Table 2; 4.3; Table 4.
- The proposal and its status: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:2` — “Recovered December 2 proposal”; `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:3` — “Draft. No scientific approval, source attestation, protocol freeze or schedule amendment is recorded here.”
- Budget, grid and cross-entropy settings: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:12` — “M=1,000 each for B2, C and C_nom. Grid 10×10×10. CEM P=50, E=5, derived 20 generations, normalized sigma0=0.25 and sigma_min=0.02.” (“normalized” means in the unit cube of the gain ranges, P14)
- One seed for cross-entropy search: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:12` — “Both CEM trajectories start from seed 20261201; B2 deterministic.”
- Tuning cases: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:13` — “samples.tune=32, n_T=32”; `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:13` — “32,000 episode calls per optimizer”
- Gain bounds: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:14` — “Kp [0.05,2.5], Ki [0.0,0.6], Kd [0.0,2.0]”
- Unseen cases: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:11` — “400 test cases per family”
- Bootstrap: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:16` — “9,999 paired bootstrap replicates, seed 20261203, 95% percentile interval”
- Margin and failure cap: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:16` — “Practical margin 0.5 IAE; inclusive 5% observed E-P cap per primary controller C and B2.”
- The values are fixed only when the rules are signed: `main: docs/TRD.md:323` — “Sample sizes, M, n_T, the number of resamples, ε, L_min, the thresholds and the decision rule are fixed at G2 (U-08).”
- The repository holds no gain bounds yet: `main: configs/controllers/tier1.toml:10` — “Nominal inputs and optimizer settings await G2.”; `explore: src/fusionmind_exploratory/illustrate.py:42` — “The project has not fixed its gain bounds.”

### P25 · The outcome rule (Table 3)
Used in: 4.3 and Table 3; Figure 4; 5.1.
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:21` — “Exact outcome rule · December 2 refined proposal · test in listed order”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:22` — “Set c = C-only failures, b = B2-only failures, j = both-failed pairs.”
- Step 1: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:24` — “If c+j > 20 or b+j > 20 of 400, report inconclusive for tracking”; `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:24` — “Exactly 20 passes.”
- Step 2: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:25` — “a missing or unbounded L or U is inconclusive”
- Step 3: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:26` — “If U < −0.5 and c ≤ b, C is practically superior.”
- Step 4: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:27` — “If L > +0.5 and b ≤ c, B2 is practically superior.”
- Step 5: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:28` — “If L > −0.5 and U < +0.5, practical equivalence in tracking under the proposed rule.”
- Step 6: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:29` — “Otherwise inconclusive. This includes either endpoint exactly on a margin”
- The kit applies the same steps: `v3: _tools/kit.py:162-163` — “Source: the rule proposal of 2 December 2026, package file 05-G2-team-only/Recovered-approval-and-C20-attestation.txt, lines 21-32.”
- Four outcomes: `v3: _tools/kit.py:30` — “OUTCOMES = ("ce-better", "grid-better", "no-difference", "unclear")”
- Words of the paper (as V05): “Lower tracking error with …” for “practically superior”, `v3: _tools/kit.py:36` — “"no-difference": "No practical difference",” for “practical equivalence in tracking”, `v3: _tools/kit.py:37` — “"unclear": "Unclear",” for “inconclusive”.

### P26 · The margin, the power and the coverage
Used in: 4.1; 4.3; 6 (the statistics).
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:16` — “No demonstrated power or coverage for this design.”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:35` — “At dt=1 a 0.5 IAE margin has the scale of half a normalized error unit sustained for one step.”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:35` — “Humans should record why that margin and 20 observed failures per controller are appropriate for this surrogate”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:59` — “practical margin and decision rules are project-specific”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:59` — “The paper does not establish exact confidence interval coverage for this design.”
- No file derives the value 0.5. The paper calls the margin “a project-specific choice” and says that the proposal asks the team to record why it is appropriate; both rest on the lines 35 and 59 above.

### P27 · Two families of cases; illustrative values
Used in: 4.1; 6 (the model).
- `main: configs/suites/tier1-v1.toml:1` — “# M3 draft. Roles, seed and metric thresholds below are illustrative.”
- `main: configs/suites/tier1-v1.toml:13` — “id = "step"”
- `main: configs/suites/tier1-v1.toml:15` — “role = "primary"”
- `main: configs/suites/tier1-v1.toml:21` — “id = "pulse"”
- `main: configs/suites/tier1-v1.toml:24` — “response_type = "disturbance"”
- `main: docs/ADR-008.md:15` — “`step` — one setpoint change, and no disturbance inside its window”
- `main: docs/ADR-008.md:16` — “`disturbance` — a constant setpoint, with a disturbance”
- `main: docs/TRD.md:305` — “Which families are primary is decided at G2 (U-19).”
- `main: configs/parameters/tier1.toml:1` — “# M2 illustrative, dimensionless assumptions for checking the simulation core.”
- The proposal keeps the step family for the outcome: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:11` — “step (scenario_index 0) primary and used for T-tune, E-P, E-S and E-A”

### P28 · The state today
Used in: abstract; 1; 5.1; 6 (the state today); 8.
- `main: docs/IMPLEMENTATION_PLAN.md:26` — “**G2 Protocol freeze** = workflow step 1”
- `main: docs/IMPLEMENTATION_PLAN.md:26` — “**Status: Pending.**”
- `main: docs/IMPLEMENTATION_PLAN.md:27` — “**G2b Gains freeze** = workflow step 3 | During M5, after M5-T1 | **Status: Pending.**”
- `main: docs/RESEARCH_LOG.md:477` — “No attempts yet.”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:3` — “Draft. No scientific approval, source attestation, protocol freeze or schedule amendment is recorded here.”
- `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:64` — “G2 remains pending.”
- `package: 03-Team-review/G4-I-review.md:15` — “M3/M4 code is present. G2, G2b, and the protected experiment remain pending.”
- `main: docs/BRD.md:48` — “an honest infrastructure-only presentation with experiments explicitly pending (Gate G4-I) is the defined fallback”
- Status: this is the state of `origin/main` at `6de9fde` and of the package of 7 December 2026. If the final test is run later, the paper is built in a result state (V06).

### P29 · 331 automated tests pass
Used in: abstract; 5.2.
- A delivery report of 7 December 2026: `package: 03-Team-review/retained-records/2026-12-07-prior-engineering-report.txt:1` — “DECEMBER 7 DELIVERY REPORT”
- `package: 03-Team-review/retained-records/2026-12-07-prior-engineering-report.txt:19` — “331 passed in 220.56s”
- `package: 03-Team-review/retained-records/2026-12-07-prior-engineering-report.txt:8` — “main at 6de9fde0bd65f35bea85bdb8e4c25ff208b14b67, identical to local origin/main”
- `package: 03-Team-review/G4-I-review.md:13` — “Existing December 7 record reports 331 pytest passes on 6de9fde”
- `main: docs/RESEARCH_LOG.md:628` — “Local pytest reported 331 passing tests”
- The checks concern the software: `package: 01-Jury-materials/Manuscript.md:33` — “These checks concern software behavior under declared fixtures and do not supply a held-out controller comparison.”
- `origin/main` is still at `6de9fde` (read with `git rev-parse origin/main` on 8 December 2026).

### P30 · The file check rejected an edited copy
Used in: abstract; 5.2.
- `package: 03-Team-review/Engineering-evidence.md:11` — “a disposable copy of committed DEV run tier1-v1__dev__6ca812ce9ddd8d47”
- `package: 03-Team-review/Engineering-evidence.md:11` — “One newline was then added to the copy's episode CSV.”
- `package: 03-Team-review/Engineering-evidence.md:13` — “copy unchanged: exit=0 Internal payload hashes and summary verified.”
- `package: 03-Team-review/Engineering-evidence.md:14` — “DEV copy edited: exit=2 payload hash mismatch: episodes.csv”
- `package: 01-Jury-materials/Manuscript.md:31` — “Adding a newline to the episode CSV caused rejection due to a stored payload hash mismatch.”
- A DEV run is a run on practice cases (P16).

### P31 · Exact repeats, on one computer
Used in: abstract; 1; 5.2; 6 (the file check and the repeats).
- `package: 03-Team-review/Engineering-evidence.md:5` — “The original and rebuilt environment records were byte-identical.”
- `package: 03-Team-review/Engineering-evidence.md:5` — “The rebuilt CPython 3.11.18 venv installed from 39 local wheels.”
- `package: 01-Jury-materials/Manuscript.md:29` — “the team rebuilt a fresh Python environment offline from the preserved CPython interpreter and wheel files”
- `package: 03-Team-review/Engineering-evidence.md:7` — “Three paired synthetic runs matched their ordered input hashes, candidate CSV files and summary JSON files.”
- `package: 03-Team-review/Engineering-evidence.md:7` — “This demonstrates repeatability for the exercised fixtures on the recorded host and OS.”
- `package: 03-Team-review/Engineering-evidence.md:7` — “Full OS recovery and cross-platform repeatability remain undemonstrated.”
- `package: 03-Team-review/Engineering-evidence.md:5` — “Previously completed on the arm64 Mac, macOS 26.6.2 build 25G83.”
- `package: 01-Jury-materials/Manuscript.md:37` — “on one recorded Mac and macOS build”
- `main: docs/TRD.md:300` — “bit-exactness across platforms or changed builds has not been established”
- `main: docs/ADR-011.md:27` — “**Same machine:** `episodes.csv` and `summary.json` must be byte-identical on rerun.”
- The paper gives no count of matched runs: the record shows two different pairs and one repeat (N05 of `SOURCES-v2.md`).

### P32 · The outcome sentences
Used in: abstract (result states); 5.1; 8.
- `v3: _tools/kit.py:41` — “Cross-entropy search gave lower tracking error than the equal-budget grid search.”
- `v3: _tools/kit.py:42` — “The equal-budget grid search gave lower tracking error than cross-entropy search.”
- `v3: _tools/kit.py:43` — “No practical difference in tracking error between the two searches.”
- `v3: _tools/kit.py:44` — “The test does not settle the question.”
- Reasons for “unclear”: `v3: _tools/kit.py:60` — “Too many runs failed for both searches.”; `v3: _tools/kit.py:61` — “Too many runs failed for cross-entropy search.”; `v3: _tools/kit.py:62` — “Too many runs failed for the grid search.”; `v3: _tools/kit.py:63` — “The 95% interval has no finite end.”; `v3: _tools/kit.py:64` — “The 95% interval crosses the margin for a practical difference.”; `v3: _tools/kit.py:65` — “The search with the lower error also failed alone more often.”
- `v3: _tools/kit.py:46` — “One final test, on unseen cases. Tracking error only.”
- The numbers of a result state are typed by a person into `RESULT.toml` (V06). Today there are none.

### P33 · A null or opposite result is valid
Used in: 2; 5.1 (result states); 8.
- `main: docs/ADR-006.md:82` — “A null or negative result is valid (BRD §6).”
- `main: docs/BRD.md:48` — “A null or negative result counts as success if the protocol was followed (Gate G4-E).”

### P34 · Where each named method lives; the commands
Used in: 5.3; Table 5.
- `main: src/fusionmind/tuning/cem.py:1` — “C-18 cross-entropy methodology with FusionMind's accepted A1 choices.”
- `main: tests/test_m4_source_tuners.py:100` — “def test_t_tun_08_draw_shape_elites_updates_clipping_and_best_seen(”
- `main: src/fusionmind/tuning/grid.py:1` — “Preliminary deterministic B2 grid search (accepted ADR-006 A2 and A6).”
- `main: tests/test_preliminary_tuning.py:67` — “def test_t_tun_09_grid_is_linear_inclusive_and_lexicographic():”
- `explore: src/fusionmind_exploratory/bayes.py:1` — “Exploratory Bayesian optimization of the three PID gains, with numpy only.”
- `explore: tests/test_exploratory_bayes.py:1` — “Exploratory search: contract checks with synthetic objectives and dev inputs only.”
- `main: docs/TRD.md:339` — “python -m fusionmind.cli verify --summary <run-directory>”
- `explore: src/fusionmind_exploratory/__main__.py:3` — “python -m fusionmind_exploratory --out <folder>”
- No tuning run exists yet (P28), so the column “Run” says “planned”. The repository link is a placeholder.

### P35 · The register of sources and the checks by people
Used in: 6 (the sources); Use of AI tools; the † marks and the note under the references.
- `main: docs/citations.toml:10` — “"verified" means a teammate opened the source and confirmed every claim”
- Reference [2]: `main: docs/citations.toml:116-118` — “status = "verified" verified_by = "Sanzhar Kuralbay" verified_on = "2026-11-25"”
- Reference [4]: `main: docs/citations.toml:379-381` — “status = "verified" verified_by = "Sanzhar Kuralbay" verified_on = "2026-11-25"”
- Reference [12] in the register: `main: docs/citations.toml:462` — “status = "unverified"”; `main: docs/citations.toml:465` — “was identified by ChatGPT Work (AI)”
- Reference [12], the human check: `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:53` — “Source verifier: Sanzhar Kuralbay. Verification date: 2026-12-07.”; `package: 05-G2-team-only/Recovered-approval-and-C20-attestation.txt:62` — “Team adoption has not been recorded. Human source verification is complete through Sanzhar's attestation.”
- `main: AGENTS.md:43-44` — “never invent DOIs or locators; AI-proposed sources stay "unverified".”
- `main: README.md:28` — “are **unverified candidates** until marked "Verified".”
- Cut from the paper on 8 December (paper-2): the sentence on the control of fusion plasmas and its reference, Degrave et al. 2022, register entry C-01, because the project allows that sentence only with a verified citation and the entry is unverified: `main: docs/citations.toml:35` — “id = "C-01"”; `main: docs/citations.toml:37` — “authors = ["Degrave et al."]”; `main: docs/citations.toml:42` — “status = "unverified"”. The project's rule for that sentence: `main: docs/TRD.md:398` — “"AI control of fusion plasmas is an active research area [verified citation]."”
- The mark † in the paper: `v3: _tools/briefs/paper.md:143-144` — “References marked † were located and checked online by an AI assistant; the authors confirm each before submission.”; `v3: _tools/briefs/paper.md:144-145` — “The three the science owner verified carry no mark.”

### P36 · The exploratory section: label and status
Used in: 1 (Section 7 kept apart); 5.3 (code not yet committed); 7 (the framed note; labels of Figures 5 and 6).
- `explore: src/fusionmind_exploratory/__init__.py:7` — “LABEL = "exploratory · dev split · not evidence"”
- `openbench: src/fusionmind_openbench/README.md:3` — “exploratory · dev split · not evidence”
- `explore: src/fusionmind_exploratory/bayes.py:3` — “Label for every output made with this module: exploratory · dev split · not evidence.”
- `explore: src/fusionmind_exploratory/bayes.py:10-11` — “It is not part of the project's planned comparison of search methods, and nothing here says how any two search methods compare.”
- `explore: src/fusionmind_exploratory/README.md:23` — “It is not part of the planned comparison of grid search and cross-entropy search.”
- `explore: src/fusionmind_exploratory/README.md:25` — “It is not evidence.”
- `openbench: src/fusionmind_openbench/README.md:17` — “It is not the project's comparison.”
- `openbench: src/fusionmind_openbench/README.md:21` — “It is not evidence. Practice cases are for building and checking code.”
- Practice cases only: `openbench: src/fusionmind_openbench/cases.py:3` — “Only the practice (dev) split can be reached from here.”; `explore: src/fusionmind_exploratory/illustrate.py:13-14` — “The practice cases come from the core's public sampler, which refuses every case that is not a practice case.”
- Not committed and not reviewed by a person: `v3: SOURCES-v3.md:23` — “The three working trees hold new code that is not committed and not reviewed by a person.”
- Two branches, not merged: `openbench: src/fusionmind_openbench/README.md:141-143` — “is written on its own branch and follows the same contract. The two packages do not import each other. Once both are merged”
- Status, read with `git status` (read-only) on 8 December 2026: in both working trees the new package folders and their test files are untracked, on branches whose last commit is `6de9fde`, the commit of `origin/main`. The code is not committed, not merged and not reviewed by a person.
- What it would take to become evidence: `main: docs/ADR-007.md:33` — “its results are **never confirmatory evidence**”; `main: docs/TRD.md:331` — “Code of the plant, runner, actuator, controllers, tuners, metrics, stats and evaluator | Editable | **Immutable**”; `main: docs/TRD.md:335` — “Any change to an immutable item requires a new protocol version (`tier1-v2`) and a deviation entry in the research log.”; `main: docs/TRD.md:362` — “a new, previously unused test `split_id`”

### P37 · The plug-in interface
Used in: 7 (a plug-in interface).
- `openbench: src/fusionmind_openbench/README.md:11` — “This package lets you plug a tuning method of your own into that bench”
- `openbench: src/fusionmind_openbench/README.md:36` — “It has a `name` (letters, digits, `_` or `-`).”
- `openbench: src/fusionmind_openbench/README.md:38` — “It has one method: `tune(objective, bounds, budget_candidates, seed)`.”
- `openbench: src/fusionmind_openbench/runner.py:235-236` — “Every tuner gets the same objective object (the same practice cases in the same order), the same bounds, the same number of candidates and the same seed.”
- `openbench: src/fusionmind_openbench/runner.py:268` — “a tuner must not use global random state”
- `openbench: src/fusionmind_openbench/runner.py:284` — “every candidate must go through the budget object,”
- `openbench: src/fusionmind_openbench/runner.py:285` — “exactly {budget} times”
- `openbench: src/fusionmind_openbench/runner.py:293` — “a candidate lies outside the bounds”
- `openbench: src/fusionmind_openbench/README.md:114-116` — “The run stops with an error if a tuner scored a candidate outside the budget, left the bounds, returned a log that differs from what was scored, chose its result by another rule, or used global random state.”
- `openbench: src/fusionmind_openbench/README.md:19-20` — “It does not rank tuners. The report has one row per tuner, in the order you asked for, and no verdict.”
- `openbench: src/fusionmind_openbench/registry.py:13` — “RESERVED = frozenset({"b1", "b2", "c", "c_nom", "legacy_ffp", "pid_fixed"})”

### P38 · The exploratory third search
Used in: 7 (a third search); Table 5.
- `explore: src/fusionmind_exploratory/bayes.py:1` — “Exploratory Bayesian optimization of the three PID gains, with numpy only.”
- `explore: src/fusionmind_exploratory/bayes.py:5` — “The search keeps a Gaussian-process model of the score over the settings tried so far.”
- `explore: src/fusionmind_exploratory/bayes.py:6` — “At each step an expected-improvement rule picks the next settings to try.”
- `explore: src/fusionmind_exploratory/bayes.py:7-8` — “every candidate through the core's budget counter”
- `explore: src/fusionmind_exploratory/bayes.py:94` — “budget = CandidateBudget(self.name, objective, budget_candidates)”
- One method alone: `explore: src/fusionmind_exploratory/illustrate.py:7-8` — “the trace of the exploratory search alone, one row per evaluation, with the lowest score so far. No other search method is shown next to it.”

### P39 · The exploratory harder model
Used in: 7 (a harder model), equation (5).
- `explore: src/fusionmind_exploratory/plants.py:35` — “Two lags in a row, each of the core model's own form.”
- `explore: src/fusionmind_exploratory/plants.py:37` — “x1[k+1] = x1[k] + alpha * (K * u_eff[k] - x1[k]) + w[k]”
- `explore: src/fusionmind_exploratory/plants.py:38` — “x2[k+1] = x2[k] + beta * (x1[k] - x2[k])”
- `explore: src/fusionmind_exploratory/plants.py:38` — “The output is ``x2``.”
- The delay is kept: `explore: src/fusionmind_exploratory/plants.py:40` — “``alpha``, ``K`` and the transport delay come from the episode, as in the core.”
- `explore: src/fusionmind_exploratory/plants.py:5-6` — “Both models are still simplified and dimensionless, like the one-equation model of the core package. They describe no device.”
- `explore: src/fusionmind_exploratory/illustrate.py:42` — “[S] Illustrative choices for this run only.”
- `explore: src/fusionmind_exploratory/illustrate.py:44` — “BETA = 0.3”
- `v3: _tools/build/explore/illustration/model_response.json:27` — “"beta": 0.3”
- `v3: _tools/build/explore/illustration/model_response.json:33` — “beta and scale are illustrative choices for this run”

### P40 · The illustration run behind Figures 5 and 6
Used in: 7 (Figures 5 and 6).
- `v3: _tools/build/explore/illustration/search_trace.json:2` — “"label": "exploratory · dev split · not evidence"”
- `v3: _tools/build/explore/illustration/search_trace.json:18` — “"budget": 48”
- `v3: _tools/build/explore/illustration/search_trace.json:19` — “"seed": 1”
- `v3: _tools/build/explore/illustration/search_trace.json:87` — “"evaluations": 48”
- `v3: _tools/build/explore/illustration/search_trace.json:88` — “"simulated_cases": 384” (48 tries × 8 practice cases)
- 8 practice cases: `main: configs/suites/tier1-v1.toml:10` — “dev = 4” for each of the two families (P27); `kit: SANZHAR-BRIEF-RU.md:73` — “в dev по 4 на семейство, всего 8”
- `v3: _tools/build/explore/illustration/search_trace.json:7` — “mean over the practice cases of the summed absolute difference between target and output; a lower score means closer tracking”
- `v3: _tools/build/explore/illustration/search_trace.json:16` — “"lowest_score_so_far": "lowest score among all evaluations up to this one"”
- `v3: _tools/build/explore/illustration/search_trace.json:4` — “One search method only. It is not part of the planned comparison of search methods.”
- The defaults of the command: `explore: src/fusionmind_exploratory/__main__.py:3` — “[--budget 48] [--seed 1]”
- Random starting tries in Figure 5: `v3: _tools/build/explore/illustration/search_trace.json:21` — “"initial_points": 8”; `explore: src/fusionmind_exploratory/bayes.py:32` — “"initial random point",”
- Figure 6: `v3: _tools/build/explore/illustration/model_response.json:3` — “Output of the one-equation model and of two harder models for the same practice inputs under one fixed controller.”
- `v3: _tools/build/explore/illustration/model_response.json:4` — “This illustrates the models, not a search.”
- `v3: _tools/build/explore/illustration/model_response.json:7` — “a step of the target, or a disturbance pulse”
- `v3: _tools/build/explore/illustration/model_response.json:16` — “"kind": "PID with fixed, hand-set gains, declared in the repository"”
- The gains: `v3: _tools/build/explore/illustration/model_response.json:17-19` — “"Kp": 0.6, "Ki": 0.07, "Kd": 0.15,”; `main: configs/controllers/tier1.toml:1` — “# Illustrative [S] development gains. Evaluated gains are pending G2b.”; `main: configs/controllers/tier1.toml:5` — “[pid_fixed]”
- The illustration files hold a third model (a smooth input limit); Figure 6 leaves it out.

### P41 · Rules for AI assistants; who runs the protected steps
Used in: Use of AI tools.
- `main: AGENTS.md:1` — “rules for AI coding agents (Claude Code and Codex)”
- `main: AGENTS.md:3` — “Governance status: **Proposed** (docs/ADR-014.md).”
- `main: AGENTS.md:24` — “Humans own every scientific decision, approval, gate sign-off, protected run, commit, push, merge and tag.”
- `main: AGENTS.md:29` — “**Protected operations are human-only:**”
- Who runs them: `main: docs/IMPLEMENTATION_PLAN.md:8` — “one developer, who is also the single operator for tuning and held-out runs”; `main: docs/TRD.md:342` — “One designated operator (the developer) runs steps 2 and 4”; `package: 05-G2-team-only/Human-only-workflow.txt:4` — “The designated developer runs steps 2 and 4.”
- Assistants under human direction: `main: AGENTS.md:15` — “Implementers edit files in the working tree only; humans stage, commit and push.”; `main: AGENTS.md:16` — “**Reviewer:** strictly read-only.”
- Assistants were used: `main: docs/RESEARCH_LOG.md:435` — “the documentation assistant in the FusionMind repository session (Claude Code)”; `main: docs/RESEARCH_LOG.md:545` — “**Reviewer:** ChatGPT Work (AI), 2026-11-25.”; the history of `origin/main` (read with `git log`, not checked by the script): commit `22e7a17` carries the trailer “Co-authored-by: Codex”, and the message of commit `647f97a` has the line “Resolve all independent Codex audit findings.”
- The paper and its figures were drafted by an AI agent: `v3: _tools/briefs/paper.md:1` — “Brief: the paper, 5 to 8 pages (agent name: `paper`)”

### P42 · The environment of the engineering checks
Used in: 5.3.
- `main: docs/TRD.md:298` — “The engineering fixtures were checked on macOS arm64 with CPython 3.11.18, NumPy 2.4.6 and pandas 3.1.1.”
- `package: 03-Team-review/Engineering-evidence.md:5` — “Previously completed on the arm64 Mac, macOS 26.6.2 build 25G83.”
- `package: 05-G2-team-only/Runtime-and-evidence/source/requirements-lock.txt:24` — “numpy==2.4.6”
- `package: 05-G2-team-only/Runtime-and-evidence/source/requirements-lock.txt:26` — “pandas==3.1.1”
- `package: 05-G2-team-only/Runtime-and-evidence/evidence/install.log:20` — “numpy-2.4.6-cp311-cp311-macosx_14_0_arm64.whl”
- `package: 05-G2-team-only/Runtime-and-evidence/evidence/install.log:22` — “pandas-3.1.1-cp311-cp311-macosx_11_0_arm64.whl”
