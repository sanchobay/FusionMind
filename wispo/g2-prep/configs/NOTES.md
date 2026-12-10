# Draft G2 configs — what changed and how to use them

Drafts only. They live here, not in `configs/`. The real files in `configs/` are unchanged.

| Draft file | Change against `main` (`a5df440`) | Source of each value |
|---|---|---|
| `suites/tier1-v1.toml` | `[samples]` gains `tune = 32`, `test = 400`; header comment marked DRAFT | `docs/ADR-007.md` Part B proposal, U-08 tuning batch and U-19 rows |
| `controllers/tier1.toml` | new `[tuning]` table: M, n_T, tuning_seed, ordered batch (step index 0, samples 0–31), nominal, bounds, grid, CEM | Part B, U-08 rows; key names from `src/fusionmind/tuning/workflow.py` (`TuningSettings.read`) |
| `experiments/tier1-v1.toml` | `[bootstrap]` gains `test_resamples = 9999`, `test_seed = 20261203`; E-S gets the six ordered `variants`; header marked DRAFT | Part B, interval and E-S rows; keys from `src/fusionmind/evaluator.py` |
| `configs/parameters/tier1.toml` | **no draft**: values unchanged (Part B: "carry forward checked-in plant/profile parameters"). Only its header comment should become final at G2 (P9) | — |

Every value is marked "draft" in a comment. Nothing was tuned or chosen by the agent; all values are from the
Part B table.

**Checks run on 2026-12-10 (Linux, CPython 3.11.18, venv from `requirements-lock.txt`):**
- `python wispo/g2-prep/tools/check_drafts.py`: the drafts parse with the project's own parsers. Suite
  `tier1-v1`, seed 103, test split 2, samples dev 4 / tune 32 / test 400; tuning M 1000, n_T 32, seed 20261201,
  grid 10×10×10, CEM 50/5/0.25/0.02, nominal 0.2/1.0/2; 32 tuning keys (split 1, step, samples 0–31); test
  schedule 11,200 episodes and 25 paired comparisons (×5 metrics = 125 bootstrap intervals).
- Disposable fixture repo (scratchpad, deleted after use): drafts copied into `configs/`, committed on `main`,
  then `tools/make_prereg_lock.py`, commit, tag, and `python -m fusionmind.cli verify --frozen` passed. After a
  one-line edit of the suite file, it failed with "prereg hash mismatch". No tune or test input was generated.

**SHA-256 of the drafts as written here** (they change as soon as the headers are finalised):

| File | SHA-256 |
|---|---|
| `suites/tier1-v1.toml` | `ee268da165b85ce55cc6a78c5bb2225ab593600802df2045f348311a0622f5f5` |
| `controllers/tier1.toml` | `e8e8b19ba347ae800a4816e1712b749eae1e681bcc5293436fa10c4966349239` |
| `experiments/tier1-v1.toml` | `23e64052b987fd6f6dccdfd3c8b2e6196005bf42e1962eaf2ecb2aad9ecfcdfc` |
| `configs/parameters/tier1.toml` (unchanged, `main`) | `6c139bac7bf512dab27e317a3c0aa0fa6a1315aa62a6474c32270a0965287e9c` |

To use (human, after the decisions in `../02-adr007-partB-and-dev-questions.md`):

```bash
cp wispo/g2-prep/configs/suites/tier1-v1.toml configs/suites/tier1-v1.toml
cp wispo/g2-prep/configs/controllers/tier1.toml configs/controllers/tier1.toml
cp wispo/g2-prep/configs/experiments/tier1-v1.toml configs/experiments/tier1-v1.toml
# edit headers and remove "draft" comments (P9), then:
python wispo/g2-prep/tools/check_drafts.py configs
```
