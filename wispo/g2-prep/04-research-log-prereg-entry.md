# DRAFT — RESEARCH_LOG pre-registration entry (TRD §7.6 step 1)

Prepared 2026-12-10 by Claude Code. Append the entry below to `docs/RESEARCH_LOG.md`, above
"Template for future entries", in the G2 PR, after the decisions in `01-…` and `02-…` are recorded.
Replace every `<…>` value and remove "draft" marks, which must not appear in the final entry. Blank
lines (`______`) are for the teammates themselves. The agent does not fill them.

---

## <YYYY-MM-DD> (Asia/Almaty) — Pre-registration of tier1-v1 (G2 protocol freeze)

- **Type:** pre-registration.
- **Research question (U-07 / ADR-007 Part B, transcribed from `docs/ADR-007.md`):** full-horizon IAE on
  the true pre-update output, primary E-P contrast C−B2, lower median of all paired differences. B1 and
  legacy_ffp are references; mean IAE is the shared tuning objective. Hypothesis: C improves tracking by
  a practically important amount while meeting the failure conditions of the exact outcome rule.
  `<copy the final adopted wording verbatim if the adoption PR changes it>`
- **Source(s) (register IDs, verified only):**
  - C-05: B1 baseline (status in `docs/citations.toml`: verified, Sanzhar Kuralbay, 2026-11-25);
  - C-18: cross-entropy method for C (verified, Sanzhar Kuralbay, 2026-11-25);
  - C-20: scoped paired / group-wise bootstrap method (C-20.1–C-20.3 verified by Sanzhar Kuralbay,
    2026-12-07; checked copy confirmed 2026-12-08). Use only after the adoption PR (`03-…`) is merged.
  - Not cited as support: C-09 (unverified, optional background after adoption); C-04 (unverified,
    only needed if metric definitions are cited).
- **Assumptions (ADR-005 tags):**
  - [S] Tuning budget M = 1000 objective evaluations per method; grid 10×10×10; CEM population 50,
    elites 5, σ0 = 0.25, σmin = 0.02; tuning seed 20261201.
  - [S] Tuning batch n_T = 32: step profile index 0, tune samples 0–31; tune split id 1.
  - [S] Gain bounds Kp [0.05, 2.5], Ki [0, 0.6], Kd [0, 2.0]; C_nom nominal plant α = 0.20, K = 1.0, d = 2.
  - [S] Test size 400 cases per family (step primary, pulse supplementary); suite seed 103; test split id 2.
  - [S] E-S variants α 0.15 / 0.25, K 0.8 / 1.2, d 0 / 3.
  - [S] Bootstrap B = 9999, seed 20261203; lower-median statistic, failure encoding and inverted-CDF
    quantile, as listed under "FusionMind choices [S]" in the 2026-12-02 C-20 entry.
  - [S] Margin δ = 0.5 IAE; failure-rate cap 5 % (20 of 400); outcome rule = ADR-007 Part B rules 1–6
    `<as decided in P2–P5>`.
  - Plant and profile parameters, and the legacy reference gain: carried forward unchanged in
    `configs/parameters/tier1.toml`, with the evidence tag recorded per parameter in that file.
- **Experiment configuration:**
  - suite: `tier1-v1`, `configs/suites/tier1-v1.toml` sha256 `<from lock>`;
  - parameters `configs/parameters/tier1.toml` sha256 `<from lock>`; controllers
    `configs/controllers/tier1.toml` sha256 `<from lock>`; experiments `configs/experiments/tier1-v1.toml`
    sha256 `<from lock>`; `<optional: src/fusionmind_devanalysis/decision.py sha256>`;
  - `code_commit` `<40-hex>`; `verification_environment_sha256` `<64-hex from verify --environment on
    the recorded Mac>`; lock `protocol/tier1-v1.prereg.toml` sha256 `<sha256sum of the lock>`; tag
    `tier1-v1-prereg` → `<commit>`;
  - seeds: suite 103, tuning 20261201, bootstrap 20261203; split ids tune 1, test 2;
  - `run_id`: not applicable (no run at step 1).
- **Operator checks before the freeze:** the operator `______` states that they have not generated,
  read or viewed any tune (split 1) or test (split 2) episode of tier1-v1, and that split id 2 is not used
  by another protocol version (`git tag -l '*-prereg'` → `<output>`). Date: ______.
- **Environment evidence:** TRD §7.3 (as adopted in PR #<n>): preserved artifacts and their SHA-256
  list at `<path>`; offline rebuild in `<dir>`; fresh-process fingerprint `<64-hex>` equal to the lock
  value; synthetic-fixture comparison `<result>`.
- **Observation:** not applicable (pre-registration; no tune or test data exist).
- **Interpretation:** not applicable.
- **Limitations (to be stated in materials):**
  - One tuning batch (n_T = 32, a single step profile): gains are tuned for that batch, and transfer to
    other profiles is what the test blocks measure.
  - The power of 400 pairs and the exact coverage of the stratified bootstrap interval for this design are
    not established (see the C-20 entry). An inconclusive outcome is a reportable result.
  - The canonical environment is one recorded MacBook and its macOS build. Cross-platform numerical
    equality is not claimed.
  - Procedural safeguards only (TRD §7.6): they prevent accidental early access, not deliberate access.
- **G2 sign-off (IMPLEMENTATION_PLAN §1.2; the teammates fill in this record themselves):**
  - Sanzhar Kuralbay — form (written / verbal, as reported by …): ______ ; items: ______ ; date: ______
  - Yelzhan — form: ______ ; items: ______ ; date: ______
- **Status:** G2 `<to be written by the humans after sign-off>`; G2b pending; no tune or test data accessed.
