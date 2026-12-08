"""Self-test of kit.py. Run: python -B test_kit.py  (prints "kit self-test: N checks passed")."""

from __future__ import annotations

import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402

CHECKS = 0


def check(condition: bool, label: str) -> None:
    global CHECKS
    if not condition:
        raise SystemExit(f"FAILED: {label}")
    CHECKS += 1


def rule(n, low, high, c, b, j):
    return kit.apply_rule(n, low, high, c, b, j)[:2]


# the six steps of the rule, with n = 400 (cap = 20)
check(rule(400, -2.0, -0.6, 21, 0, 0) == ("unclear", 1), "step 1: cross-entropy over the cap")
check(rule(400, -2.0, -0.6, 0, 15, 6) == ("unclear", 1), "step 1: grid over the cap with shared failures")
check(rule(400, -2.0, -0.6, 20, 0, 0) == ("unclear", 6), "20 of 400 is inside the cap; the lone failures then block the win")
check(rule(400, -2.0, -0.6, 20, 20, 0) == ("ce-better", 3), "exactly at the cap is allowed")
check(rule(400, -math.inf, -0.6, 0, 0, 0) == ("unclear", 2), "step 2: unbounded lower end")
check(rule(400, None, 0.1, 0, 0, 0) == ("unclear", 2), "step 2: missing end")
check(rule(400, -2.0, -0.6, 1, 3, 0) == ("ce-better", 3), "step 3")
check(rule(400, 0.6, 2.0, 3, 1, 0) == ("grid-better", 4), "step 4")
check(rule(400, -0.4, 0.3, 2, 2, 1) == ("no-difference", 5), "step 5")
check(rule(400, -0.9, 0.1, 0, 0, 0) == ("unclear", 6), "step 6: interval crosses the margin")
check(rule(400, -2.0, -0.5, 0, 0, 0) == ("unclear", 6), "step 6: end exactly on the margin")
check(rule(400, -0.5, 0.4, 0, 0, 0) == ("unclear", 6), "step 6: lower end exactly on the margin")
check(kit.apply_rule(400, -2.0, -0.6, 3, 1, 0) == ("unclear", 6, "more-failures"), "step 6: winner failed alone more often")
check(kit.apply_rule(400, 0.6, 2.0, 1, 3, 0) == ("unclear", 6, "more-failures"), "step 6: grid ahead but failed more")
check(kit.apply_rule(400, -1, 1, 30, 30, 0)[2] == "cap-both", "both over the cap")

TEMPLATE = """# Title
<!-- if: pending -->
no result
<!-- end -->
<!-- if: result -->
n = [n cases]
<!-- if: ce-better -->
ce [IAE diff] ([CI low] to [CI high])
<!-- end -->
<!-- if: unclear -->
why: [unclear reason]
<!-- end -->
<!-- end -->
tail
"""
check(kit.render(TEMPLATE, kit.State()) == "# Title\nno result\ntail\n", "pending text")
check("ce [IAE diff]" in kit.render(TEMPLATE, kit.preview_state("ce-better")), "preview keeps placeholders")
check("ce " not in kit.render(TEMPLATE, kit.preview_state("grid-better")), "other outcome hidden")
regions = kit.slot_regions(TEMPLATE)
check(len(regions) == 1 and regions[0][0] == "Title", "one slot region under its heading")
check(regions[0][1]["pending"] == "no result", "region text, pending")
check(regions[0][1]["unclear"].endswith("why: [unclear reason]"), "region text, unclear")

FILLED = """
[final_test]
done = true
date = "9 December 2026"
run_id = "run-x"
rules_signed_before_test = true
verified_by = "A person"
[numbers]
n_cases = 400
omitted_na = 0
iae_diff = "-0.83"
ci_low = -1.2046
ci_high = "-0.61"
only_c_failed = 1
only_b_failed = 3
both_failed = 2
[rule]
margin = 0.5
failure_cap_fraction = 0.05
outcome = "ce-better"
"""
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "RESULT.toml"
    path.write_text(FILLED, encoding="utf-8")
    state = kit.load_result(path)
    check(state.outcome == "ce-better" and state.rule_step == 3, "filled file: outcome")
    check(state.get("[IAE diff]") == "−0.83", "typed text is kept, with a real minus sign")
    check(state.get("[CI low]") == "−1.205", "a number is rounded to 3 decimals")
    check(state.get("[failures C]") == "3" and state.get("[failures B]") == "5", "failures include shared ones")
    check(state.get("[failure cap]") == "20", "cap shown")
    check("−0.83" in kit.render(TEMPLATE, state), "numbers reach the text")
    check(state.status_line.endswith("evaluated on unseen cases"), "status line with a result")

    path.write_text(FILLED.replace('outcome = "ce-better"', 'outcome = "no-difference"'), encoding="utf-8")
    try:
        kit.load_result(path)
        check(False, "a stated outcome that disagrees with the rule must stop the build")
    except kit.ResultError as error:
        check("ce-better" in str(error), "the message names what the rule gives")
    kept = kit.load_result(path, accept_stated_outcome=True)
    check(kept.outcome == "no-difference" and "stated outcome kept" in kept.note, "override keeps the stated outcome")

    path.write_text(FILLED.replace("rules_signed_before_test = true", "rules_signed_before_test = false"), encoding="utf-8")
    try:
        kit.load_result(path)
        check(False, "unsigned rules must stop the build")
    except kit.ResultError:
        check(True, "unsigned rules stop the build")

    path.write_text(FILLED.replace("done = true", "done = false"), encoding="utf-8")
    check(kit.load_result(path).outcome == "pending", "done = false means pending")

    path.write_text(FILLED.replace('ci_low = -1.2046', 'ci_low = "-unbounded"').replace("ce-better", "unclear"), encoding="utf-8")
    unbounded = kit.load_result(path)
    check(unbounded.outcome == "unclear" and unbounded.get("[CI low]") == "no lower end", "unbounded end")
    check(unbounded.get("[unclear reason]") == kit.UNCLEAR_REASONS["unbounded"], "reason for unclear")

    path.write_text(FILLED.replace("omitted_na = 0", "omitted_na = 3"), encoding="utf-8")
    try:
        kit.load_result(path)
        check(False, "omitted cases must stop the build")
    except kit.ResultError as error:
        check("omitted_na is 3" in str(error), "omitted cases stop the build")
    check(kit.load_result(path, accept_stated_outcome=True).outcome == "ce-better", "omitted cases: the team's override")

real = Path(__file__).resolve().parent.parent / "result-slots" / "RESULT.toml"
if real.exists():
    check(kit.load_result(real).outcome in kit.STATES, "the real fill-in file can be read")

print(f"kit self-test: {CHECKS} checks passed")
