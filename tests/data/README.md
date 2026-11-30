# V0.1 golden reference

`legacy_v01_golden.npz` was generated in M1 by running `simulate` directly from the Git blob `2a8c4c058c74faf76645b685edd05c2b7db0c08a:src/fusionmind/model.py`. Each call used the default 80 steps. The source ran on macOS ARM64 with CPython 3.11.18, NumPy 2.4.6, and pandas 3.1.1. The results were stored with `numpy.savez_compressed`.

SHA-256 is `d36397e77b27bd590ae56d707cb38cfc254bbf4ac314c0abfc4f8dd14c4d8b72`. From the repository root, verify it with `shasum -a 256 tests/data/legacy_v01_golden.npz` on macOS or `Get-FileHash -Algorithm SHA256 tests/data/legacy_v01_golden.npz` in PowerShell.

Load the archive with NumPy and `allow_pickle=False`. The `targets` axis is 0 through 100 in increments of 5. The `disturbances` axis is off, then on. The `step`, `target`, `response`, `command`, and `disturbance` arrays are indexed by target, disturbance setting, and step, with shape `(21, 2, 80)`. The response is the post-update value from the legacy API.

The fixture is for the compatibility test T-MOD-01 in M2.
