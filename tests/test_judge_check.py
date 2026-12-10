"""Check your own comparison (fusionmind_judge.check): the CSV format, the three rules,
the decision on a fair file, the certificate, the dev-analysis adapter and the CLI.

Examples are made-up files in dashboard/examples/; the dev adapter reads only
docs/dev-analysis/ (dev split, never evidence). No tune or test data is read.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from fusionmind_judge import DEMO_LABEL, certificate
from fusionmind_judge import check as judge
from fusionmind_judge.__main__ import main
from fusionmind_judge.devdata import LABEL as DEV_LABEL
from fusionmind_judge.devdata import dev_analysis_csv

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "dashboard" / "examples"
DEV = ROOT / "docs" / "dev-analysis"
HEAD = "method,run_id,seed,budget_used,split,case_id,error\n"
FIXED = {"code": "0" * 40, "env": {"python": "3.11", "os_family": "Linux",
         "cpu_architecture": "x86_64", "policy": "p", "fingerprint_sha256": "f" * 64}}  # fmt: skip


def _rows(method, run, budget, split, cases, errors, seed="1"):
    return "".join(
        f"{method},{run},{seed},{budget},{split},{c},{e}\n"
        for c, e in zip(cases, errors, strict=True)
    )


def _fair(n=30, a_shift=0.0, budget_a=10, budget_b=10):
    cases = [f"c{i}" for i in range(n)]
    tune = [f"t{i}" for i in range(5)]
    return (
        HEAD
        + _rows("A", "a1", budget_a, "tune", tune, [""] * 5)
        + _rows("A", "a1", budget_a, "check", cases, [5 + a_shift + 0.01 * i for i in range(n)])
        + _rows("B", "b1", budget_b, "tune", tune, [""] * 5)
        + _rows("B", "b1", budget_b, "check", cases, [5 + 0.01 * i for i in range(n)])
    )  # fmt: skip


def _status(result):
    return {r.key: r.status for r in result.rules}


# ---- the three examples --------------------------------------------------------------------


def test_the_fair_example_is_fair_and_gets_an_answer():
    r = judge.check_csv(EXAMPLES / "fair.csv")
    assert r.fair and _status(r) == {"budget": "kept", "cases": "kept", "seed": "kept"}
    assert r.methods == ("Method A", "Method B")
    assert r.outcome is not None and r.outcome.words == "No practical difference"
    assert r.outcome.rule == 5 and r.outcome.n == 200
    assert r.verdict() == "Fair. Every rule holds."


def test_the_budget_example_is_caught_with_rows():
    r = judge.check_csv(EXAMPLES / "extra-budget.csv")
    assert not r.fair and r.outcome is None
    assert _status(r) == {"budget": "broken", "cases": "kept", "seed": "kept"}
    (f,) = r.broken()[0].findings
    assert f.why == "Method A used 1000 tries, Method B 100."
    assert f.lines == "rows 3–242, 243–482" and f.runs == ("a-1", "b-1")


def test_the_tuning_data_example_is_caught_with_rows():
    r = judge.check_csv(EXAMPLES / "scored-on-tuning-data.csv")
    assert _status(r) == {"budget": "kept", "cases": "broken", "seed": "kept"}
    (f,) = r.broken()[0].findings
    assert f.why == "Method A is scored only on cases it was tuned on."
    assert f.lines == "rows 3–42"


@pytest.mark.parametrize("name", ["fair", "extra-budget", "scored-on-tuning-data"])
def test_every_example_is_labelled_made_up(name):
    first = (EXAMPLES / f"{name}.csv").read_text(encoding="utf-8").splitlines()[0]
    assert first == f"# {DEMO_LABEL}"


# ---- the rules on small files ---------------------------------------------------------------


def test_missing_columns_are_named():
    with pytest.raises(judge.CsvError) as err:
        judge.check_text("method,run_id,error\nA,1,2\n")
    assert "Missing columns: seed, budget_used, split, case_id." in str(err.value)


@pytest.mark.parametrize(
    ("text", "words"),
    [
        ("", "empty"),
        ("# only a note\n", "empty"),
        (HEAD, "no data rows"),
        (HEAD + "A,1,1,10,dev,c1,2\n", "is not tune or check"),
        (HEAD + "A,1,1,ten,check,c1,2\n", "is not a whole number"),
        (HEAD + "A,1,1,2.5,check,c1,2\n", "whole number"),
        (HEAD + "A,1,1,10,check,c1,abc\n", "is not a number"),
        (HEAD + "A,1,1,10,check,,2\n", "case_id is empty"),
        (HEAD + "A,1,1,10,check\n", "values, the header has"),
        (HEAD + "A,1,1,10,check,c1,2\n", "a comparison needs exactly two"),
        (HEAD + "A,1,1,10,check,c1,2\nB,1,1,10,check,c1,2\nC,1,1,10,check,c1,2\n", "3 methods"),
        (HEAD + "A,1,1,10,check,c1,2\nA,1,1,10,check,c1,3\nB,2,1,10,check,c1,2\n", "lists case c1 twice"),
    ],
)  # fmt: skip
def test_a_file_that_cannot_be_checked_says_why(text, words):
    with pytest.raises(judge.CsvError) as err:
        judge.check_text(text)
    assert words in str(err.value)


def test_split_synonyms_and_comment_lines_are_read():
    text = "# a note\n" + _fair().replace(",check,", ",test,").replace(
        ",tune,", ",train,"
    )
    assert judge.check_text(text).fair


def test_unequal_budgets_break_the_budget_rule():
    r = judge.check_text(_fair(budget_a=50))
    assert _status(r)["budget"] == "broken" and r.outcome is None


def test_a_run_with_two_budgets_is_named():
    text = _fair().replace("A,a1,1,10,check,c0,", "A,a1,1,11,check,c0,")
    findings = {f.why for f in judge.check_text(text).broken()[0].findings}
    assert "Run a1 lists different budgets: 10, 11." in findings


def test_a_check_case_that_was_a_tuning_case_breaks_the_cases_rule():
    text = _fair().replace("check,c0,", "check,t0,")
    r = judge.check_text(text)
    assert _status(r)["cases"] == "broken"
    whys = [f.why for f in r.broken()[0].findings]
    assert "A is scored on 1 cases that were also tuning cases (t0)." in whys
    assert "B is scored on 1 cases that were also tuning cases (t0)." in whys


def test_unpaired_check_cases_break_the_cases_rule():
    lines = _fair().splitlines(keepends=True)
    text = "".join(line for line in lines if not line.startswith("B,b1,1,10,check,c3,"))
    (f,) = judge.check_text(text).broken()[0].findings
    assert f.why == "1 check cases are scored for A but not for B."
    assert f.lines == "row 10"


def test_two_runs_of_one_method_break_the_seed_rule():
    extra = _rows(
        "A", "a2", 10, "check", [f"c{i}" for i in range(30)], [4] * 30, seed="2"
    )
    r = judge.check_text(_fair() + extra)
    assert _status(r)["seed"] == "broken"
    (f,) = r.broken()[0].findings
    assert f.why.startswith("A has 2 runs (a1, a2)") and f.runs == ("a1", "a2")


def test_two_seeds_in_one_run_break_the_seed_rule():
    text = _fair().replace("A,a1,1,10,check,c0,", "A,a1,9,10,check,c0,")
    whys = [f.why for f in judge.check_text(text).broken()[0].findings]
    assert whys == ["Run a1 lists several seeds (1, 9)."]


def test_without_tuning_rows_the_overlap_is_said_to_be_unchecked():
    text = "".join(
        line for line in _fair().splitlines(keepends=True) if ",tune," not in line
    )
    r = judge.check_text(text)
    assert r.fair
    assert "overlap with them is not checked" in r.rules[1].not_checked


def test_the_seed_timing_is_never_claimed_as_checked():
    r = judge.check_text(_fair())
    assert (
        r.rules[2].not_checked == "When a seed was chosen cannot be read from a file."
    )


# ---- the answer on a fair file --------------------------------------------------------------


def test_a_large_gap_gives_the_first_method_lower_error():
    r = judge.check_text(_fair(a_shift=-2.0), resamples=200)
    assert r.outcome.words == "A has lower error" and r.outcome.rule == 3


def test_failed_cases_are_counted_as_in_the_project_rule():
    text = _fair().replace("A,a1,1,10,check,c0,5.0", "A,a1,1,10,check,c0,")
    text = text.replace("B,b1,1,10,check,c1,5.01", "B,b1,1,10,check,c1,failed")
    o = judge.check_text(text, resamples=200).outcome
    assert (o.a_only_failed, o.b_only_failed, o.both_failed) == (1, 1, 0)


# ---- the certificate ------------------------------------------------------------------------


def test_the_certificate_seals_the_file_and_catches_one_changed_byte(tmp_path):
    folder, body = judge.certify_csv(
        EXAMPLES / "extra-budget.csv", tmp_path / "c", **FIXED
    )
    assert body["verdict"] == "caught" and body["outcome"] is None
    assert body["files"] == {
        "extra-budget.csv": judge.check_csv(EXAMPLES / "extra-budget.csv").sha256
    }
    assert certificate.verify(folder, expected=body["certificate_sha256"]).ok
    certificate.flip_one_byte(folder / "extra-budget.csv")
    check = certificate.verify(folder, expected=body["certificate_sha256"])
    assert not check.ok and [f.state for f in check.wrong()] == ["changed"]


def test_the_certificate_of_a_fair_file_holds_the_answer(tmp_path):
    _, body = judge.certify_csv(
        EXAMPLES / "fair.csv", tmp_path / "c", label=DEMO_LABEL, **FIXED
    )
    assert body["label"] == DEMO_LABEL and body["verdict"] == "fair"
    assert body["outcome"]["words"] == "No practical difference"
    page = (tmp_path / "c" / "certificate.html").read_text(encoding="utf-8")
    assert "Comparison check: Fair" in page and body["certificate_sha256"] in page


def test_the_seal_is_the_same_for_the_same_file(tmp_path):
    seals = [
        judge.certify_csv(EXAMPLES / "fair.csv", tmp_path / f"c{i}", **FIXED)[1]["certificate_sha256"]
        for i in range(2)
    ]  # fmt: skip
    assert seals[0] == seals[1]


# ---- the dev-analysis logs (dev split, preliminary, never evidence) -----------------------


def test_the_dev_logs_have_several_runs_per_method():
    r = judge.check_text(dev_analysis_csv(DEV))
    assert _status(r) == {"budget": "kept", "cases": "kept", "seed": "broken"}
    whys = [f.why for f in r.broken()[0].findings]
    assert whys[0].startswith("grid has 5 runs") and whys[1].startswith(
        "cem has 24 runs"
    )


def test_the_dev_pair_with_the_proposed_seed_matches_the_logged_comparison():
    text = dev_analysis_csv(
        DEV, run_ids=["cem-b0-s20261201", "grid-b0"], tuning_from_design=True
    )
    assert text.splitlines()[0] == f"# {DEV_LABEL}"
    r = judge.check_text(text)
    assert r.fair and r.rules[1].not_checked == ""
    with (DEV / "comparisons.csv").open(encoding="utf-8") as fh:
        logged = next(csv.DictReader(line for line in fh if not line.startswith("#")))
    assert (logged["c_run"], logged["b_run"]) == ("cem-b0-s20261201", "grid-b0")
    o = r.outcome
    assert o.outcome == logged["outcome"] and str(o.rule) == logged["rule"]
    assert o.median == float(logged["median_delta"])
    assert o.interval == (float(logged["ci95_low"]), float(logged["ci95_high"]))


def test_an_unknown_dev_run_is_refused():
    with pytest.raises(KeyError):
        dev_analysis_csv(DEV, run_ids=["nope"])


# ---- the command line -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "code"), [("fair", 0), ("extra-budget", 1), ("scored-on-tuning-data", 1)]
)
def test_the_cli_exit_code_says_fair_or_caught(name, code, capsys):
    assert main(["check", str(EXAMPLES / f"{name}.csv")]) == code
    out = capsys.readouterr().out
    assert out.startswith("Fair." if code == 0 else "Caught.")


def test_the_cli_names_missing_columns(tmp_path, capsys):
    bad = tmp_path / "bad.csv"
    bad.write_text("method,run_id\nA,1\n", encoding="utf-8")
    assert main(["check", str(bad)]) == 2
    assert "Missing columns" in capsys.readouterr().err


def test_the_cli_certifies_a_checked_file(tmp_path, capsys):
    out = tmp_path / "cert"
    assert main(["check", str(EXAMPLES / "fair.csv"), "--certify", str(out)]) == 0
    assert (out / "certificate.json").is_file() and (out / "fair.csv").is_file()
    assert main(["verify", str(out)]) == 0
