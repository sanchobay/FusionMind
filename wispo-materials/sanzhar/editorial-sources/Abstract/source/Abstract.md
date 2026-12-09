# FusionMind: AI-Driven Optimization and Intelligent Control of Fusion Propulsion Systems for Deep Space Exploration

A reduced-order, fusion-propulsion-inspired control and optimization study.

**Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending**

Sanzhar Kuralbay¹, Turatbek Yelzhan¹, Mukhametkaliev Akhmad² · Team FusionMind · Team ID KAZ-WISPO-2026-0001 · Supervisor: None

¹ National School of Physics and Mathematics, Almaty, Kazakhstan  
² Innoverse, Taldykorgan, Kazakhstan

## Abstract

Can cross-entropy search find PID settings with lower tracking error than a grid search with the same budget, when both are judged on simulated cases they have not seen? **A fair, checkable way to compare two methods of tuning a controller, shown on a one-equation model.** The proportional–integral–derivative (PID) controller uses current error, accumulated error and a filtered derivative of the measurement. Grid search scores a fixed set of gain combinations. Cross-entropy search scores sampled gains and refits its sampling distribution to the top-ranked candidates. The benchmark uses a dimensionless feedback model with a limit on the command, delay, disturbance and measurement noise. It simulates no plasma, reactor or physical engine. The planned evaluation gives both searches the same controller structure, gain bounds, objective, budget and ordered tuning cases. It pairs their tuned controllers on identical reserved cases and measures total absolute tracking error while retaining failures.

The simulator, PID controller, tuners and evaluation harness are implemented. An offline Python rebuild reproduced the environment fingerprint on the same Mac and macOS build. Across three synthetic run pairs from two test fixtures, ordered input hashes matched and the candidate logs and summaries were byte-identical. A verifier rejected a disposable copy of a saved practice run after one newline was added to its episode file.

The benchmark could help teach fair comparisons in control engineering. Full operating-system restoration and cross-platform repeatability remain undemonstrated. The protocol freeze and held-out experiment are pending. The project reports no comparative tracking outcome or physical propulsion claim.
