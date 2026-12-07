"""Results loader: find, verify and parse a committed held-out run (spec §7).

Contract (reuses the repository's own format; nothing new is invented):
``results/<suite>/test/<run_id>/{episodes.csv, summary.json, manifest.json}``
plus ``results/<suite>/test/ATTEMPTS.jsonl``.

States (``ResultsState``):
- ``NO_RESULTS``: no test run is committed -> nothing numeric is shown;
- ``INFRA_ONLY``: the G4-I fallback tag exists and no test run is committed ->
  milestones only, no comparisons;
- ``EVIDENCE``: exactly one test run that passes every check below;
- ``INVALID``: any check fails -> verifier message, no numbers.

Checks run in this order and stop at the first failure (the rest are "not run"):
manifest schema (``provenance.validate_manifest``), split is test,
``code_dirty`` is false, protocol and gains lock hashes present,
``evidence_status`` is ``"test"``, a completed attempt in ``ATTEMPTS.jsonl``
matches the run, ``payload_sha256`` matches the files
(``provenance.verify_payloads``), and ``summary.json`` recomputes from
``episodes.csv`` (``evaluator.make_summary``).

This is NOT ``verify --ancestry`` (it replays tuning and checks Git tags and the
macOS verification environment; it is a human-only protected operation).
The dashboard therefore states which checks it ran. Read-only throughout.
"""

from __future__ import annotations

import csv
import json
import math
import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from fusionmind.config import canonical_json
from fusionmind.evaluator import make_summary
from fusionmind.provenance import validate_manifest, verify_payloads

from .paths import RESULTS_DIR, ROOT, SUITE_VERSION

# G4-I fallback tag name; final tag names are an open question for Sanzhar
# (GAPS_FOR_SANZHAR.md item 4).
INFRA_TAG = "infra-v1"
PRIMARY_BLOCK = "E-P"
PRIMARY_METRIC = "iae"


class ResultsState(StrEnum):
    NO_RESULTS = "NO_RESULTS"
    INFRA_ONLY = "INFRA_ONLY"
    EVIDENCE = "EVIDENCE"
    INVALID = "INVALID"


CHECK_NAMES = (
    "manifest schema_version is 3",
    "split is test",
    "code_dirty is false",
    "protocol and gains lock hashes present",
    "evidence_status is test",
    "attempt completed in ATTEMPTS.jsonl",
    "payload_sha256 matches the files",
    "summary recomputed from episodes.csv",
)


@dataclass(frozen=True)
class Check:
    name: str
    status: str  # "pass", "fail" or "not run"
    detail: str = ""


@dataclass(frozen=True)
class ResultsView:
    state: ResultsState
    run_dir: Path | None = None
    manifest: dict | None = None
    summary: dict | None = None
    rows: tuple[dict, ...] = ()
    checks: tuple[Check, ...] = ()
    message: str = ""

    @property
    def run_id(self) -> str | None:
        return None if self.manifest is None else self.manifest.get("run_id")


class LoaderRefused(ValueError):
    """A path outside the repository's results/ tree was offered to the loader."""


def _inside(path: Path, parent: Path) -> bool:
    path, parent = path.resolve(), parent.resolve()
    return path == parent or parent in path.parents


def git_tag_exists(root: Path, tag: str) -> bool:
    """Read-only check for a Git tag (``git rev-parse``); False if Git is absent."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"],
            cwd=root,
            capture_output=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return out.returncode == 0


def read_rows(run: Path) -> list[dict[str, str]]:
    with (run / "episodes.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def _attempt_completed(journal: Path, manifest: dict) -> str:
    """Return "" if a started+completed pair matches the manifest, else a reason."""
    if not journal.is_file():
        return "ATTEMPTS.jsonl is missing"
    rows = []
    try:
        for line in journal.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                if (
                    isinstance(row, dict)
                    and row.get("attempt_id") == manifest["attempt_id"]
                ):
                    rows.append(row)
    except (
        OSError,
        ValueError,
    ) as exc:  # a cut-off or damaged journal is a failed check
        return f"ATTEMPTS.jsonl cannot be read ({type(exc).__name__})"
    if [row.get("status") for row in rows] != ["started", "completed"]:
        return "no single started/completed pair for this attempt"
    done = rows[1]
    for key in ("run_id", "episode_inputs_sha256", "payload_sha256"):
        if done.get(key) != manifest.get(key):
            return f"completed attempt does not match the manifest ({key})"
    return ""


def _run_checks(run: Path) -> tuple[list[Check], dict | None, dict | None, list]:
    checks: list[Check] = []
    manifest = summary = None
    rows: list = []

    def fail(detail: str) -> tuple[list[Check], None, None, list]:
        checks.append(Check(CHECK_NAMES[len(checks)], "fail", detail))
        checks.extend(Check(name, "not run") for name in CHECK_NAMES[len(checks) :])
        return checks, None, None, []

    def ok(detail: str = "") -> None:
        checks.append(Check(CHECK_NAMES[len(checks)], "pass", detail))

    try:
        manifest = json.loads((run / "manifest.json").read_bytes())
        if not isinstance(manifest, dict):
            raise ValueError("manifest.json is not a JSON object")  # noqa: TRY004 - bad file content, not a wrong argument type.
        validate_manifest(manifest)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return fail(str(exc) or type(exc).__name__)
    ok()
    if manifest["split"] != "test":
        return fail(f"split is {manifest['split']!r}")
    ok()
    if manifest["code_dirty"] is not False:
        return fail("code_dirty is not false")
    ok()
    if not (manifest["protocol_hash"] and manifest["gains_hash"]):
        return fail("protocol or gains lock hash is empty")
    ok()
    if manifest.get("evidence_status") != "test":
        return fail(f"evidence_status is {manifest.get('evidence_status')!r}")
    ok()
    reason = _attempt_completed(run.parent / "ATTEMPTS.jsonl", manifest)
    if reason:
        return fail(reason)
    ok()
    try:
        verify_payloads(run)
    except (OSError, ValueError, KeyError) as exc:
        return fail(str(exc))
    ok()
    try:
        rows = read_rows(run)
        recomputed = canonical_json(make_summary(rows, manifest["summary_settings"]))
        if recomputed + b"\n" != (run / "summary.json").read_bytes():
            return fail("summary.json does not match episodes.csv")
        summary = json.loads((run / "summary.json").read_bytes())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return fail(str(exc))
    ok()
    return checks, manifest, summary, rows


def load_results(
    results_dir: Path = RESULTS_DIR,
    suite_version: str = SUITE_VERSION,
    *,
    repo_root: Path = ROOT,
    allow_outside: bool = False,
) -> ResultsView:
    """Return the results view. ``allow_outside`` exists only for tests."""
    if not allow_outside and not _inside(results_dir, RESULTS_DIR):
        raise LoaderRefused("the loader reads only the repository's results/ folder")
    test_dir = results_dir / suite_version / "test"
    runs = (
        sorted(
            p for p in test_dir.iterdir() if p.is_dir() and not p.name.startswith(".")
        )
        if test_dir.is_dir()
        else []
    )
    if not runs:
        if git_tag_exists(repo_root, INFRA_TAG):
            return ResultsView(ResultsState.INFRA_ONLY)
        return ResultsView(ResultsState.NO_RESULTS)
    if len(runs) > 1:
        return ResultsView(
            ResultsState.INVALID,
            message=f"{len(runs)} test runs found; exactly one held-out run is allowed",
        )
    run = runs[0]
    checks, manifest, summary, rows = _run_checks(run)
    failed = next((c for c in checks if c.status == "fail"), None)
    if failed is not None:
        return ResultsView(
            ResultsState.INVALID,
            run_dir=run,
            checks=tuple(checks),
            message=failed.detail,
        )
    return ResultsView(
        ResultsState.EVIDENCE,
        run_dir=run,
        manifest=manifest,
        summary=summary,
        rows=tuple(rows),
        checks=tuple(checks),
    )


# --------------------------------------------------------------------------
# Presentation helpers for the EVIDENCE state (pure functions of the summary)


def medians(summary: dict, block: str = PRIMARY_BLOCK) -> list[dict]:
    """Per-controller medians over all families of ``block`` (family == None)."""
    out = []
    for agg in summary["aggregates"]:
        if agg["block"] == block and agg["family"] is None:
            out.append({"controller": agg["controller"], "metrics": agg["metrics"]})
    return out


def comparison(
    summary: dict, left: str, right: str, block: str = PRIMARY_BLOCK
) -> dict | None:
    for comp in summary["comparisons"]:
        if comp["block"] == block and comp["contrast"] == [left, right]:
            return comp
    return None


def paired_deltas(
    rows: tuple[dict, ...],
    left: str,
    right: str,
    metric: str = PRIMARY_METRIC,
    block: str = PRIMARY_BLOCK,
) -> list[float]:
    """Paired left-right differences from episodes.csv (both ok; N/A skipped).

    Used for the "worst case" tile. Its exact definition is open
    (GAPS_FOR_SANZHAR.md item 5); this is the largest finite paired difference.
    """
    key_cols = ("variant", "family", "scenario_index", "sample_index")
    sides: dict[str, dict] = {left: {}, right: {}}
    for row in rows:
        if row["block"] == block and row["controller"] in sides:
            sides[row["controller"]][tuple(row[k] for k in key_cols)] = row
    out = []
    for key, lrow in sides[left].items():
        rrow = sides[right].get(key)
        if rrow is None or "N/A" in (lrow[metric], rrow[metric]):
            continue
        if lrow["status"] == "ok" and rrow["status"] == "ok":
            out.append(float(lrow[metric]) - float(rrow[metric]))
    return out


def fmt_bound(value: object, digits: int = 3) -> str:
    """Format a summary number; infinite CI ends are reported as unbounded."""
    if value is None:
        return "N/A"
    if isinstance(value, str):
        return "unbounded" if "unbounded" in value else value
    if isinstance(value, float) and math.isinf(value):
        return "unbounded"
    return f"{value:+.{digits}f}"


@dataclass(frozen=True)
class EvidencePanel:
    """Numbers of the primary contrast C - B2, straight from the verified run."""

    median_delta: object
    ci95: tuple[object, object] | None
    worst_case: float | None
    failures: int
    n: int
    failure_list: tuple[dict, ...] = field(default=())


def evidence_panel(
    view: ResultsView, left: str = "C", right: str = "B2"
) -> EvidencePanel | None:
    if view.state is not ResultsState.EVIDENCE or view.summary is None:
        return None
    comp = comparison(view.summary, left, right)
    if comp is None:
        return None
    m = comp["metrics"][PRIMARY_METRIC]
    ci = m.get("ci95")
    deltas = paired_deltas(view.rows, left, right)
    return EvidencePanel(
        median_delta=m["median_delta"],
        ci95=tuple(ci) if ci else None,
        worst_case=max(deltas) if deltas else None,
        failures=len(m["failure_list"]),
        n=m["n"],
        failure_list=tuple(m["failure_list"]),
    )
