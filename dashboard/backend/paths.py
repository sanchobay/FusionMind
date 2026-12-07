"""Repository paths used by the dashboard (read-only)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE_VERSION = "tier1-v1"
SUITE_PATH = ROOT / "configs" / "suites" / f"{SUITE_VERSION}.toml"
PARAMETERS_PATH = ROOT / "configs" / "parameters" / "tier1.toml"
CONTROLLERS_PATH = ROOT / "configs" / "controllers" / "tier1.toml"
RESULTS_DIR = ROOT / "results"
PROTECTED_DIRS = (ROOT / "results", ROOT / "protocol")
