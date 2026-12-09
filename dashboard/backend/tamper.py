"""Tamper check: edit a TEMPORARY COPY of a committed dev run and verify it.

Port of ``stand/tamper.py`` (branch ``wispo/stand-demo``) with the three forger
levels of the A1 mockup. The committed run under ``results/`` is only read;
every edit happens inside ``tempfile.TemporaryDirectory`` which is deleted
when the context exits (also on errors).

Verification is the repository's own check for a dev run, exactly as
``python -m fusionmind.cli verify --summary <dir>`` does it:
``provenance.verify_payloads`` (schema + payload SHA-256), then
``evaluator.make_summary`` recomputed from ``episodes.csv`` and compared
byte-for-byte with ``summary.json``. Between the two, :func:`verify` adds the
load checks the science owner asked for before any practice run is shown:
split "dev", split id 0, ``code_dirty`` false, folder name equal to the run id
(schema version "3" is part of ``verify_payloads``).

"Try to cheat" (:class:`Demonstration`) is the file check of the science
owner's live-demo checklist, one step at a time, in one temporary folder.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import stat
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from fusionmind.config import canonical_json
from fusionmind.evaluator import episode_csv, make_summary
from fusionmind.metrics import EpisodeMetrics
from fusionmind.protocol import digest
from fusionmind.provenance import validate_manifest, verify_payloads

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
    """Same checks as ``fusionmind.cli verify --summary`` for a dev run, plus the load checks.

    Order: the core's ``verify_payloads`` (manifest schema version "3", then the
    fingerprint of each file); the load checks (a practice run: split "dev",
    split id 0; made from saved code; folder named after the run); the summary
    recomputed from the single runs. It stops at the first failure.
    """
    try:
        manifest = verify_payloads(run)
        if manifest["split"] != "dev" or manifest["split_id"] != 0:
            return Verdict(False, "not a practice run: split must be dev, id 0")
        if manifest["code_dirty"] is not False:
            return Verdict(False, "made from unsaved code: code_dirty is not false")
        if run.name != manifest["run_id"]:
            return Verdict(False, "folder name differs from the run id")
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


# --------------------------------------------------------------------------
# "Try to cheat": the file check of the science owner's live-demo checklist
# ("File integrity demonstration review", 8 December 2026), in its order:
#   1. a fresh, unchanged practice copy: it matches the reference;
#   2. a second copy, one newline appended to its episode file: mismatch, and
#      the file is named;
#   3. and 4. the episode file unreadable, then missing: the check cannot
#      finish and says so;
#   5. the copy restored from the original: it matches again.
# Everything happens in one temporary folder. The reference manifest is copied
# into it once, apart from the copies, and never written again; each check
# reads only that folder. The saved run under results/ is only read, to make
# the copies, and its files are fingerprinted at the start and after each step.

EPISODE_FILE = "episodes.csv"
LISTED = ("episodes.csv", "summary.json")  # what a practice run's manifest lists
STEPS = ("unchanged", "newline", "unreadable", "missing", "restored")
COPY_OF_STEP = {
    "unchanged": "copy-1",
    "newline": "copy-2",
    "unreadable": "copy-2",
    "missing": "copy-2",
    "restored": "copy-2",
}
FOLDER_PREFIX = "fusionmind-try-to-cheat-"


@dataclass(frozen=True)
class FileState:
    """One listed file of a copy, compared with its fingerprint in the reference."""

    name: str
    state: str  # "match", "mismatch", "missing" or "unreadable"
    sha256: str | None  # the file's fingerprint as read; None if it could not be read
    recorded: str  # the fingerprint the reference holds for it


def check_files(
    reference: Path, folder: Path
) -> tuple[tuple[FileState, ...], str | None]:
    """Compare each file the reference manifest lists with its fingerprint there.

    The comparison of ``provenance.verify_payloads`` (the core's ``digest`` of
    each listed file against ``payload_sha256``, after ``validate_manifest``),
    with two differences the checklist asks for: the manifest is read from a
    separate reference copy, not from the folder being checked, and every
    listed file is reported, a file that cannot be read included, instead of
    the first mismatch raised. Returns the files and, if the reference itself
    cannot be used, why (then no file is checked).
    """
    try:
        manifest = json.loads(reference.read_bytes())
        validate_manifest(manifest)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return (), "reference unusable"
    if manifest["split"] != "dev" or manifest["split_id"] != 0:
        return (), "reference not a practice run"
    files = []
    for name, expected in manifest["payload_sha256"].items():
        try:
            data = (folder / name).read_bytes()
        except FileNotFoundError:
            files.append(FileState(name, "missing", None, expected))
            continue
        except OSError:  # no read permission, or a folder where the file should be
            files.append(FileState(name, "unreadable", None, expected))
            continue
        got = digest(data)
        state = "match" if got == expected else "mismatch"
        files.append(FileState(name, state, got, expected))
    return tuple(files), None


@dataclass(frozen=True)
class StepOutcome:
    """One step of the demonstration and what the check answered."""

    step: str  # one of STEPS
    copy: str  # the folder of the copy that was checked: "copy-1" or "copy-2"
    files: tuple[FileState, ...]  # every file the reference lists, in its order
    problem: str | None  # why the reference could not be used, if it could not
    how: str  # step "unreadable": "permission" or "folder" (see _make_unreadable)
    reference_sha256: str  # the reference manifest's fingerprint when it was used
    reference_unchanged: bool  # the reference is as it was copied at the start
    saved_unchanged: bool  # the saved run's files are as they were at the start
    folder: Path  # the temporary folder
    folder_deleted: bool  # the temporary folder is gone (after the last step)

    @property
    def finished(self) -> bool:
        """The check gave an answer: the reference was usable and each listed file was read."""
        return self.problem is None and all(
            f.state in ("match", "mismatch") for f in self.files
        )

    @property
    def matches(self) -> bool:
        return self.finished and all(f.state == "match" for f in self.files)

    def file(self, name: str) -> FileState | None:
        return next((f for f in self.files if f.name == name), None)


def _make_unreadable(path: Path) -> str:
    """Take read access to ``path`` away. Returns how: "permission" or "folder".

    Read permission is removed where that stops a read (macOS and Linux, as an
    ordinary user). Where it does not (Windows, or an all-powerful user), a
    folder of the same name takes the file's place, which cannot be read as a
    file either.
    """
    path.chmod(0)
    try:
        with path.open("rb"):
            pass
    except OSError:
        return "permission"
    path.chmod(stat.S_IREAD | stat.S_IWRITE)
    path.unlink()
    path.mkdir()
    return "folder"


def _remove(path: Path) -> None:
    """Delete a file of a copy, or the folder that stands in its place."""
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.chmod(stat.S_IREAD | stat.S_IWRITE)
        path.unlink()


class Demonstration:
    """One run of the checklist's file check, in its own temporary folder.

    :meth:`next_step` does the next step of ``STEPS`` and runs the check; the
    last step deletes the folder. :meth:`close` deletes it at any point (to
    start again). The folder holds ``reference/manifest.json`` (the reference,
    copied once from the saved practice run) and the copies ``copy-1`` and
    ``copy-2`` (the listed files only, so the reference is the one manifest in
    play). One line per step goes to the terminal, as a record for the people
    who rehearse the demonstration: the folder, each file's state and
    fingerprint, the reference's fingerprint.
    """

    def __init__(self, source: Path | None = None) -> None:
        self.source = source or committed_run()
        self.folder: Path | None = None
        self.done: list[StepOutcome] = []
        self._saved: dict[str, str] = {}
        self._reference_sha256 = ""

    @property
    def reference(self) -> Path:
        if self.folder is None:
            raise FileNotFoundError("the demonstration has not started")
        return self.folder / "reference" / "manifest.json"

    @property
    def complete(self) -> bool:
        return len(self.done) == len(STEPS)

    def next_step(self) -> StepOutcome:
        if self.complete:
            raise RuntimeError("every step is done; start again")
        step = STEPS[len(self.done)]
        if step == STEPS[0]:
            self._open()
        elif self.folder is None or not self.reference.is_file():
            raise FileNotFoundError("the temporary folder is gone; start again")
        copy = self.folder / COPY_OF_STEP[step]
        how = self._change(step, copy)
        files, problem = check_files(self.reference, copy)
        reference_sha256 = sha256_file(self.reference)
        saved_unchanged = snapshot_committed(self.source) == self._saved
        deleted = self.close() if step == STEPS[-1] else False
        outcome = StepOutcome(
            step=step,
            copy=copy.name,
            files=files,
            problem=problem,
            how=how,
            reference_sha256=reference_sha256,
            reference_unchanged=reference_sha256 == self._reference_sha256,
            saved_unchanged=saved_unchanged,
            folder=self.folder,
            folder_deleted=deleted,
        )
        self.done.append(outcome)
        _record(outcome)
        return outcome

    def close(self) -> bool:
        """Delete the temporary folder. True when it is gone (or was never made)."""
        if self.folder is None:
            return True
        for path in self.folder.rglob("*"):  # a file left unreadable must not block it
            try:
                path.chmod(stat.S_IRWXU)
            except OSError:
                pass
        shutil.rmtree(self.folder, ignore_errors=True)
        return not self.folder.exists()

    def _open(self) -> None:
        self._saved = snapshot_committed(self.source)
        parent = Path(tempfile.gettempdir())
        if _is_protected(parent):
            raise PermissionError("the temporary folder must not be under results/")
        self.folder = Path(tempfile.mkdtemp(prefix=FOLDER_PREFIX, dir=parent))
        self.reference.parent.mkdir()
        shutil.copyfile(self.source / "manifest.json", self.reference)
        self._reference_sha256 = sha256_file(self.reference)

    def _fresh(self, copy: Path) -> None:
        """Make ``copy`` hold the listed files exactly as saved (the original)."""
        copy.mkdir(exist_ok=True)
        for name in LISTED:
            _remove(copy / name)
            shutil.copyfile(self.source / name, copy / name)

    def _change(self, step: str, copy: Path) -> str:
        episode = copy / EPISODE_FILE
        if step in ("unchanged", "newline", "restored"):
            self._fresh(copy)
        if step == "newline":
            with episode.open("ab") as stream:
                stream.write(b"\n")
        elif step == "unreadable":
            return _make_unreadable(episode)
        elif step == "missing":
            _remove(episode)
        return ""


def _record(out: StepOutcome) -> None:
    """One line on the terminal per step: the record a rehearsal needs."""
    files = "; ".join(
        f"{f.name} {f.state}" + (f" sha256 {f.sha256}" if f.sha256 else "")
        for f in out.files
    )
    print(
        f"[try to cheat] {out.step}: {out.folder / out.copy} | {files or out.problem}"
        f" | reference manifest sha256 {out.reference_sha256}"
        f" {'unchanged' if out.reference_unchanged else 'CHANGED'}"
        f" | saved run {'unchanged' if out.saved_unchanged else 'CHANGED'}"
        + (" | temporary folder deleted" if out.folder_deleted else ""),
        file=sys.stderr,
        flush=True,
    )
