"""Live tamper demo: temp copy only; committed run never changes."""

from __future__ import annotations

import hashlib
import json
import shutil
import time

import pytest

from dashboard.backend import claims, tamper


@pytest.mark.parametrize(("level", "passes"), [(0, False), (1, False), (2, True)])
def test_forger_levels(level, passes):
    row, _ = tamper.row_choices()[0]
    old = float(tamper.cell(row, "iae"))
    out = tamper.run_tamper(row, "iae", f"{old * 0.5:.6g}", level)
    assert out.untouched.ok
    assert out.edited.ok is passes
    assert out.committed_unchanged and out.temp_deleted
    assert out.sha_before != out.sha_after
    if passes:  # internal check fooled, but the files differ from the committed run
        assert set(out.differs) == set(tamper.RUN_FILES)


def test_only_legacy_rows_offered():
    rows = tamper.read_rows(tamper.committed_run())
    assert all(rows[i]["controller"] == "legacy_ffp" for i, _ in tamper.row_choices())


def test_edit_refuses_results_tree():
    with pytest.raises((PermissionError, ValueError)):
        tamper.edit_cell(tamper.committed_run(), 0, "iae", "1")


# ---- "Try to cheat": the checklist's file check, step by step ----------------------


def _states(out: tamper.StepOutcome) -> dict[str, str]:
    return {f.name: f.state for f in out.files}


def test_the_demonstration_follows_the_checklist(capsys):
    """Unchanged copy, one newline, unreadable, missing, restored: in that order, against one reference."""
    saved = tamper.snapshot_committed()
    run = tamper.committed_run()
    reference = tamper.sha256_file(run / "manifest.json")
    demo = tamper.Demonstration()
    outs = [demo.next_step() for _ in tamper.STEPS]
    assert demo.complete and [o.step for o in outs] == list(tamper.STEPS)
    assert [o.copy for o in outs] == ["copy-1"] + ["copy-2"] * 4
    first, newline, unreadable, missing, restored = outs
    both = {"episodes.csv": "match", "summary.json": "match"}
    assert first.matches and _states(first) == both
    # one newline at the end of the episode file: its fingerprint, and only its, no longer matches
    assert newline.finished and not newline.matches
    assert _states(newline) == {"episodes.csv": "mismatch", "summary.json": "match"}
    episode = newline.file("episodes.csv")
    edited = (run / "episodes.csv").read_bytes() + b"\n"
    assert episode.sha256 == hashlib.sha256(edited).hexdigest()
    assert episode.recorded == tamper.sha256_file(run / "episodes.csv")
    # a file that cannot be read, then a missing one: no answer, and no match
    assert not unreadable.finished and not unreadable.matches
    assert _states(unreadable)["episodes.csv"] == "unreadable"
    assert unreadable.how in ("permission", "folder")
    assert not missing.finished and _states(missing)["episodes.csv"] == "missing"
    # restored from the original: a match again
    assert restored.matches and _states(restored) == both
    # one reference, kept apart and unchanged: the saved run's manifest
    assert all(o.reference_sha256 == reference and o.reference_unchanged for o in outs)
    # the saved run was only read; the last step deletes the temporary folder
    assert all(o.saved_unchanged for o in outs) and tamper.snapshot_committed() == saved
    assert restored.folder_deleted and not restored.folder.exists()
    assert not any(o.folder_deleted for o in outs[:-1])
    assert not tamper._is_protected(restored.folder)
    # one line per step on the terminal: the record a rehearsal needs
    lines = [
        line
        for line in capsys.readouterr().err.splitlines()
        if line.startswith("[try to cheat]")
    ]
    assert len(lines) == len(tamper.STEPS)
    assert all(reference in line for line in lines)
    assert episode.sha256 in lines[1] and "temporary folder deleted" in lines[-1]


def test_the_copies_hold_only_the_listed_files_and_the_reference_stays_apart():
    demo = tamper.Demonstration()
    demo.next_step()
    demo.next_step()
    folder = demo.folder
    try:
        assert sorted(p.name for p in folder.iterdir()) == [
            "copy-1",
            "copy-2",
            "reference",
        ]
        for copy in ("copy-1", "copy-2"):
            assert sorted(p.name for p in (folder / copy).iterdir()) == sorted(
                tamper.LISTED
            )
        assert [p.name for p in (folder / "reference").iterdir()] == ["manifest.json"]
    finally:
        assert demo.close() and not folder.exists()


def test_start_again_deletes_a_half_done_demonstration():
    demo = tamper.Demonstration()
    for _ in range(3):  # stops with the episode file unreadable
        demo.next_step()
    folder = demo.folder
    assert folder.is_dir()
    assert demo.close() and not folder.exists()


def test_a_folder_gone_between_two_steps_is_an_error_not_an_answer():
    demo = tamper.Demonstration()
    demo.next_step()
    shutil.rmtree(demo.folder)
    with pytest.raises(FileNotFoundError):
        demo.next_step()
    assert len(demo.done) == 1


def test_the_check_agrees_with_the_cores_own(tmp_path):
    """Same answer as ``provenance.verify_payloads`` when the manifest sits in the folder."""
    from fusionmind.protocol import ProtocolError

    run = _copy(tmp_path)
    files, problem = tamper.check_files(run / "manifest.json", run)
    assert problem is None and all(f.state == "match" for f in files)
    tamper.verify_payloads(run)  # no error
    with (run / "episodes.csv").open("ab") as stream:
        stream.write(b"\n")
    files, _ = tamper.check_files(run / "manifest.json", run)
    assert [f.name for f in files if f.state == "mismatch"] == ["episodes.csv"]
    with pytest.raises(ProtocolError, match="payload hash mismatch: episodes.csv"):
        tamper.verify_payloads(run)


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        (None, "reference unusable"),  # not a manifest at all
        ({"schema_version": "2"}, "reference unusable"),
        ({"split": "test"}, "reference unusable"),  # lock fields of another kind of run
        ({"split_id": 2}, "reference not a practice run"),
    ],
)
def test_a_reference_that_cannot_be_used_stops_the_check(tmp_path, changes, problem):
    run = _copy(tmp_path)
    if changes is None:
        (run / "manifest.json").write_text("not json", encoding="utf-8")
    else:
        _rewrite_manifest(run, **changes)
    files, said = tamper.check_files(run / "manifest.json", run)
    assert files == () and said == problem


def test_the_demonstration_is_quick():
    """All five steps take far less than the 30 seconds the demo may take."""
    started = time.perf_counter()
    demo = tamper.Demonstration()
    for _ in tamper.STEPS:
        demo.next_step()
    assert time.perf_counter() - started < 5


# ---- load checks of the practice run (what the saved record must say about itself)


def _copy(tmp_path):
    src = tamper.committed_run()
    run = tmp_path / src.name
    shutil.copytree(src, run)
    return run


def _rewrite_manifest(run, **changes):
    path = run / "manifest.json"
    manifest = json.loads(path.read_bytes())
    manifest.update(changes)
    path.write_text(json.dumps(manifest), encoding="utf-8")


def test_the_saved_practice_run_passes_the_load_checks(tmp_path):
    assert tamper.verify(tamper.committed_run()).ok
    assert tamper.verify(_copy(tmp_path)).ok


@pytest.mark.parametrize(
    ("changes", "said"),
    [
        ({"schema_version": "2"}, "The record is not in the current format."),
        # the core's own format check refuses a record whose fields belong to another kind of run
        ({"split": "test"}, "The record does not fit the kind of run it says it is."),
        ({"split": "tune"}, "The record does not fit the kind of run it says it is."),
        ({"split_id": 2}, "The record is not marked as a practice run."),
        ({"code_dirty": True}, "The record was made from code with unsaved changes."),
        ({"code_dirty": None}, "The record was made from code with unsaved changes."),
    ],
)
def test_load_checks_reject_a_record_that_says_something_else(tmp_path, changes, said):
    run = _copy(tmp_path)
    _rewrite_manifest(run, **changes)
    verdict = tamper.verify(run)
    assert not verdict.ok
    assert claims.plain_reason(verdict.message) == said, verdict.message


def test_load_checks_want_the_folder_to_carry_the_runs_name(tmp_path):
    src = tamper.committed_run()
    run = tmp_path / "another-name"
    shutil.copytree(src, run)
    verdict = tamper.verify(run)
    assert not verdict.ok
    assert (
        claims.plain_reason(verdict.message)
        == "The folder's name does not match the name recorded with the run."
    )
