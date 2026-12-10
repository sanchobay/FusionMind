# FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration

A reduced-order, fusion-propulsion-inspired control and optimization study.

**Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending**

## A reproducible infrastructure for a future PID tuning comparison

Team FusionMind · [authors, school, city, country and team code to confirm] · [supervisor, if applicable]

## Abstract

FusionMind provides a dimensionless benchmark for comparing cross-entropy search and grid search as ways to tune the same proportional–integral–derivative (PID) controller. A simplified model uses a single state, a delayed and clipped actuator command, disturbances and measurement noise. The planned comparison gives the searches the same gain bounds, objective, simulator-call budget and ordered tuning cases. The held-out evaluation pairs the controllers on identical unseen cases and compares full-horizon integrated absolute tracking error while accounting for failures.

An offline Python rebuild on one Mac and macOS build reproduced the environment fingerprint. Across three synthetic run pairs from two test fixtures, ordered input hashes matched and the candidate logs and summaries were byte-identical. A verifier rejected a disposable copy of a saved practice run after one newline was added. The held-out experiment is pending.

## Introduction

The registered title names the long-term research direction. This paper covers a single dimensionless feedback equation. It simulates no plasma, reactor or physical engine. **A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.**

A search can appear stronger when it gets more simulator calls or when the evaluation reuses tuning cases. The benchmark matches the search budgets and the tuning inputs, keeps a separate set for evaluation, and records the inputs and outputs for checks. A possible use is teaching fair controller comparisons or screening tuning methods on simplified models. Those applications remain to be evaluated.

## 1. Research question

Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen?

Our hypothesis is that cross-entropy search will reduce tracking error by a practically important amount while meeting the failure conditions in the decision rule. The final comparison is pending.

## 2. Model and controllers

At step k, the state update is:

**x[k+1] = x[k] + α(K · u_eff[k] − x[k]) + w[k]**

Here x is the dimensionless state, u_eff is the clipped and delayed command, α (0 < α ≤ 1) sets the speed of response, K > 0 is the gain, d ≥ 0 is the integer delay in steps, and w is the disturbance. The controller sees the state plus measurement noise. The actuator clips its command before the delay. A bounded equilibrium command initializes the delay history.

**Figure 1. One-state feedback loop**

Target → PID controller → clip and delay → one-state model. Disturbance enters the model. The noisy measurement returns to the PID.

The shared PID controller uses current error, accumulated error and a filtered derivative of the measurement. It uses back-calculation based on the difference between applied and requested command. Legacy fixed feedback is available as an illustration. The nominal-model internal model control (IMC) PID is a supporting reference based on [1].

Grid search scores candidates on a fixed gain grid. Cross-entropy search samples gain candidates and refits the sampling distribution using the top-ranked candidates [2]. The gain bounds, independent sampling coordinates, spread floor and budget are project choices. Both searches use the mean episode tracking error as their tuning objective. Failed episodes consume budget and give the candidate an infinite score.

## 3. Evaluation design

Development runs exercise the harness. The planned protocol freezes the rules before tuning and freezes the gains before held-out evaluation. Both searches use the same ordered tuning cases. In each reserved pair, the two controllers receive the same plant parameters, disturbance and noise.

**Figure 2. Planned workflow**

Freeze rules → tune → freeze gains → held-out test → verify and report. The protected steps are pending.

The tracking score is integrated absolute error over the full episode, IAE = dt × sum of |r[k] − y[k]|, where dt is the sampling interval, r is the target and y is the true state before each update. Lower IAE means less total tracking error.

The planned primary contrast subtracts grid-search IAE from cross-entropy-search IAE. The lower median summarizes all paired differences under the defined failure treatment. The report will retain failures and give paired and per-controller failure counts and the bootstrap interval. The primary contrast is separate from descriptive sensitivity and supplementary checks. The reviewed preregistration will fix the decision rule before the comparison.

**Table 1. Implementation and evaluation status**

| Stage | Status |
| --- | --- |
| Simulator, PID, both tuners and evaluation harness | Implemented and exercised in engineering checks |
| Engineering start and foundation (G0 and G1) | Accepted on record |
| Simulation core (M2) and infrastructure package (G4-I) | Formal acceptance and sign-off pending |
| Protocol and gains freezes (G2 and G2b), held-out comparison | Pending |

## 4. Engineering evidence

The 7 December engineering record reports all 331 local pytest tests passing at revision 6de9fde. Earlier compatibility checks matched all 42 legacy golden cases exactly. The simulation tests cover delay, clipping, update order, equilibrium initialization and controller reset.

**Table 2. Recorded engineering checks**

| Check | Observation | Team record |
| --- | --- | --- |
| Python rebuild from retained interpreter and wheels | Fresh-process environment records matched on the same Mac and macOS build. | Original and rebuilt environment records |
| Synthetic replay | Three synthetic run pairs from two test fixtures. Ordered input hashes, candidate CSVs and summary JSONs matched within each pair. | Synthetic comparison record and fixture artifacts |
| Saved practice-run copy | Accepted unchanged. Rejected after one newline was added to the episode CSV. | 7 December engineering report |

The exact repeats cover the exercised synthetic fixtures on the same Mac and macOS build. The file check detects the demonstrated byte change relative to a trusted SHA-256 manifest. Reviewed history and deterministic replay of the frozen code are additional controls.

**Figure 3. Legacy demo · illustrative · not evidence**

![Dimensionless response dips during the shaded disturbance and returns toward the dashed target.](assets/legacy-disturbance.png)

## 5. Scope and limitations

The single-state model uses simplifying assumptions [S]. Plasma, reactor, nozzle, thrust, hardware and energy modeling are outside the current scope. Physical modeling and hardware evidence are future work [F]. Full operating-system restoration and cross-platform repeatability remain undemonstrated. The team approved the prospective same-host rule change and formal repository adoption is pending.

The safeguards help prevent accidental early sampling. Someone with the relevant files or seeds could bypass them. Operator discipline, recorded attempts and teammate review matter. The engineering checks do not establish which search produces lower tracking error.

[S] marks a simplifying assumption. [F] marks future work.

## 6. Conclusion

The simulator, PID controller, tuners and evaluation harness are implemented. The engineering checks demonstrate specific repeatability and file verification behaviors under the conditions described above. A comparative tracking conclusion depends on the preregistered held-out evaluation.

## Author contributions

[Team to confirm submitted byline and individual contributions to simulation, controllers, tuning, evaluation, tests and dashboard.]

## Use of AI tools

Claude assisted with the editorial review underlying the correction list. Codex assisted with this editorial revision and PDF production. Repository rules reserve scientific decisions, protected runs and sign-offs for the teammates. [Team to confirm any additional AI tools or assistance with code, tests, research or design before submission.]

## References

[1] Rivera, D. E., Morari, M., and Skogestad, S. (1986). Internal Model Control. 4. PID Controller Design. Industrial & Engineering Chemistry Process Design and Development, 25(1), 252–265. DOI 10.1021/i200032a041.

[2] de Boer, P.-T., Kroese, D. P., Mannor, S., and Rubinstein, R. Y. (2005). A Tutorial on the Cross-Entropy Method. Annals of Operations Research, 134(1), 19–67. DOI 10.1007/s10479-005-5724-z.
