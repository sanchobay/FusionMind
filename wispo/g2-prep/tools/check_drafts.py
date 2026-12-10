"""Parse G2 draft configs with FusionMind's own parsers. Reads no split and samples nothing.

Usage (repository root, project venv):
    python wispo/g2-prep/tools/check_drafts.py [CONFIG_DIR]

CONFIG_DIR defaults to wispo/g2-prep/configs. Pass "configs" after the drafts were copied into
place to check the real files before the G2 commit. Only configuration parsing and EpisodeKey
construction run here; no episode inputs of any split are generated.
"""

from __future__ import annotations

import hashlib
import sys
import tomllib
from pathlib import Path

from fusionmind.config import parse_tier1_config
from fusionmind.evaluator import _tuning_batch, load_blocks
from fusionmind.scenarios.suite import parse_suite
from fusionmind.tuning.workflow import TuningSettings

FILES = ("suites/tier1-v1.toml", "controllers/tier1.toml", "experiments/tier1-v1.toml")


def main(argv: list[str]) -> int:
    root = Path.cwd()
    drafts = root / (argv[1] if len(argv) > 1 else "wispo/g2-prep/configs")
    params = parse_tier1_config((root / "configs/parameters/tier1.toml").read_bytes())
    suite = parse_suite((drafts / FILES[0]).read_bytes(), params)
    samples = dict(suite.samples)
    print(f"suite {suite.version}: seed {suite.suite_seed}, test_split_id")
    print(f"  {suite.test_split_id}, samples {samples}")
    controls = tomllib.loads((drafts / FILES[1]).read_text(encoding="utf-8"))
    tuning = TuningSettings.read(controls["tuning"])
    print(f"tuning: M {tuning.M}, n_T {tuning.n_T}, seed {tuning.tuning_seed}")
    print(f"  {tuning.grid}\n  {tuning.cem}\n  {tuning.nominal}")
    experiment = tomllib.loads((drafts / FILES[2]).read_text(encoding="utf-8"))
    tune_blocks = load_blocks(experiment, suite, "tune")
    batch = _tuning_batch(suite, tune_blocks[0], controls["tuning"])
    print(f"tuning batch: {len(batch)} keys, {batch[0][1]} .. {batch[-1][1]}")
    test_blocks = load_blocks(experiment, suite, "test")
    episodes = comparisons = 0
    for block in test_blocks:
        per_variant = len(block.controllers) * samples["test"] * len(block.families)
        episodes += len(block.variants) * per_variant
        comparisons += len(block.variants) * len(block.contrasts)
        print(f"  {block.id}: {block.controllers}, variants {len(block.variants)}")
    bootstrap = experiment["bootstrap"]
    print(f"test: {episodes} episodes, {comparisons} comparisons x 5 metrics")
    print(
        f"bootstrap: {bootstrap['test_resamples']} resamples, seed {bootstrap['test_seed']}"
    )
    for name in FILES:
        digest = hashlib.sha256((drafts / name).read_bytes()).hexdigest()
        print(f"sha256 {name}: {digest}")
    print("OK: drafts parse with the project's parsers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
