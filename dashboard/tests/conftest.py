"""Fixtures for dashboard tests. Synthetic runs live in pytest's tmp_path only."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest

from dashboard.backend import mode, tamper
from dashboard.backend import results as R
from fusionmind import runtime
from fusionmind.config import canonical_json
from fusionmind.evaluator import KEY_COLUMNS, EpisodeMetrics, make_summary

# Newer cores (G2 fingerprint v2) export the policy name; this branch's core inlines it.
POLICY = getattr(runtime, "POLICY", "fusionmind-verification-v1")

RENAME = {"pid_fixed": "C", "legacy_ffp": "B2"}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _case(row: dict) -> tuple:
    return tuple(row[k] for k in KEY_COLUMNS)


def shifted(shift: float | Callable[[int], float]) -> Callable[[list[dict]], None]:
    """Craft: cross-entropy's tracking error is the grid's plus ``shift``, case by case.

    ``shift`` is one number for every case, or a function of the case's position.
    """

    def craft(rows: list[dict]) -> None:
        grid = {_case(row): row for row in rows if row["controller"] == "B2"}
        mine = [row for row in rows if row["controller"] == "C"]
        for n, row in enumerate(mine):
            delta = shift(n) if callable(shift) else shift
            row["iae"] = repr(float(grid[_case(row)]["iae"]) + delta)

    return craft


def failing(controller: str, count: int = 1) -> Callable[[list[dict]], None]:
    """Craft: the first ``count`` runs of one controller failed, written as the core writes them."""

    def craft(rows: list[dict]) -> None:
        for row in [r for r in rows if r["controller"] == controller][:count]:
            row["status"], row["failure"] = "failed", "non_finite"
            for metric in (*EpisodeMetrics.names, "not_settled"):
                if row[metric] != "N/A":
                    row[metric] = "failed"

    return craft


# One made-up final test per outcome of the decision rule (results.decide), plus
# the two ways to "unclear" a real run is most likely to take. Hand-made numbers
# in pytest's tmp folder: never shown by the app, never written under results/.
OUTCOME_RUNS = {
    "cross-entropy lower": shifted(-2.0),
    "grid lower": shifted(2.0),
    "no practical difference": shifted(0.1),
    "unclear, interval across the margin": shifted(lambda n: 2.0 if n % 2 else -2.0),
    "unclear, failed runs above the cap": failing("C"),
}


def build_synthetic_test_run(
    tmp_path: Path, craft: Callable[[list[dict]], None] | None = None
) -> Path:
    """A test-split-shaped run made from the committed DEV run, in tmp only.

    Rows are relabelled (block E-P, controllers C/B2) and every hash is rebuilt,
    so the loader's EVIDENCE path can be exercised. These are dev numbers in a
    fake wrapper: never shown, never written under results/. ``craft`` may
    rewrite the rows first (see :func:`shifted`, :func:`failing`); the summary
    and the fingerprints are then made from the rewritten rows, with the core's
    own code, so the run is as sound as a real one.
    """
    src = tamper.committed_run()
    with (src / "episodes.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    fields = list(rows[0])
    for row in rows:
        row["block"] = "E-P"
        row["controller"] = RENAME[row["controller"]]
    if craft is not None:
        craft(rows)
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


@pytest.fixture(autouse=True)
def the_view_is_the_default_one(monkeypatch):
    """Every test starts in the jury view, whatever the shell that runs the tests has set."""
    monkeypatch.delenv(mode.ENV, raising=False)


@pytest.fixture
def developer_view(monkeypatch):
    monkeypatch.setenv(mode.ENV, mode.DEVELOPER)


@pytest.fixture
def evidence_results(tmp_path: Path) -> Path:
    return build_synthetic_test_run(tmp_path)


@pytest.fixture
def final_run(tmp_path: Path, monkeypatch):
    """Make the app load one made-up final test: ``final_run(craft)`` returns the loader's view."""

    def load(craft: Callable[[list[dict]], None] | None = None) -> R.ResultsView:
        results = build_synthetic_test_run(tmp_path, craft)
        monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: False)
        view = R.load_results(results, repo_root=tmp_path, allow_outside=True)
        monkeypatch.setattr(R, "load_results", lambda *args, **kwargs: view)
        return view

    return load


@pytest.fixture
def copy_tree():
    return shutil.copytree
