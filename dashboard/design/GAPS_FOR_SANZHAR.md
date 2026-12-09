# Gaps that need Sanzhar (from the A0 audit §3)

No core file was changed. For each gap, the mockup assumes the **default** below until Sanzhar decides.

1. **Dashboard tests in CI.** `pyproject.toml` has `testpaths = ["tests"]`, so `dashboard/tests` will not run in CI. `pyproject.toml` is frozen code, and `tests/**` is off-limits.
   - Options: extend `testpaths`, or add a `pytest dashboard/tests` step to `ci.yml` (PR #6 also edits `ci.yml`).
   - *Default assumed:* a separate CI step, added by Sanzhar. Until then, dashboard tests run locally and are reported in each PR.

2. **No repository gain bounds or tuning settings before G2.**
   - Question: may the sliders and the Optimization page use stand-style "[S] demo settings, not pre-registered", and switch to the frozen bounds after G2?
   - *Default assumed:* yes. Ranges and budgets are labelled "[S] demo settings, not pre-registered". Live tuning is labelled "what-if on dev data · not evidence · in-sample".

3. **Which controllers may appear before G2b.**
   - Honest now: `legacy_ffp`, the user's gains, and the dev-tuned "grid search" and "CEM" (in-sample).
   - B1/B2/C/C_nom only after the gains lock.
   - `pid_fixed` is "never shown as a baseline" (FR-T1-02), which conflicts with the spec's "compare with pid_fixed".
   - *Default assumed:* live pages show only "Legacy FFP", "Your gains", "Grid search (dev, in-sample)" and "CEM (dev, in-sample)". Protocol names appear only in Results (EVIDENCE) and Methodology. pid_fixed never appears.

4. **Results verification inside the dashboard.**
   - What the UI can run: `verify_payloads`, a summary recompute, manifest field checks, and a match of `ATTEMPTS.jsonl` started/completed entries.
   - What it cannot run: `verify --ancestry` (it replays tuning on the tune split and checks the macOS environment pin).
   - Needed: the file name and format of the committed `verify --ancestry` / `--summary` output (TRD §7.6 step 5), and the tag names.
   - *Default assumed:* the INVALID state lists only the UI-runnable checks. The ancestry verdict will be read from the committed verify output once its format is known.

5. **"Worst case" (FR-T1-05)** is not a summary field.
   - Needed: a definition. Is it the maximum paired difference over E-P, and are ±inf values included?
   - *Default assumed:* the largest paired ΔIAE (C − B2) over E-P, shown as "unbounded" when infinite. Shown only in EVIDENCE (mock: "+1.111").

6. **Citations.**
   - DFD (C-12) and g₀ (C-13) are "not-located".
   - NIAC, NASA NSSDCA, IAU and TU Delft are not in `docs/citations.toml`.
   - U-09 requires a teammate as `verified_by`. An agent cannot mark sources verified, and `sources.py` must mirror the register, not be a second one.
   - *Default assumed:* no citation is shown in the core pages. Explainers stay pending (ADR-014).

7. **Status-line wording.**
   - TRD §9.1 offers only "implemented and evaluated" or "not yet implemented".
   - README/BRD say "not yet implemented", which is stale: CEM is in code since M4.
   - *Default assumed:* the README string "Research prototype · no fusion or plasma simulation · optimization-based tuning: not yet implemented · finals deliverable: Tier 1 only", defined once (D-017).
   - Proposal for Sanzhar: allow "implemented, not yet evaluated" in TRD §9.1.

8. **`evidence_status` of a test run** is the bare string `"test"` (`evaluator.py:563-565`).
   - *Default assumed:* the loader's rule is dev = the exact illustrative string, test = `"test"`. Any other value means INVALID.

9. **FYI: 1-ULP cross-platform difference.** Dev step episode #0 samples K differently on Windows vs macOS in the last digit, so that episode's input hash differs from the committed run.
   - *Default assumed:* the UI never claims a live hash equals a committed hash (D-020).
   - Question: is this acceptable for the booth, and should it be noted in TRD / T-REP-05?

10. **Vehicle drawing and flight view (round 3, Elzhan's amendment of R-09, D-032..D-034).** "Break the controller" draws two line-drawn "test vehicles" whose height is the output y, tilt is setpoint − output and exhaust length is the command u, under the caption "Illustration on a simplified first-order model. No plasma or engine is simulated."; Overview shows the same drawing. Sanzhar: object here if this framing, the caption or the status wording "tuning methods implemented; not yet evaluated on held-out data" overstates the science.
   - *Default assumed:* shown as described, every number tagged MOCK · dev, in-sample, no mission numbers.

## Round 4 (2026-12-07, clarity): points that need Sanzhar's OK

11. **Vehicle imagery is gone; point 10 no longer applies.** The flight view and the "test vehicle" are deleted (D-043). In their place the bench has a thrust gauge: two dials driven by the simulator output, under the caption "Simplified model: no plasma or engine is simulated." (D-044, D-045).
   - *Default assumed:* shown as described.

12. **"Example: a mission to Mars" and its caption need your OK (D-046, D-047).** It is a second display of the bench: the Sun, the orbits of Earth and Mars (radii 1 : 1.524, tilted view), a planned transfer arc and one craft. Only the controller's response is real: plume length = thrust, drift off the arc = thrust error at that moment. Caption, always visible: "Illustrative example. The mission is not simulated; only the controller's response is real." No days, km, speed or fuel anywhere.
   - The one sentence is relative: "B wasted 3.1× as much thrust on corrections as A." It is the ratio of the two total errors (IAE) of the run on screen. On screen it reads "Bars: B wasted 3.1× as much thrust on corrections as A." The line under the view says: "Assumed: wasted thrust is proportional to total error."
   - Questions: (a) is the example acceptable at all (it amends D-014 by Elzhan's order); (b) is "wasted thrust proportional to total error" an acceptable assumption for an illustration (it also counts thrust that came short as waste); (c) is the caption strong enough?
   - *Default assumed:* shown, with the caption and the assumption printed.

13. **The word "thrust" (D-052).** R-08 banned it; Elzhan's brief asks for an engine thrust gauge, so the controlled quantity is now called thrust on every screen, each time under "Simplified model: no plasma or engine is simulated." "Rocket", "spacecraft", "satellite" and "Isp" stay banned.
   - *Default assumed:* "thrust" is used.

14. **Plain names for the controllers and the scores (D-049).** "Legacy controller (unchanged)", "Your own settings", "Computer search (grid)", "Computer search (CEM)", "a classic formula" (analytic PID); IAE = "total error over time", overshoot = "overshoot: how far it swings past the target", saturated steps = "time at full or zero power" (the core counts the steps at either end of the power range). Kp, Ki, Kd appear only behind "advanced" as "push · memory · damping (Kp · Ki · Kd)".
   - Question: is "Legacy controller (unchanged)" a fair name for `legacy_ffp` (one gain from the committed config)? Is "classic formula" fair for the analytic PID?

15. **The verdict line (D-048).** After each practice run the bench prints a verdict (one or two sentences) from the core's own metrics, e.g. "B did better: A's total error was 2.1× as large as B's. Before the disturbance, A swung past the new target 3× as far as B." The second sentence is about the part of the run before the disturbance, because the core measures overshoot and settling only there (ADR-008). The thresholds are presentation choices, not registered ones: under 10% = "About the same"; overshoot under 0.5% on both sides is not compared; under 0.5% on one side reads "barely swung past the new target" (no ratio); under 0.05% reads "did not swing past".
   - Every such line sits under "MOCK · practice data, not the final result" and next to "For this bench, the searches were tuned on these practice runs, with no disturbance. The final test will use unseen runs."
   - Question: is a per-run verdict on practice data acceptable with these labels?

16. **Overview's statement of the study (D-053).** "Two computer searches look for controller settings, each allowed the same number of tries: one checks a fixed grid of settings, the other narrows in round by round (CEM). The question is which one finds better settings." No direction is claimed.
   - Question: is this a fair plain-language statement of the primary contrast (ADR-006)?

17. **Plain names of the eight checks on Results**, e.g. "Test used the unseen data", "Record names the fixed rules and settings", "Files match their fingerprints", "Summary matches the single runs" (the loader's check names are unchanged in code).
   - *Default assumed:* shown as listed in `views/results.py`.

18. **Overview's sentence on why the result can be trusted.** "A search can look good just by memorising its practice runs. So the rules will be fixed in advance, any edit to the results leaves a trace, and the final test will use runs neither search has seen." Future tense, because the test rules and the controller settings are "not yet" fixed. An earlier draft said the results "cannot be quietly edited"; a reviewer called that an overclaim.
   - Question: is "any edit to the results leaves a trace" fair for file fingerprints plus the project's change history?

19. **The nameplate is the one place a non-specialist cannot read** (critique pass 2). The subtitle "A reduced-order, fusion-propulsion-inspired control and optimization study." and "finals deliverable: Tier 1 only" are registered wording (R-07, D-017), so they were left as they are.
   - Suggestion: keep them, or give a plain second line (for example "A study of how to tune a controller, on a simplified model."). Your call and Elzhan's.

20. **Tamper check states the limit of its own check.** Answered by your live-demo checklist (package sanzhar-2026-12-08b): since D-070 the screen follows its five steps and carries its "Say:" sentences and scope word for word (`claims.CHECK_SAY`, `claims.CHECK_SCOPE`). The number-editing step is gone.
   - Open: the checklist's rehearsal items (show machine, reviewer, Form 06 dry run, backups) are for people.

21. **Words for the final test.** The interface calls the one held-out evaluation "one recorded attempt" and keeps "run" for one simulated run of one controller. "Time at full or zero power" stands for the core's saturated-step count, which counts both ends.
   - *Default assumed:* as written.

## Jury mode (2026-12-08, task WIS-13): what it closes and what still needs you

The jury view is now the default (D-057..D-065). It closes or changes these items:

- **Item 7 (status line)**: closed. The line is `Research prototype · no fusion or plasma simulation · controller tuners implemented · experiments pending`, and with a verified final result `... · controller tuners implemented and evaluated on unseen cases`. "finals deliverable: Tier 1 only" is gone from the screen (item 19 keeps the registered title and subtitle). Since the delivery review of 8 December (D-066) the jury view always shows the first form; only the developer view switches.
- **Item 13 ("thrust")**: reversed. The controlled quantity is "output" on every screen; "thrust" is banned again (D-058).
- **Items 12 and 15 (Mars sentence, verdict line)**: in the jury view there is no paired sentence and no "B wasted 3.1× as much" line; one sentence describes one controller's run (D-059). Both stay in the developer view only.
- **Item 3 (which controllers appear)**: in the jury view, only `Legacy controller (unchanged)` and `Your own settings`; the two search-tuned controllers of the practice data appear in the developer view only.
- **MOCK tags**: replaced by `dev split · illustrative · not evidence` and `what-if · illustrative · not evidence`.

New points that need your eye:

22. **The Mars picture and the project's rule against vehicle imagery.** The Mars example draws one small craft on a transfer arc. That conflicts with the rule against vehicle imagery (R-09, D-043). Elzhan decided to keep it as an illustration, with the caption permanently on it: "Illustrative example. The mission is not simulated; only the controller's response is real." It shows no number that compares anything and no mission figure.
   - *Default assumed:* kept as an illustration with the permanent caption. The decision is Elzhan's; object here if it should go.
   - *Update, 8 December (D-067):* the delivery review asks for generic imagery only, so the jury view no longer shows the Mars picture. It stays in the developer view.

23. **This branch is 7 commits behind main.** Its core expects the verification policy `fusionmind-verification-v1` for test manifests; main writes `fusionmind-verification-v2`. A real final-test run written by main's code would therefore be rejected here, and the result screen would stay off (it fails closed) until the branch is rebased on main or merged. Checked in a scratch export of main (`origin/main` at `6de9fde`, read-only `git archive`) with this `dashboard/` copied over it: the dashboard tests and ruff pass there, so the dashboard itself needs no change for main's core.
   - *Default assumed:* rebase or merge before the final test is shown.

24. **`MARGIN` and `FAILURE_CAP` of the result screen** (`backend/results.py`: 0.5 and 5% of the cases) come from the team's rule proposal of 2 December 2026, which is not signed. The decision rule and its four sentences (`results.decide`, `claims.OUTCOME_*`) follow that proposal.
   - Question: do they match the signed rules? They must be checked before a result is shown.
   - *Default assumed:* the values of the proposal.
