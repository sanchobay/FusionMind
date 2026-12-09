"""Results loader: find, verify and parse a committed held-out run (spec §7).

Contract (reuses the repository's own format; nothing new is invented):
``results/<suite>/test/<run_id>/{episodes.csv, summary.json, manifest.json}``
plus ``results/<suite>/test/ATTEMPTS.jsonl``.

States (``ResultsState``):
- ``NO_RESULTS``: no test run is committed -> nothing numeric is shown;
- ``INFRA_ONLY``: the G4-I fallback tag exists and no test run is committed ->
  milestones only, no comparisons;
- ``EVIDENCE``: exactly one test run that passes every check below and holds
  the primary comparison;
- ``INVALID``: any check fails -> verifier message, no numbers.

The state is the dashboard's one switch for a result: with ``EVIDENCE`` the
result screen appears, the status line changes and the Overview's last row
reads "run"; with anything else none of that happens. No setting does it.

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

The result itself is one comparison (:func:`primary`): cross-entropy search
against the equal-budget grid search, tracking error only, read from the
verified ``summary.json`` and put into one of four sentences by :func:`decide`.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
from dataclasses import dataclass, field
from enum import StrEnum
from functools import lru_cache
from pathlib import Path

from fusionmind.config import canonical_json
from fusionmind.evaluator import make_summary
from fusionmind.provenance import validate_manifest, verify_payloads

from .paths import RESULTS_DIR, ROOT, SUITE_VERSION

# G4-I fallback tag name; final tag names are an open question for Sanzhar
# (GAPS_FOR_SANZHAR.md item 4).
INFRA_TAG = "infra-v1"
# The primary comparison in the summary of a final-test run: block E-P, variant
# "0", cross-entropy search (C) minus the equal-budget grid search (B2), metric
# IAE (tracking error). A negative difference favours cross-entropy search.
PRIMARY_BLOCK = "E-P"
PRIMARY_VARIANT = "0"
PRIMARY_CONTRAST = ("C", "B2")
PRIMARY_METRIC = "iae"

# The decision rule of the final comparison (see :func:`decide`).
# from the team's rule proposal of 2 December 2026; check against the signed rules before the result is shown
# MARGIN: a difference in tracking error inside it is no practical difference.
# FAILURE_CAP: a search may fail in at most this share of the cases.
MARGIN = 0.5
FAILURE_CAP = 0.05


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


JOURNAL = "ATTEMPTS.jsonl"
RUN_FILES = ("manifest.json", "episodes.csv", "summary.json")
NO_PRIMARY = "summary holds no primary comparison"


def _fingerprint(run: Path) -> str:
    """SHA-256 over every byte the checks read: the run's three files and the journal."""
    digest = hashlib.sha256()
    for path in (*(run / name for name in RUN_FILES), run.parent / JOURNAL):
        try:
            data = path.read_bytes()
        except OSError:
            data = b""
            digest.update(b"missing ")
        digest.update(f"{path.name} {len(data)} ".encode())
        digest.update(data)
    return digest.hexdigest()


@lru_cache(maxsize=4)
def _checked(
    run: Path,
    fingerprint: str,  # unused in the body: it is the cache key (other bytes, other answer)
) -> tuple[list[Check], dict | None, dict | None, list]:
    """The checks of one run, done once per content.

    The page reruns on every click and the summary check resamples the paired
    cases, so the answer is kept for as long as the files are byte for byte the
    same. Any change to them is a new fingerprint and a fresh run of the checks.
    """
    return _run_checks(run)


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
    reason = _attempt_completed(run.parent / JOURNAL, manifest)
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
    checks, manifest, summary, rows = _checked(run, _fingerprint(run))
    failed = next((c for c in checks if c.status == "fail"), None)
    if failed is not None:
        return ResultsView(
            ResultsState.INVALID,
            run_dir=run,
            checks=tuple(checks),
            message=failed.detail,
        )
    if primary(summary) is None:
        # a sound record with nothing to show: no result screen, no "evaluated"
        return ResultsView(
            ResultsState.INVALID,
            run_dir=run,
            checks=tuple(checks),
            message=NO_PRIMARY,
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


# --------------------------------------------------------------------------
# The result: the primary comparison and its one sentence


class Outcome(StrEnum):
    CROSS_ENTROPY = "cross-entropy search lower"
    GRID = "grid search lower"
    NO_DIFFERENCE = "no practical difference"
    UNCLEAR = "unclear"


def _finite(value: object) -> bool:
    """A real number. Not None (missing), not a string such as "-unbounded" or "+inf"."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def decide(
    n: int,
    low: object,
    high: object,
    ce_only_failed: int,
    grid_only_failed: int,
    both_failed: int,
    *,
    margin: float = MARGIN,
    cap: float = FAILURE_CAP,
) -> tuple[Outcome, str]:
    """The outcome of the final comparison, and one plain line when it is "unclear".

    ``low`` and ``high`` are the ends of the 95% interval of the median paired
    difference in tracking error, cross-entropy minus grid. Tested in this
    order (c: cases where only cross-entropy search failed, b: only the grid
    search, j: both; the cap is a share of the n cases):

    1. c + j or b + j above the cap -> unclear (the line names the search);
    2. an end of the interval missing or unbounded -> unclear;
    3. high < -margin and c <= b -> cross-entropy search gave lower error;
    4. low > +margin and b <= c -> the grid search gave lower error;
    5. low > -margin and high < +margin -> no practical difference;
    6. anything else -> unclear.
    """
    c, b, j = ce_only_failed, grid_only_failed, both_failed
    share = f"{cap:.0%}"
    allowed = (
        cap * n
    )  # exactly at the cap is allowed, whatever the rounding of the product
    over = [
        name
        for name, failed in (
            ("Cross-entropy search", c + j),
            ("The grid search", b + j),
        )
        if failed > allowed and not math.isclose(failed, allowed)
    ]
    if len(over) == 2:
        return (
            Outcome.UNCLEAR,
            f"Both searches failed in more than {share} of the cases.",
        )
    if over:
        return (
            Outcome.UNCLEAR,
            f"{over[0]} failed in more than {share} of the cases.",
        )
    if not (_finite(low) and _finite(high)):
        return Outcome.UNCLEAR, "The 95% interval of the difference has no finite end."
    if high < -margin and c <= b:
        return Outcome.CROSS_ENTROPY, ""
    if low > margin and b <= c:
        return Outcome.GRID, ""
    if low > -margin and high < margin:
        return Outcome.NO_DIFFERENCE, ""
    if high < -margin or low > margin:
        return (
            Outcome.UNCLEAR,
            "The interval lies on one side, but the failed runs point the other way.",
        )
    return (
        Outcome.UNCLEAR,
        f"The 95% interval of the difference lies partly inside ±{margin:g} and partly outside.",
    )


@dataclass(frozen=True)
class Primary:
    """The primary comparison of a final-test run, as its summary holds it.

    Nothing here is computed by the dashboard except ``outcome`` and ``reason``
    (:func:`decide`). ``median_delta`` and the interval ends are numbers,
    ``None`` (missing) or the core's strings ("-inf", "+unbounded"): a failed
    run counts as an infinitely worse case, it is not left out. Cases where the
    metric does not apply are not in ``n``; ``omitted_na`` counts them.
    """

    n: int
    median_delta: object
    low: object
    high: object
    ce_only_failed: int
    grid_only_failed: int
    both_failed: int
    omitted_na: int
    outcome: Outcome
    reason: str


def primary(summary: dict | None) -> Primary | None:
    """The primary comparison from a summary, or None when it is not there.

    It is the summary's own paired comparison. A paired difference is never
    derived here from the two searches' pooled medians.
    """
    if not isinstance(summary, dict):
        return None
    found = [
        comp
        for comp in summary.get("comparisons") or ()
        if isinstance(comp, dict)
        and comp.get("block") == PRIMARY_BLOCK
        and comp.get("variant") == PRIMARY_VARIANT
        and comp.get("contrast") == list(PRIMARY_CONTRAST)
    ]
    if len(found) != 1:
        return None
    try:
        m = found[0]["metrics"][PRIMARY_METRIC]
        failures = m["failures"]
        counts = (
            m["n"],
            failures["left_only_failed"],
            failures["right_only_failed"],
            failures["both_failed"],
            m["omitted_na"],
        )
        interval = m["ci95"]
        median = m["median_delta"]
    except (KeyError, TypeError):
        return None
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in counts):
        return None
    n, c, b, j, omitted = counts
    low, high = (
        interval if isinstance(interval, list) and len(interval) == 2 else (None, None)
    )
    outcome, reason = decide(n, low, high, c, b, j)
    return Primary(n, median, low, high, c, b, j, omitted, outcome, reason)
