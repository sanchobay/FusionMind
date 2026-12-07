"""Live tamper demo: temp copy only; committed run never changes."""

from __future__ import annotations

import pytest

from dashboard.backend import tamper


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
