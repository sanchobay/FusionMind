# FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration

A reduced-order, fusion-propulsion-inspired control and optimization study.

Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending

Team FusionMind · WISPO 2026 · [names, affiliation and team code to confirm]

## Introduction

Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen?

**A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.** The comparison matches budgets and keeps evaluation cases separate.

## Method

A PID (proportional–integral–derivative) controller adjusts the command. The model [S] has one dimensionless state, clipping, delay, disturbance and measurement noise.

Grid search scores a fixed set of gain combinations. Cross-entropy search scores sampled gains and refits to the top-ranked candidates [2].

Both tune the same PID with identical bounds, ordered tuning inputs, objective and simulator-call budget. We plan to pair them on unseen cases and compare total absolute tracking error over each run.

### Feedback loop

Target | PID controller | Clip and delay | One-state model

Disturbance | Noisy measurement feeds back to the PID

### Planned workflow · protected stages pending

Freeze rules | Tune | Freeze gains | Held-out test | Verify and report

## Data and discussion

### Legacy demo · illustrative · not evidence

The shaded interval is a temporary disturbance. The solid response dips below the dashed target and returns toward it.

### Recorded engineering checks

- An offline Python rebuild on the same Mac and macOS build reproduced the environment fingerprint.
- Across three synthetic run pairs from two test fixtures, ordered input hashes matched. Candidate CSVs and summary JSONs matched byte for byte.
- A verifier rejected a copy of a saved development run after one newline was added to its episode CSV. Its SHA-256 check depends on a trusted manifest.

## Conclusion

The simulator, PID, tuners and evaluation harness are implemented. The held-out experiment is pending.

Exact repeats cover one host and the exercised fixtures. People with file access could bypass the held-out safeguards. Peer review and operator discipline matter.

## Recommendation

Freeze the rules before tuning and lock the gains before the reserved test. Record every attempt. Report the paired tracking difference, uncertainty and failure counts under the frozen decision rule.

Potential applications include teaching fair controller comparisons and screening tuning methods in simplified feedback models. These uses remain to be evaluated. Physical modeling and hardware evidence are future work [F].

## References

[1] Rivera, Morari & Skogestad (1986). Internal Model Control. 4. PID Controller Design. Ind. Eng. Chem. Process Des. Dev. 25(1), 252–265.

[2] de Boer, Kroese, Mannor & Rubinstein (2005). A Tutorial on the Cross-Entropy Method. Ann. Oper. Res. 134(1), 19–67.

[S] Simplifying assumption. [F] Future work.
