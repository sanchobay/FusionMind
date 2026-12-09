"""Fixtures for dashboard tests. Synthetic runs live in pytest's tmp_path only."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
from pathlib import Path

import pytest

from dashboard.backend import results as R
from dashboard.backend import tamper
from fusionmind import runtime
from fusionmind.config import canonical_json
from fusionmind.evaluator import make_summary

# Newer cores (G2 fingerprint v2) export the policy name; this branch's core inlines it.
POLICY = getattr(runtime, "POLICY", "fusionmind-verification-v1")

RENAME = {"pid_fixed": "C", "legacy_ffp": "B2"}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_synthetic_test_run(tmp_path: Path) -> Path:
    """A test-split-shaped run made from the committed DEV run, in tmp only.

    Rows are relabelled (block E-P, controllers C/B2) and every hash is rebuilt,
    so the loader's EVIDENCE path can be exercised. These are dev numbers in a
    fake wrapper: never shown, never written under results/.
    """
    src = tamper.committed_run()
    with (src / "episodes.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    fields = list(rows[0])
    for row in rows:
        row["block"] = "E-P"
        row["controller"] = RENAME[row["controller"]]
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    episodes = buf.getvalue().encode("utf-8")
    manifest = json.loads((src / "manifest.json").read_bytes())
    settings = dict(manifest["summary_settings"], contrasts={"E-P": [["C", "B2"]]})
    summary = canonical_json(make_summary(rows, settings)) + b"\n"
    run_id = "tier1-v1__test__SYNTHETIC"
    manifest.update(
        run_id=run_id,
        split="test",
        split_id=2,
        blocks=["E-P"],
        evidence_status="test",
        code_dirty=False,
        summary_settings=settings,
        attempt_id="attempt-synthetic",
        protocol_lock="synthetic",
        protocol_hash="0" * 64,
        gains_lock="synthetic",
        gains_hash="1" * 64,
        payload_sha256={"episodes.csv": _sha(episodes), "summary.json": _sha(summary)},
        verification_environment={
            "policy": POLICY,
            "python_version": manifest["python"],
            "numpy_version": manifest["packages"]["numpy"],
            "pandas_version": manifest["packages"]["pandas"],
        },
    )
    results = tmp_path / "results"
    run = results / "tier1-v1" / "test" / run_id
    run.mkdir(parents=True)
    (run / "episodes.csv").write_bytes(episodes)
    (run / "summary.json").write_bytes(summary)
    (run / "manifest.json").write_bytes(canonical_json(manifest) + b"\n")
    journal = [
        {"attempt_id": "attempt-synthetic", "status": "started"},
        {
            "attempt_id": "attempt-synthetic",
            "status": "completed",
            "run_id": run_id,
            "episode_inputs_sha256": manifest["episode_inputs_sha256"],
            "payload_sha256": manifest["payload_sha256"],
        },
    ]
    (run.parent / "ATTEMPTS.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in journal), encoding="utf-8"
    )
    return results


@pytest.fixture(autouse=True)
def held_out_run_is_never_read(monkeypatch):
    """Tests do not open results/<suite>/test (AGENTS.md: human permission only).

    Today that folder does not exist. Once a held-out run is committed, a call
    that would read it gets the NO_RESULTS view instead; only the folder's
    existence is checked. Loader tests use synthetic runs under tmp_path.
    """
    real = R.load_results

    def guarded(results_dir: Path = R.RESULTS_DIR, *args, **kwargs):
        root = R.RESULTS_DIR
        if (
            Path(results_dir).resolve() == root.resolve()
            and (root / R.SUITE_VERSION / "test").exists()
        ):
            return R.ResultsView(R.ResultsState.NO_RESULTS)
        return real(results_dir, *args, **kwargs)

    monkeypatch.setattr(R, "load_results", guarded)


@pytest.fixture
def evidence_results(tmp_path: Path) -> Path:
    return build_synthetic_test_run(tmp_path)


@pytest.fixture
def copy_tree():
    return shutil.copytree
