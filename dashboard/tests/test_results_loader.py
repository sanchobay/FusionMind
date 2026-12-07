"""The four Results states (NFR / FR-T1-08..11) on synthetic tmp fixtures."""

from __future__ import annotations

import json

import pytest

from dashboard.backend import results as R


@pytest.fixture(autouse=True)
def no_tag(monkeypatch):
    monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: False)


def load(path, tmp_path):
    return R.load_results(path, repo_root=tmp_path, allow_outside=True)


def test_repository_results_are_no_results_today():
    # The real repo has no test run yet (pre-G2). Once one is committed, tests
    # do not open it (conftest: held_out_run_is_never_read), so there is nothing to assert.
    if (R.RESULTS_DIR / R.SUITE_VERSION / "test").exists():
        pytest.skip("a held-out run is committed; tests do not read it")
    assert R.load_results().state in (
        R.ResultsState.NO_RESULTS,
        R.ResultsState.INFRA_ONLY,
    )


def test_tests_never_open_a_committed_held_out_run(tmp_path, monkeypatch):
    """With a held-out folder in place, a default call returns NO_RESULTS unread."""
    fake_root = tmp_path / "results"
    (fake_root / R.SUITE_VERSION / "test" / "some-run").mkdir(parents=True)
    monkeypatch.setattr(R, "RESULTS_DIR", fake_root)
    opened = []
    monkeypatch.setattr(R, "_run_checks", lambda run: opened.append(run))
    assert R.load_results(fake_root).state is R.ResultsState.NO_RESULTS
    assert opened == []


def test_empty_is_no_results(tmp_path):
    assert load(tmp_path / "results", tmp_path).state is R.ResultsState.NO_RESULTS


def test_infra_tag_gives_infra_only(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "git_tag_exists", lambda root, tag: tag == R.INFRA_TAG)
    assert load(tmp_path / "results", tmp_path).state is R.ResultsState.INFRA_ONLY


def test_outside_path_refused(tmp_path):
    with pytest.raises(R.LoaderRefused):
        R.load_results(tmp_path)


def test_valid_synthetic_run_is_evidence(evidence_results, tmp_path):
    view = load(evidence_results, tmp_path)
    assert view.state is R.ResultsState.EVIDENCE, view.message
    assert [c.status for c in view.checks] == ["pass"] * len(R.CHECK_NAMES)
    panel = R.evidence_panel(view)
    assert panel is not None and panel.n > 0
    assert panel.failures == sum(d > 0 for d in R.paired_deltas(view.rows, "C", "B2"))
    assert {m["controller"] for m in R.medians(view.summary)} == {"C", "B2"}


def _run(results):
    # The folder also holds ATTEMPTS.jsonl, and the listing order depends on the OS.
    return next(
        p for p in sorted((results / "tier1-v1" / "test").iterdir()) if p.is_dir()
    )


def _edit_manifest(results, **changes):
    path = _run(results) / "manifest.json"
    m = json.loads(path.read_bytes())
    m.update(changes)
    path.write_text(json.dumps(m), encoding="utf-8")


@pytest.mark.parametrize(
    ("changes", "failed"),
    [
        ({"schema_version": "2"}, 0),
        ({"code_dirty": True}, 2),
        ({"evidence_status": "dev split"}, 4),
        ({"attempt_id": "someone-else"}, 5),
    ],
)
def test_broken_manifest_is_invalid(evidence_results, tmp_path, changes, failed):
    _edit_manifest(evidence_results, **changes)
    view = load(evidence_results, tmp_path)
    assert view.state is R.ResultsState.INVALID
    statuses = [c.status for c in view.checks]
    assert statuses[failed] == "fail"
    assert statuses[:failed] == ["pass"] * failed
    assert set(statuses[failed + 1 :]) <= {"not run"}


def test_edited_number_is_invalid(evidence_results, tmp_path):
    path = _run(evidence_results) / "episodes.csv"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace(",ok,", ",ok, ", 1), encoding="utf-8")
    view = load(evidence_results, tmp_path)
    assert view.state is R.ResultsState.INVALID
    assert view.checks[6].status == "fail"  # payload sha


def test_two_runs_is_invalid(evidence_results, tmp_path, copy_tree):
    run = _run(evidence_results)
    copy_tree(run, run.parent / "tier1-v1__test__SECOND")
    assert load(evidence_results, tmp_path).state is R.ResultsState.INVALID


def test_missing_journal_is_invalid(evidence_results, tmp_path):
    (_run(evidence_results).parent / "ATTEMPTS.jsonl").unlink()
    assert load(evidence_results, tmp_path).state is R.ResultsState.INVALID


@pytest.mark.parametrize(
    "damage", ['{"attempt_id": "attempt-synth', "[1, 2]\nnot json\n"]
)
def test_damaged_journal_is_invalid_not_a_crash(evidence_results, tmp_path, damage):
    journal = _run(evidence_results).parent / "ATTEMPTS.jsonl"
    journal.write_text(journal.read_text(encoding="utf-8") + damage, encoding="utf-8")
    view = load(evidence_results, tmp_path)
    assert view.state is R.ResultsState.INVALID
    assert view.checks[5].status == "fail" and "ATTEMPTS.jsonl" in view.checks[5].detail
    assert view.checks[6].status == "not run"


def test_manifest_that_is_not_an_object_is_invalid(evidence_results, tmp_path):
    (_run(evidence_results) / "manifest.json").write_text("[]", encoding="utf-8")
    view = load(evidence_results, tmp_path)
    assert view.state is R.ResultsState.INVALID
    assert view.checks[0].status == "fail"


@pytest.mark.parametrize(
    ("value", "text"),
    [("±unbounded", "unbounded"), ("+inf", "+inf"), (0.1234, "+0.123"), (None, "N/A")],
)
def test_fmt_bound(value, text):
    assert R.fmt_bound(value) == text
