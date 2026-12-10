"""Check certificates for practice runs of plugged-in tuners, and their re-check.

Runs go to pytest's tmp_path. The code version and the environment are passed in
fixed, so that two certificates of the same run can be compared byte for byte.
"""

from __future__ import annotations

import json
import re
import shutil

import pytest

from fusionmind.config import canonical_json
from fusionmind_judge import __main__ as cli
from fusionmind_judge import certificate as cert
from fusionmind_openbench import LABEL as BENCH_LABEL

ENV = {
    "policy": "fixed-for-tests",
    "fingerprint_sha256": "0" * 64,
    "python": "3.11",
    "os_family": "Test",
    "cpu_architecture": "x",
}


def _make(tmp_path, method="exploratory_bayes", name="run", seed=3):
    return cert.certify(
        method, budget=10, seed=seed, out=tmp_path / name, code="abc", env=ENV
    )


def _rewrite(folder, body):
    (folder / cert.CERTIFICATE).write_bytes(canonical_json(body) + b"\n")


def test_a_fresh_certificate_passes(tmp_path):
    folder, body = _make(tmp_path)
    check = cert.verify(folder, expected=body["certificate_sha256"])
    assert check.ok
    assert check.lines() == ["Every file matches the certificate."]
    assert sorted(body["files"]) == sorted(
        [
            "openbench-report.txt",
            "openbench-diagnostics.csv",
            "openbench-diagnostics.json",
        ]
    )


def test_same_run_same_certificate(tmp_path):
    a, _ = _make(tmp_path, name="a")
    b, _ = _make(tmp_path, name="b")
    assert (a / cert.CERTIFICATE).read_bytes() == (b / cert.CERTIFICATE).read_bytes()
    c, _ = _make(tmp_path, name="c", seed=4)
    assert (a / cert.CERTIFICATE).read_bytes() != (c / cert.CERTIFICATE).read_bytes()


@pytest.mark.parametrize(
    "name",
    ["openbench-report.txt", "openbench-diagnostics.csv", "openbench-diagnostics.json"],
)
def test_one_changed_byte_is_caught_and_named(tmp_path, name):
    folder, body = _make(tmp_path)
    cert.flip_one_byte(folder / name)
    check = cert.verify(folder, expected=body["certificate_sha256"])
    assert not check.ok
    assert [(f.name, f.state) for f in check.wrong()] == [(name, "changed")]


def test_a_removed_file_is_caught(tmp_path):
    folder, _ = _make(tmp_path)
    (folder / "openbench-report.txt").unlink()
    check = cert.verify(folder)
    assert not check.ok
    assert [(f.name, f.state) for f in check.wrong()] == [
        ("openbench-report.txt", "missing")
    ]


def test_an_added_file_is_caught(tmp_path):
    folder, _ = _make(tmp_path)
    (folder / "extra.csv").write_text("1\n", encoding="utf-8")
    check = cert.verify(folder)
    assert not check.ok
    assert [(f.name, f.state) for f in check.wrong()] == [("extra.csv", "added")]


def test_a_swapped_hash_in_the_certificate_breaks_its_seal(tmp_path):
    folder, _ = _make(tmp_path)
    cert.flip_one_byte(folder / "openbench-diagnostics.csv")
    forged = json.loads((folder / cert.CERTIFICATE).read_bytes())
    forged["files"]["openbench-diagnostics.csv"] = cert.digest(
        (folder / "openbench-diagnostics.csv").read_bytes()
    )
    _rewrite(folder, forged)
    check = cert.verify(folder)
    assert not check.ok and not check.seal_ok
    assert "edited" in check.lines()[0]


def test_one_changed_byte_of_the_certificate_is_caught(tmp_path):
    folder, _ = _make(tmp_path)
    data = bytearray((folder / cert.CERTIFICATE).read_bytes())
    i = data.index(b'"seed":3') + len(b'"seed":')
    data[i] = ord("4")
    (folder / cert.CERTIFICATE).write_bytes(bytes(data))
    assert not cert.verify(folder).seal_ok


def test_a_fully_reforged_certificate_fails_against_the_seal_you_were_given(tmp_path):
    folder, body = _make(tmp_path)
    given = body["certificate_sha256"]
    cert.flip_one_byte(folder / "openbench-diagnostics.json")
    forged = json.loads((folder / cert.CERTIFICATE).read_bytes())
    forged["files"] = cert.file_hashes(folder)
    forged["files_sha256"] = cert.digest(canonical_json(forged["files"]))
    forged["certificate_sha256"] = cert.seal(forged)
    _rewrite(folder, forged)
    assert cert.verify(folder).ok  # self-consistent on its own ...
    check = cert.verify(folder, expected=given)  # ... but not the one you were given
    assert not check.ok and check.expected_ok is False


def test_an_unreadable_certificate_is_said_so(tmp_path):
    folder, _ = _make(tmp_path)
    (folder / cert.CERTIFICATE).write_text("{", encoding="utf-8")
    check = cert.verify(folder)
    assert not check.ok and not check.readable
    assert check.lines()[0].startswith("The certificate cannot be read")


def test_labels(tmp_path):
    _, bayes = _make(tmp_path, name="b")
    _, plain = _make(tmp_path, method="random_search", name="r")
    assert bayes["label"] == "exploratory · dev · not evidence"
    assert plain["label"] == BENCH_LABEL


def test_the_certificate_holds_no_comparison(tmp_path):
    folder, body = _make(tmp_path)
    text = (folder / cert.CERTIFICATE).read_text(encoding="utf-8").lower()
    for word in ("b2", "cross-entropy", "grid", "better", "wins"):
        assert not re.search(rf"\b{word}\b", text), word
    assert set(body) == {
        "kind",
        "version",
        "label",
        "method",
        "conditions",
        "files",
        "files_sha256",
        "scope",
        "certificate_sha256",
    }
    assert body["conditions"]["split"].startswith("dev")


def test_the_printable_page_is_self_contained(tmp_path):
    folder, body = _make(tmp_path)
    page = (folder / cert.PRINTABLE).read_text(encoding="utf-8")
    assert body["certificate_sha256"] in page and body["label"] in page
    assert "http://" not in page and "https://" not in page
    assert "<script" not in page


def test_command_line(tmp_path, capsys):
    out = tmp_path / "cli"
    assert (
        cli.main(
            [
                "certify",
                "--tuner",
                "random_search",
                "--budget",
                "4",
                "--seed",
                "1",
                "--out",
                str(out),
            ]
        )
        == 0
    )
    seal = json.loads((out / cert.CERTIFICATE).read_bytes())["certificate_sha256"]
    assert cli.main(["verify", str(out), "--expect", seal]) == 0
    cert.flip_one_byte(out / "openbench-report.txt")
    assert cli.main(["verify", str(out)]) == 1
    printed = capsys.readouterr().out
    assert "openbench-report.txt: changed" in printed
    assert cli.main(["demo"]) == 0


def test_the_bench_still_refuses_a_results_folder(tmp_path):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    with pytest.raises(ValueError):
        cert.certify(
            "random_search",
            budget=2,
            seed=1,
            out=repo / "results" / "x",
            code="a",
            env=ENV,
        )
    shutil.rmtree(repo)
