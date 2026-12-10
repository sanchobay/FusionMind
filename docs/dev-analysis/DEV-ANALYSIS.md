> **Preliminary, dev split only. Not the result of the frozen comparison.**

# WIS-19 dev analysis: four-outcome rule, margin and seed sensitivity

> **dev split · preliminary · not the preregistered test.**
> Every number here comes from dev-split runs (logs in this folder) or from a cited file. Under ADR-007 Part A item 10 (`docs/ADR-007.md:33`) dev results are never confirmatory evidence and may not inform a held-out claim. Nothing here reads, samples or derives tune or test data; no protected run was made; `src/fusionmind/` is unchanged.

## 1. Where the rule comes from

- `origin/main` `docs/ADR-007.md:37`: "Decision — Part B (fixed at G2; **none fixed yet**)". The rule is **not** in `main`.
- The rule exists as a **proposal** in Sanzhar's December 8 package, `C:\Projects\FusionMind-presentation\sanzhar-2026-12-08b\small\Publication-v3\preview\docs\ADR-007.md`:
  - line 56: the table and rule "transcribe the refined December 2 design retained in the December 7 team approval package. The settings remain Proposed until formal G2 sign-off";
  - line 68: "Practical margin 0.5 IAE; inclusive 5% observed E-P cap per primary controller C and B2";
  - line 63: "400 test cases per family" (so the cap is 20 of 400, i.e. 5%);
  - lines 74–83: the exact outcome rule, quoted below.
- The same text is in the December 7 human approval record, `...\sanzhar-2026-12-08\FusionMind-Team-Only-Handoff-2026-12-08\WISPO-December-08-baseline\04-Team-only\December-07-G2-record\G2-review\Human-approval-record.md`, lines 13 ("Recovered December 2 proposal"), 27 and 33–40. Line 46 asks for exactly this analysis: "Humans should record why that margin and 20 observed failures per controller are appropriate for this surrogate, using only prior and DEV information."

Rule as proposed (lines 76–83 of the ADR-007 preview):

> Set c = C-only failures, b = B2-only failures, j = both-failed pairs. … Use the 95% CI [L,U] for the all-keys lower median of C−B2 IAE differences. …
> 1. If c+j > 20 or b+j > 20 of 400, report inconclusive … Exactly 20 passes.
> 2. Otherwise, a missing or unbounded L or U is inconclusive.
> 3. If U < −0.5 and c ≤ b, C is practically superior.
> 4. If L > +0.5 and b ≤ c, B2 is practically superior.
> 5. If L > −0.5 and U < +0.5, practical equivalence …
> 6. Otherwise inconclusive. This includes either endpoint exactly on a margin, and a strict superiority interval whose apparent winner has more exclusive failures. Equal exclusive counts satisfy the safeguard.

## 2. Implementation

`src/fusionmind_devanalysis/decision.py` — `decide(L, U, *, c_only, b_only, both, n=400, margin=0.5, cap=0.05)` returns one of `cross-entropy better` (rule 3), `grid better` (rule 4), `no practical difference` (rule 5), `unclear` (rules 1, 2, 6), plus the rule number, a reason and the controllers over the cap. `decide_from_iae(c_iae, b_iae)` encodes failures as in ADR-008 (C-only +inf, B2-only −inf, both 0), computes the lower median and its 95% CI with the existing `fusionmind.stats.paired_bootstrap` (9,999 replicates, seed 20261203, as proposed) and applies `decide`. Δ = C − B2; lower IAE is better, so **negative Δ favours the cross-entropy search**.

Interpretations fixed in code (questions for Sanzhar in §6):
- cap count = floor(cap · n), inclusive: 20 of 400 passes, 21 fails (`failure_cap_count`); computed with exact fractions;
- rule order 1 → 6 as written: the cap is checked before the interval;
- missing endpoint = `None`, NaN, ±inf or the `"+unbounded"`/`"-unbounded"` strings that `stats.bound` produces → rule 2;
- L > U, negative counts, c+b+j > n, n ≤ 0, margin ≤ 0, cap ∉ [0, 1) → `ValueError`; non-integer or boolean counts → `TypeError`;
- rule 5 does not look at failure counts (as written).

Tests: `tests/test_dev_analysis.py` (35 tests): Δ exactly ±0.5 and just past it; exactly 20 and 21 failures (C-only, both-failed, one or both controllers); IAE winner with more exclusive failures; equal counts; L = U = 0; None/NaN/±inf/unbounded; sign of Δ; empty input; invalid inputs; dev-only keys; reproducibility of dev tuning.

## 3. Dev design and command

- Split: dev only (`EpisodeKey` with `split_id = 0`; `sample_episode` refuses any other split). Family: step (proposed primary). Suite and parameters: `configs/suites/tier1-v1.toml`, `configs/parameters/tier1.toml` (unchanged).
- Search settings as proposed (ADR-007 preview lines 64–66): M = 1,000; grid 10×10×10; CEM P = 50, E = 5, σ0 = 0.25, σ_min = 0.02; bounds Kp [0.05, 2.5], Ki [0, 0.6], Kd [0, 2.0]; tuning batch n_T = 32; objective = mean IAE (existing `PIDObjective`).
- Tuning batches: dev samples 0–31 (batch 0), 32–63, 64–95, 96–127, 128–159 (batches 1–4).
- Evaluation: 400 dev samples 10000–10399, disjoint from all tuning batches; every tuned gain set runs on the same 400 cases, so the IAEs are paired.
- Runs: grid on batches 0–4; CEM on batch 0 with 20 seeds 20261201–20261220; CEM seed 20261201 on batches 1–4. 29 searches in total.
- Command (repository root, interpreter `C:\Projects\FusionMind\.venv`, `PYTHONPATH=src` of this worktree):
  `python scripts/dev_analysis/run_dev_analysis.py --out docs/dev-analysis`
- Run: 2026-12-09 00:30:08–00:32:46 +05:00, Python 3.11.18, NumPy 2.4.6, Windows, HEAD `6de9fde` (`summary.json` → `environment`).
- Logs: `summary.json` (everything), `runs.csv` (one row per search), `comparisons.csv` (one row per paired comparison), `eval_episodes.csv` (per-case IAE, 29 × 400 rows). Every file starts with the label line.

## 4. Results (dev split · preliminary · not the preregistered test)

### 4.1 Typical IAE scale and failures

Pooled over all 29 × 400 evaluation episodes (not independent: the same 400 cases under 29 gain sets; `summary.json` → `pooled_eval_iae_all_runs`):

| n | min | Q1 | median | Q3 | IQR | max | mean | sd |
|---|---|---|---|---|---|---|---|---|
| 11,600 | 3.389 | 4.423 | 5.021 | 6.768 | 2.346 | 14.775 | 5.661 | 1.829 |

- 0.5 IAE is 9.96% of the pooled median (0.5 / 5.021) and 0.21 of the pooled IQR (0.5 / 2.346).
- Failures on dev: **0 of 11,600** evaluation episodes; **0 of 29,000** tuning candidates; **0 of 928,000** tuning episodes (`summary.json` → `pooled_*`). Inside the proposed bounds the dev step family produced no failure at all.

### 4.2 Every search and its evaluation on 400 dev cases

Percentiles: `numpy.percentile`, linear interpolation. "J" = mean IAE on its 32-case tuning batch. Time = wall-clock seconds of the search (1,000 candidates × 32 episodes).

| Run | Kp | Ki | Kd | J on batch | Median IAE (400 dev) | Q1–Q3 | IQR | min–max | Eval failures | Failed candidates | Time, s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| grid-b0 | 1.6833 | 0.2667 | 1.1111 | 5.4063 | 4.9519 | 4.2969–6.9053 | 2.6083 | 3.445–14.775 | 0/400 | 0/1000 | 4.53 |
| grid-b1 | 1.4111 | 0.2667 | 0.8889 | 5.5357 | 5.0911 | 4.4616–6.9358 | 2.4742 | 3.389–9.148 | 0/400 | 0/1000 | 4.62 |
| grid-b2 | 1.4111 | 0.2667 | 1.1111 | 5.8262 | 5.1420 | 4.5765–6.8940 | 2.3175 | 3.515–8.996 | 0/400 | 0/1000 | 4.72 |
| grid-b3 | 1.4111 | 0.2667 | 0.8889 | 5.6212 | 5.0911 | 4.4616–6.9358 | 2.4742 | 3.389–9.148 | 0/400 | 0/1000 | 4.57 |
| grid-b4 | 1.4111 | 0.2000 | 0.8889 | 5.7957 | 5.5696 | 4.9973–6.4129 | 1.4156 | 4.226–8.773 | 0/400 | 0/1000 | 4.63 |
| cem-b0-s20261201 | 1.6673 | 0.2578 | 1.0564 | 5.4012 | 4.9853 | 4.3562–6.8467 | 2.4905 | 3.494–14.178 | 0/400 | 0/1000 | 4.50 |
| cem-b0-s20261202 | 1.6703 | 0.2580 | 1.0604 | 5.4012 | 4.9836 | 4.3540–6.8508 | 2.4968 | 3.494–14.272 | 0/400 | 0/1000 | 4.57 |
| cem-b0-s20261203 | 1.6731 | 0.2583 | 1.0718 | 5.4013 | 4.9829 | 4.3546–6.8494 | 2.4948 | 3.497–14.364 | 0/400 | 0/1000 | 4.59 |
| cem-b0-s20261204 | 1.6760 | 0.2602 | 1.0722 | 5.4013 | 4.9751 | 4.3446–6.8658 | 2.5212 | 3.481–14.467 | 0/400 | 0/1000 | 4.48 |
| cem-b0-s20261205 | 1.6803 | 0.2596 | 1.0816 | 5.4014 | 4.9797 | 4.3465–6.8642 | 2.5177 | 3.490–14.609 | 0/400 | 0/1000 | 4.64 |
| cem-b0-s20261206 | 1.6755 | 0.2598 | 1.0601 | 5.4012 | 4.9769 | 4.3405–6.8725 | 2.5321 | 3.478–14.446 | 0/400 | 0/1000 | 4.70 |
| cem-b0-s20261207 | 1.6721 | 0.2595 | 1.0684 | 5.4012 | 4.9789 | 4.3495–6.8567 | 2.5072 | 3.486–14.342 | 0/400 | 0/1000 | 4.61 |
| cem-b0-s20261208 | 1.6729 | 0.2589 | 1.0514 | 5.4011 | 4.9799 | 4.3428–6.8688 | 2.5259 | 3.482–14.355 | 0/400 | 0/1000 | 4.56 |
| cem-b0-s20261209 | 1.6709 | 0.2587 | 1.0585 | 5.4011 | 4.9809 | 4.3491–6.8579 | 2.5088 | 3.487–14.295 | 0/400 | 0/1000 | 4.40 |
| cem-b0-s20261210 | 1.6707 | 0.2601 | 1.0515 | 5.4012 | 4.9747 | 4.3412–6.8705 | 2.5293 | 3.473–14.290 | 0/400 | 0/1000 | 4.69 |
| cem-b0-s20261211 | 1.6687 | 0.2586 | 1.0473 | 5.4012 | 4.9808 | 4.3470–6.8615 | 2.5145 | 3.483–14.220 | 0/400 | 0/1000 | 4.65 |
| cem-b0-s20261212 | 1.6753 | 0.2583 | 1.0566 | 5.4013 | 4.9809 | 4.3456–6.8629 | 2.5173 | 3.490–14.429 | 0/400 | 0/1000 | 4.59 |
| cem-b0-s20261213 | 1.6734 | 0.2574 | 1.0826 | 5.4015 | 4.9940 | 4.3638–6.8363 | 2.4726 | 3.509–14.386 | 0/400 | 0/1000 | 4.49 |
| cem-b0-s20261214 | 1.6784 | 0.2584 | 1.0873 | 5.4014 | 4.9823 | 4.3560–6.8490 | 2.4929 | 3.502–14.553 | 0/400 | 0/1000 | 4.55 |
| cem-b0-s20261215 | 1.6711 | 0.2578 | 1.0529 | 5.4013 | 4.9834 | 4.3506–6.8573 | 2.5067 | 3.493–14.293 | 0/400 | 0/1000 | 4.52 |
| cem-b0-s20261216 | 1.6784 | 0.2595 | 1.0617 | 5.4013 | 4.9796 | 4.3390–6.8734 | 2.5344 | 3.482–14.536 | 0/400 | 0/1000 | 4.49 |
| cem-b0-s20261217 | 1.6697 | 0.2584 | 1.0640 | 5.4012 | 4.9829 | 4.3543–6.8491 | 2.4948 | 3.493–14.259 | 0/400 | 0/1000 | 4.56 |
| cem-b0-s20261218 | 1.6697 | 0.2591 | 1.0525 | 5.4011 | 4.9793 | 4.3464–6.8622 | 2.5158 | 3.481–14.257 | 0/400 | 0/1000 | 4.70 |
| cem-b0-s20261219 | 1.6690 | 0.2579 | 1.0426 | 5.4013 | 4.9835 | 4.3480–6.8610 | 2.5130 | 3.489–14.221 | 0/400 | 0/1000 | 4.60 |
| cem-b0-s20261220 | 1.6789 | 0.2591 | 1.0663 | 5.4013 | 4.9814 | 4.3419–6.8678 | 2.5259 | 3.487–14.552 | 0/400 | 0/1000 | 4.56 |
| cem-b1-s20261201 | 1.5338 | 0.2500 | 0.9715 | 5.4568 | 5.0473 | 4.4734–6.6150 | 2.1416 | 3.557–10.869 | 0/400 | 0/1000 | 4.68 |
| cem-b2-s20261201 | 1.5027 | 0.2488 | 1.1789 | 5.7551 | 5.1380 | 4.5916–6.5107 | 1.9191 | 3.653–10.471 | 0/400 | 0/1000 | 4.70 |
| cem-b3-s20261201 | 1.4801 | 0.2572 | 1.0583 | 5.5829 | 5.0689 | 4.5291–6.6783 | 2.1491 | 3.530–9.912 | 0/400 | 0/1000 | 4.59 |
| cem-b4-s20261201 | 1.4945 | 0.2177 | 1.0601 | 5.7555 | 5.3229 | 4.8152–6.3946 | 1.5794 | 3.982–10.167 | 0/400 | 0/1000 | 4.52 |

### 4.3 Paired comparisons with the rule

Δ = first − second on the same 400 dev cases. "Lower median Δ" and the CI use all pairs (rule input); Q1–Q3 and the shares use pairs where both succeeded (here all 400). c / b / j = first-only / second-only / both failed.

| First (C) | Second (B2) | Lower median Δ | 95% CI [L, U] | Q1–Q3 Δ | Share \|Δ\| < 0.5 | Δ < −0.5 | Δ > +0.5 | c / b / j | Outcome (rule) |
|---|---|---|---|---|---|---|---|---|---|
| cem-b0-s20261201 | grid-b0 | -0.0141 | [-0.0296, 0.0048] | -0.0688–0.0651 | 0.9950 | 0.0050 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261202 | grid-b0 | -0.0150 | [-0.0295, 0.0062] | -0.0653–0.0637 | 0.9975 | 0.0025 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261203 | grid-b0 | -0.0133 | [-0.0295, 0.0117] | -0.0655–0.0636 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261204 | grid-b0 | -0.0126 | [-0.0231, 0.0034] | -0.0453–0.0443 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261205 | grid-b0 | -0.0114 | [-0.0203, 0.0060] | -0.0467–0.0509 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261206 | grid-b0 | -0.0128 | [-0.0225, -0.0024] | -0.0461–0.0436 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261207 | grid-b0 | -0.0132 | [-0.0259, 0.0036] | -0.0547–0.0511 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261208 | grid-b0 | -0.0159 | [-0.0250, -0.0029] | -0.0514–0.0510 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261209 | grid-b0 | -0.0167 | [-0.0282, 0.0012] | -0.0582–0.0556 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261210 | grid-b0 | -0.0141 | [-0.0213, -0.0024] | -0.0442–0.0414 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261211 | grid-b0 | -0.0171 | [-0.0267, -0.0031] | -0.0563–0.0540 | 0.9975 | 0.0025 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261212 | grid-b0 | -0.0167 | [-0.0280, 0.0023] | -0.0540–0.0581 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261213 | grid-b0 | -0.0079 | [-0.0289, 0.0188] | -0.0772–0.0748 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261214 | grid-b0 | -0.0105 | [-0.0200, 0.0133] | -0.0637–0.0639 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261215 | grid-b0 | -0.0174 | [-0.0289, 0.0036] | -0.0617–0.0626 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261216 | grid-b0 | -0.0102 | [-0.0208, -0.0011] | -0.0425–0.0463 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261217 | grid-b0 | -0.0136 | [-0.0275, 0.0061] | -0.0640–0.0610 | 0.9975 | 0.0025 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261218 | grid-b0 | -0.0164 | [-0.0255, -0.0024] | -0.0538–0.0508 | 0.9975 | 0.0025 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261219 | grid-b0 | -0.0183 | [-0.0269, -0.0016] | -0.0595–0.0603 | 0.9975 | 0.0025 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261220 | grid-b0 | -0.0099 | [-0.0222, 0.0026] | -0.0445–0.0509 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b1-s20261201 | grid-b1 | -0.0352 | [-0.0712, 0.0107] | -0.3241–0.1562 | 0.8475 | 0.1000 | 0.0525 | 0/0/0 | no practical difference (5) |
| cem-b2-s20261201 | grid-b2 | -0.0363 | [-0.0793, 0.0009] | -0.2887–0.1380 | 0.8800 | 0.0775 | 0.0425 | 0/0/0 | no practical difference (5) |
| cem-b3-s20261201 | grid-b3 | -0.0172 | [-0.0417, 0.0033] | -0.2414–0.1068 | 0.9775 | 0.0150 | 0.0075 | 0/0/0 | no practical difference (5) |
| cem-b4-s20261201 | grid-b4 | -0.2160 | [-0.2434, -0.1809] | -0.3272–0.0442 | 0.9500 | 0.0000 | 0.0500 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261202 | cem-b0-s20261201 | -0.0010 | [-0.0014, -0.0005] | -0.0023–0.0044 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261203 | cem-b0-s20261201 | -0.0008 | [-0.0017, -0.0003] | -0.0039–0.0067 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261204 | cem-b0-s20261201 | -0.0033 | [-0.0073, 0.0015] | -0.0201–0.0239 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261205 | cem-b0-s20261201 | -0.0062 | [-0.0079, -0.0028] | -0.0152–0.0232 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261206 | cem-b0-s20261201 | -0.0086 | [-0.0121, -0.0045] | -0.0210–0.0269 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261207 | cem-b0-s20261201 | -0.0004 | [-0.0033, 0.0031] | -0.0133–0.0141 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261208 | cem-b0-s20261201 | -0.0096 | [-0.0116, -0.0047] | -0.0145–0.0184 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261209 | cem-b0-s20261201 | -0.0035 | [-0.0053, -0.0016] | -0.0096–0.0117 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261210 | cem-b0-s20261201 | -0.0059 | [-0.0121, 0.0005] | -0.0239–0.0234 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261211 | cem-b0-s20261201 | -0.0062 | [-0.0084, -0.0037] | -0.0113–0.0112 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261212 | cem-b0-s20261201 | -0.0056 | [-0.0063, -0.0047] | -0.0089–0.0180 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261213 | cem-b0-s20261201 | 0.0085 | [0.0077, 0.0090] | -0.0007–0.0119 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261214 | cem-b0-s20261201 | -0.0003 | [-0.0012, 0.0011] | -0.0052–0.0120 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261215 | cem-b0-s20261201 | -0.0013 | [-0.0016, -0.0009] | -0.0038–0.0094 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261216 | cem-b0-s20261201 | -0.0117 | [-0.0144, -0.0060] | -0.0196–0.0280 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261217 | cem-b0-s20261201 | 0.0001 | [-0.0008, 0.0009] | -0.0042–0.0041 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261218 | cem-b0-s20261201 | -0.0046 | [-0.0081, -0.0006] | -0.0142–0.0144 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261219 | cem-b0-s20261201 | -0.0033 | [-0.0039, -0.0026] | -0.0064–0.0104 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| cem-b0-s20261220 | cem-b0-s20261201 | -0.0090 | [-0.0112, -0.0067] | -0.0154–0.0248 | 1.0000 | 0.0000 | 0.0000 | 0/0/0 | no practical difference (5) |
| grid-b1 | grid-b0 | 0.1124 | [0.0683, 0.1531] | -0.0593–0.3432 | 0.7350 | 0.1325 | 0.1325 | 0/0/0 | no practical difference (5) |
| grid-b2 | grid-b0 | 0.1604 | [0.1375, 0.2267] | -0.0004–0.4282 | 0.6675 | 0.1475 | 0.1850 | 0/0/0 | no practical difference (5) |
| grid-b3 | grid-b0 | 0.1124 | [0.0683, 0.1531] | -0.0593–0.3432 | 0.7350 | 0.1325 | 0.1325 | 0/0/0 | no practical difference (5) |
| grid-b4 | grid-b0 | 0.5835 | [0.4644, 0.6874] | -0.5354–0.9665 | 0.2100 | 0.2550 | 0.5350 | 0/0/0 | unclear (6) |

Rows 1–20: CEM seed k vs grid, both tuned on batch 0. Rows 21–24: CEM vs grid on the same batch 1–4. Rows 25–43: CEM seed k vs CEM seed 20261201 (seed only). Rows 44–47: grid on batch 1–4 vs grid on batch 0 (tuning batch only). The last two groups are not contrasts of the rule; the rule is applied to them only to show the scale of each source of variation.

### 4.4 Spread over seeds and batches

| Group | Quantity | n | min | median | max | IQR | sd |
|---|---|---|---|---|---|---|---|
| cem_over_seeds | Kp | 20 | 1.6673 | 1.6725 | 1.6803 | 0.0055 | 0.0038 |
| cem_over_seeds | Ki | 20 | 0.2574 | 0.2587 | 0.2602 | 0.0013 | 0.0008 |
| cem_over_seeds | Kd | 20 | 1.0426 | 1.0602 | 1.0873 | 0.0165 | 0.0121 |
| cem_over_seeds | score | 20 | 5.4011 | 5.4012 | 5.4015 | 0.0001 | 0.0001 |
| cem_over_seeds | seconds | 20 | 4.4028 | 4.5621 | 4.7008 | 0.0982 | 0.0785 |
| cem_over_seeds | failed_candidates | 20 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| cem_over_seeds | eval_median_iae | 20 | 4.9747 | 4.9809 | 4.9940 | 0.0036 | 0.0041 |
| grid_over_batches | Kp | 5 | 1.4111 | 1.4111 | 1.6833 | 0.0000 | 0.1217 |
| grid_over_batches | Ki | 5 | 0.2000 | 0.2667 | 0.2667 | 0.0000 | 0.0298 |
| grid_over_batches | Kd | 5 | 0.8889 | 0.8889 | 1.1111 | 0.2222 | 0.1217 |
| grid_over_batches | score | 5 | 5.4063 | 5.6212 | 5.8262 | 0.2600 | 0.1766 |
| grid_over_batches | seconds | 5 | 4.5342 | 4.6206 | 4.7173 | 0.0641 | 0.0697 |

The grid is deterministic: for a fixed batch it always returns the same gains (test `test_dev_tuning_is_reproducible_and_grid_is_deterministic`), so a seed table does not apply to it; its spread above is over tuning batches. Grid batches 1 and 3 selected identical gains.

## 5. What the dev numbers say (dev split · preliminary · not the preregistered test)

1. **Scale.** Typical dev IAE is about 5 (median 5.021, IQR 2.346). A margin of 0.5 is about 10% of a typical episode's IAE.
2. **CEM seed.** Across 20 seeds the CEM result barely moves: median evaluation IAE 4.9747–4.9940, Kp 1.6673–1.6803, J 5.4011–5.4015, time 4.40–4.70 s. Seed-only paired differences have lower medians between −0.0117 and +0.0085, far inside ±0.5.
3. **C vs B2 on dev.** For all 20 seeds: lower median Δ between −0.0183 and −0.0079, all CIs inside [−0.0296, +0.0188], 99.50–100% of pairs with |Δ| < 0.5, outcome `no practical difference` (rule 5) every time. On batches 1–4 the same outcome, with Δ up to −0.2160 (batch 4).
4. **Tuning batch matters more than seed.** Grid gains from batch 4 vs batch 0: lower median Δ +0.5835, CI [0.4644, 0.6874], only 21% of pairs within ±0.5 → `unclear` (rule 6). Which 32 tuning cases are drawn moves the result by about the size of the margin; the CEM seed moves it by at most 0.0117 (2.3% of the margin).
5. **Failure cap.** Dev gives no failures to calibrate the 5% cap against (0 of 928,000 tuning episodes, 0 of 11,600 evaluation episodes). On dev the cap neither binds nor is informed; its justification has to come from prior reasoning.

## 6. Open questions for Sanzhar

1. The rule is in the December 7–8 proposal, not in `main` (`docs/ADR-007.md:37`). Is the preview text (lines 74–83) the version to implement?
2. Rule 5 (equivalence) ignores failure counts: with c = 20, b = 0 and a narrow CI around 0 the result is "no practical difference". Intended?
3. For n other than 400 the code uses floor(0.05 · n) inclusive (e.g. 1 of 32). Agreed?
4. Dev shows zero failures, so the 5% cap cannot be set from dev. Record it as a prior choice?
5. Batch sensitivity (§5 item 4) is about as large as the margin, while the CEM seed effect is tiny. Should the preregistration say that the single n_T = 32 tuning batch is the main source of tuning variation?
