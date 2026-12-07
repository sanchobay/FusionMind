"""Tamper check: edit a TEMPORARY COPY of a committed dev run and verify it.

Port of ``stand/tamper.py`` (branch ``wispo/stand-demo``) with the three forger
levels of the A1 mockup. The committed run under ``results/`` is only read;
every edit happens inside ``tempfile.TemporaryDirectory`` which is deleted
when the context exits (also on errors).

Verification is the repository's own check for a dev run, exactly as
``python -m fusionmind.cli verify --summary <dir>`` does it:
``provenance.verify_payloads`` (schema + payload SHA-256), then
``evaluator.make_summary`` recomputed from ``episodes.csv`` and compared
byte-for-byte with ``summary.json``.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from fusionmind.config import canonical_json
from fusionmind.evaluator import episode_csv, make_summary
from fusionmind.metrics import EpisodeMetrics
from fusionmind.provenance import verify_payloads

from .paths import RESULTS_DIR, ROOT, SUITE_VERSION

RUN_FILES = ("episodes.csv", "summary.json", "manifest.json")
EDITABLE_COLUMNS = EpisodeMetrics.names  # every metric feeds summary.json

# How hard the forger tries (wording from the A1 mockup).
FORGER_LEVELS = (
    "Edit the number only",
    "Also rewrite summary.json",
    "Also rewrite the hashes in manifest.json",
)


@lru_cache(maxsize=1)
def committed_run() -> Path:
    """The single committed dev run (read-only source of the copy)."""
    dev = RESULTS_DIR / SUITE_VERSION / "dev"
    runs = sorted(
        p for p in dev.iterdir() if p.is_dir() and (p / "manifest.json").is_file()
    )
    if not runs:
        raise FileNotFoundError("no committed dev run under results/")
    return runs[-1]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _is_protected(path: Path) -> bool:
    path = path.resolve()
    protected = RESULTS_DIR.resolve()
    return path == protected or protected in path.parents


@contextmanager
def temporary_copy(source: Path | None = None) -> Iterator[Path]:
    """Copy the committed run into a fresh temp dir; remove it afterwards."""
    source = source or committed_run()
    with tempfile.TemporaryDirectory(
        prefix="fusionmind-m6-", ignore_cleanup_errors=True
    ) as tmp:
        copy = Path(tmp) / source.name
        copy.mkdir()
        for name in RUN_FILES:
            shutil.copyfile(source / name, copy / name)
        yield copy


def read_rows(run: Path) -> list[dict[str, str]]:
    with (run / "episodes.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def edit_cell(run: Path, row: int, column: str, value: str) -> str:
    """Replace one metric cell in the copy's episodes.csv; return the old value."""
    if column not in EDITABLE_COLUMNS:
        raise ValueError(f"column {column!r} is not an editable metric")
    if _is_protected(run):
        raise PermissionError("refusing to edit anything under results/")
    rows = read_rows(run)
    if not 0 <= row < len(rows):
        raise IndexError(f"row must be in [0, {len(rows) - 1}]")
    old = rows[row][column]
    rows[row][column] = value
    # Same serializer the evaluator used to write the committed file.
    (run / "episodes.csv").write_bytes(episode_csv(rows))
    return old


def _rewrite_hash(run: Path, name: str) -> None:
    manifest = json.loads((run / "manifest.json").read_bytes())
    manifest["payload_sha256"][name] = sha256_file(run / name)
    (run / "manifest.json").write_bytes(canonical_json(manifest) + b"\n")


def cover_tracks(run: Path, level: int) -> None:
    """Apply the forger's extra steps for ``FORGER_LEVELS[level]``."""
    if not 0 <= level < len(FORGER_LEVELS):
        raise ValueError("unknown forger level")
    if _is_protected(run):
        raise PermissionError("refusing to edit anything under results/")
    if level >= 1:
        manifest = json.loads((run / "manifest.json").read_bytes())
        summary = make_summary(read_rows(run), manifest["summary_settings"])
        (run / "summary.json").write_bytes(canonical_json(summary) + b"\n")
    if level >= 2:
        _rewrite_hash(run, "episodes.csv")
        _rewrite_hash(run, "summary.json")


@dataclass(frozen=True)
class Verdict:
    ok: bool
    message: str


def verify(run: Path) -> Verdict:
    """Same checks as ``fusionmind.cli verify --summary`` for a dev run."""
    try:
        manifest = verify_payloads(run)
        if manifest["split"] != "dev":
            return Verdict(False, "the tamper demo verifies dev runs only")
        summary = make_summary(read_rows(run), manifest["summary_settings"])
        if canonical_json(summary) + b"\n" != (run / "summary.json").read_bytes():
            return Verdict(False, "summary does not match episodes.csv")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        return Verdict(False, str(exc))
    return Verdict(True, "payload hashes match · summary recomputes")


def differs_from_committed(run: Path, source: Path | None = None) -> list[str]:
    """Files of the copy whose bytes differ from the committed run."""
    source = source or committed_run()
    return [n for n in RUN_FILES if (run / n).read_bytes() != (source / n).read_bytes()]


def snapshot_committed(source: Path | None = None) -> dict[str, str]:
    """SHA-256 of each committed file, to prove they were never changed."""
    source = source or committed_run()
    return {name: sha256_file(source / name) for name in RUN_FILES}


def committed_run_is_clean(source: Path | None = None) -> bool | None:
    """Read-only Git check that the committed run matches HEAD (None if unknown)."""
    source = source or committed_run()
    try:
        out = subprocess.run(
            ["git", "status", "--porcelain", "--", str(source)],
            cwd=ROOT,
            capture_output=True,
            check=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() == b""


@dataclass(frozen=True)
class TamperOutcome:
    row: int
    column: str
    old_value: str
    new_value: str
    level: int
    untouched: Verdict
    edited: Verdict
    sha_before: str
    sha_after: str
    differs: tuple[str, ...]
    committed_unchanged: bool
    temp_deleted: bool


def run_tamper(row: int, column: str, value: str, level: int) -> TamperOutcome:
    """Whole demo in one call: copy, verify untouched, edit, cover, verify, clean."""
    before = snapshot_committed()
    with temporary_copy() as clean_copy:
        untouched = verify(clean_copy)
    with temporary_copy() as copy:
        temp_root = copy.parent
        sha_before = sha256_file(copy / "episodes.csv")
        old = edit_cell(copy, row, column, value)
        cover_tracks(copy, level)
        edited = verify(copy)
        sha_after = sha256_file(copy / "episodes.csv")
        differs = tuple(differs_from_committed(copy))
    return TamperOutcome(
        row=row,
        column=column,
        old_value=old,
        new_value=value,
        level=level,
        untouched=untouched,
        edited=edited,
        sha_before=sha_before,
        sha_after=sha_after,
        differs=differs,
        committed_unchanged=snapshot_committed() == before,
        temp_deleted=not temp_root.exists(),
    )


def row_choices() -> list[tuple[int, str]]:
    """Editable rows as (row index, mockup-style label).

    Only ``legacy_ffp`` rows are offered, so the hand-set ``pid_fixed`` harness
    gains are never put on screen (FR-T1-02). Label example:
    ``row 0 · step · dev sample A · legacy_ffp``.
    """
    out = []
    for i, r in enumerate(read_rows(committed_run())):
        if r["controller"] != "legacy_ffp":
            continue
        letter = chr(ord("A") + int(r["sample_index"]))
        out.append(
            (i, f"row {i} · {r['family']} · dev sample {letter} · {r['controller']}")
        )
    return out


def cell(row: int, column: str) -> str:
    return read_rows(committed_run())[row][column]
