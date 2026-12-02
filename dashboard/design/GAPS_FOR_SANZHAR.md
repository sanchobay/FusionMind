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
