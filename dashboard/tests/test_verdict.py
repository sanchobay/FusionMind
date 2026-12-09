"""The plain verdict of a bench run (round 4 brief, section 3).

The sentence under the display is computed from the numbers of that run. These
tests pin the rules: A better, B better, a tie under 10%, a failure, the swing
past the new target, the time to settle, the rounding, and the relative line
of the Mars example. The last tests run the rules on
real backend runs and compare the browser copy (``ui/assets/sim.js``) with
Python, sentence by sentence.

The paired sentences belong to the developer view. A visitor's bench prints one
sentence about one controller (``verdict.story``); its rules are pinned at the
end of this file, the same way.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from dashboard.backend import bench
from dashboard.backend import verdict as V
from dashboard.backend.verdict import RunScore

SIM_JS = Path(__file__).resolve().parents[1] / "ui" / "assets" / "sim.js"
JARGON = re.compile(
    r"\b(IAE|overshoot\w*|saturat\w*|settling|K[pid]|dev|setpoint)\b", re.IGNORECASE
)


def run(total, over=0.0, steps=40, settled=True) -> RunScore:
    return RunScore(
        total_error=total, overshoot=over, settle_steps=steps, settled=settled
    )


FAILED = RunScore(
    total_error=None, overshoot=None, settle_steps=None, settled=None, failed=True
)


# ---- who did better -------------------------------------------------------


def test_a_better_when_its_total_error_is_lower():
    v = V.verdict(run(1.0), run(3.0))
    assert (v.winner, v.lead) == ("a", "A did better")
    assert v.rest == "B's total error was 3× as large as A's."
    assert v.text == "A did better: B's total error was 3× as large as A's."


def test_b_better_when_its_total_error_is_lower():
    v = V.verdict(run(4.2), run(2.0))
    assert (v.winner, v.lead) == ("b", "B did better")
    assert v.rest == "A's total error was 2.1× as large as B's."


def test_verdict_is_symmetric():
    a, b = run(1.0, over=2.0, steps=30), run(2.5, over=9.0, steps=55)
    forward, back = V.verdict(a, b), V.verdict(b, a)
    assert (forward.winner, back.winner) == ("a", "b")
    assert forward.rest == (
        "B's total error was 2.5× as large as A's."
        " B swung past the new target 4.5× as far as A, and A settled on it sooner (30 steps against 55)."
    )
    swap = str.maketrans("AB", "BA")
    assert forward.lead.translate(swap) == back.lead
    assert forward.rest.translate(swap) == back.rest


# ---- a tie ----------------------------------------------------------------


@pytest.mark.parametrize(("a", "b"), [(1.0, 1.0), (1.0, 1.09), (1.09, 1.0), (0.0, 0.0)])
def test_under_ten_percent_is_about_the_same(a, b):
    v = V.verdict(run(a), run(b))
    assert (v.winner, v.lead) == ("tie", "About the same")
    assert v.rest == "total errors less than 10% apart."


def test_ten_percent_or_more_is_not_a_tie():
    assert V.verdict(run(1.0), run(1.1)).winner == "a"
    assert V.verdict(run(1.1), run(1.0)).winner == "b"


def test_a_tie_still_names_a_clear_difference_in_swing():
    v = V.verdict(run(1.0, over=2.0), run(1.05, over=8.0))
    assert v.winner == "tie"
    assert (
        v.rest
        == "total errors less than 10% apart. B swung past the new target 4× as far as A."
    )
    v = V.verdict(run(1.0, over=0.0), run(1.05, over=8.0))
    assert (
        v.rest
        == "total errors less than 10% apart. A did not swing past the new target."
    )


def test_a_tie_can_be_told_apart_by_the_time_to_settle():
    v = V.verdict(run(1.0, steps=20), run(1.05, steps=40))
    assert v.winner == "tie"
    assert (
        v.rest
        == "total errors less than 10% apart. A settled on the new target sooner (20 steps against 40)."
    )


# ---- failure --------------------------------------------------------------


def test_one_failed_run_loses_whatever_the_other_scored():
    v = V.verdict(FAILED, run(50.0))
    assert (v.winner, v.lead) == ("b", "B did better")
    assert v.rest == "A lost control (its output ran away); B completed the run."
    v = V.verdict(run(50.0), FAILED)
    assert (v.winner, v.rest) == (
        "a",
        "B lost control (its output ran away); A completed the run.",
    )


def test_both_failed_has_no_winner():
    v = V.verdict(FAILED, FAILED)
    assert (v.winner, v.lead) == ("none", "Both failed")
    assert v.rest == "A and B lost control; their output ran away."
    assert v.text == "Both failed: A and B lost control; their output ran away."


# ---- swing past the new target and time to settle ---------------------------


def test_winner_that_also_swung_less():
    v = V.verdict(run(1.0, over=2.0), run(2.0, over=6.0))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. B swung past the new target 3× as far as A."
    )


def test_loser_that_swung_less_is_named_all_the_same():
    v = V.verdict(run(1.0, over=6.0), run(2.0, over=2.0))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. A swung past the new target 3× as far as B."
    )


def test_no_swing_at_all_is_said_plainly():
    # an overshoot the score table prints as 0.0% is "did not swing past"
    v = V.verdict(run(1.0, over=0.04), run(2.0, over=6.0))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. A did not swing past the new target."
    )
    v = V.verdict(run(1.0, over=6.0), run(2.0, over=0.0))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. B did not swing past the new target."
    )


def test_a_small_swing_the_table_shows_is_barely_not_none_and_not_a_ratio():
    """0.2% against 6% is not "did not swing" (the table prints 0.2%) and not "30× as far" (a ratio to almost nothing)."""
    v = V.verdict(run(1.0, over=0.2), run(2.0, over=6.0))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. A barely swung past the new target."
    )
    v = V.verdict(run(1.0, over=98.6), run(2.0, over=0.177), pushed=True)
    assert (
        v.rest
        == "B's total error was 2× as large as A's. Before the disturbance, B barely swung past the new target."
    )
    # from half a percent up the two swings are compared
    v = V.verdict(run(1.0, over=0.5), run(2.0, over=6.0))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. B swung past the new target 12× as far as A."
    )
    # with settling in the same sentence
    v = V.verdict(run(1.0, over=0.3, steps=20), run(2.0, over=6.0, settled=False))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. A barely swung past the new target, and only A settled on it."
    )


def test_two_swings_under_half_a_percent_are_not_told_apart():
    v = V.verdict(run(1.0, over=0.0), run(2.0, over=0.4))
    assert v.rest == "B's total error was 2× as large as A's."
    assert V.swing(run(1.0, over=0.0), run(2.0, over=0.4)) == ("same", 1.0)
    assert V.swing(run(1.0, over=0.0), run(2.0, over=0.5)) == ("a", math.inf)


def test_swing_within_ten_percent_is_not_mentioned():
    assert (
        V.verdict(run(1.0, over=5.0), run(2.0, over=5.2)).rest
        == "B's total error was 2× as large as A's."
    )


def test_only_one_settled():
    v = V.verdict(run(1.0), run(2.0, settled=False))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. Only A settled on the new target."
    )


def test_swing_and_settling_share_one_sentence():
    v = V.verdict(run(1.0, over=0.0, steps=20), run(2.0, over=6.0, settled=False))
    assert (
        v.rest
        == "B's total error was 2× as large as A's. A did not swing past the new target, and only A settled on it."
    )


# ---- "before the disturbance" ------------------------------------------------


def test_a_run_with_a_disturbance_says_which_part_the_swing_is_about():
    """The swing and the time to settle are measured up to the disturbance; after it the trace may cross the target."""
    a, b = run(1.0, over=0.0, steps=20), run(1.05, over=8.0, steps=40)
    calm, pushed = V.verdict(a, b), V.verdict(a, b, pushed=True)
    assert calm.rest == (
        "total errors less than 10% apart. A did not swing past the new target, and A settled on it sooner (20 steps against 40)."
    )
    assert pushed.rest == (
        "total errors less than 10% apart."
        " Before the disturbance, A did not swing past the new target, and A settled on it sooner (20 steps against 40)."
    )
    assert (
        (calm.winner, calm.lead)
        == (pushed.winner, pushed.lead)
        == ("tie", "About the same")
    )
    v = V.verdict(run(1.0), run(2.0, settled=False), pushed=True)
    assert (
        v.rest
        == "B's total error was 2× as large as A's. Before the disturbance, only A settled on the new target."
    )
    v = V.verdict(run(1.0, over=2.0), run(2.0, over=6.0), pushed=True)
    assert (
        v.rest
        == "B's total error was 2× as large as A's. Before the disturbance, B swung past the new target 3× as far as A."
    )


def test_the_disturbance_is_not_named_when_nothing_was_measured_before_it():
    assert (
        V.verdict(run(1.0), run(3.0), pushed=True).rest
        == "B's total error was 3× as large as A's."
    )
    assert (
        V.verdict(FAILED, run(1.0), pushed=True).rest
        == "A lost control (its output ran away); B completed the run."
    )


def test_neither_settled_adds_nothing():
    v = V.verdict(run(1.0, settled=False), run(2.0, settled=False))
    assert v.rest == "B's total error was 2× as large as A's."


def test_missing_window_values_are_skipped_not_guessed():
    a = RunScore(total_error=1.0, overshoot=None, settle_steps=None, settled=None)
    b = RunScore(total_error=2.0, overshoot=None, settle_steps=None, settled=None)
    assert V.verdict(a, b).rest == "B's total error was 2× as large as A's."


# ---- rounding -------------------------------------------------------------


@pytest.mark.parametrize(
    ("ratio", "text"),
    [
        (1.1, "1.1"),
        (1.25, "1.3"),
        (2.04, "2"),
        (2.06, "2.1"),
        (3.0, "3"),
        (9.94, "9.9"),
        (9.96, "10"),
        (14.4, "14"),
        (14.6, "15"),
        (99.4, "99"),
        (100.0, "more than 100"),
        (math.inf, "more than 100"),
    ],
)
def test_ratios_are_rounded_sensibly(ratio, text):
    assert V.times(ratio) == text


def test_zero_error_against_some_error_is_more_than_100_times():
    v = V.verdict(run(0.0), run(2.0))
    assert v.winner == "a"
    assert v.rest == "B's total error was more than 100× as large as A's."


# ---- the Mars example: relative only ---------------------------------------


def test_wasted_output_is_a_ratio_of_the_two_total_errors():
    assert (
        V.wasted(run(1.0), run(3.1))
        == "B wasted 3.1× as much output on corrections as A."
    )
    assert (
        V.wasted(run(3.1), run(1.0))
        == "A wasted 3.1× as much output on corrections as B."
    )
    assert (
        V.wasted(run(1.0), run(1.05))
        == "A and B wasted about the same output on corrections."
    )
    assert V.wasted(FAILED, run(1.0)) == "No comparison: a run failed."


def test_wasted_line_agrees_with_the_verdict_and_has_no_absolute_figure():
    for a, b in [(1.0, 3.1), (5.0, 2.0), (2.0, 2.1)]:
        v, line = V.verdict(run(a), run(b)), V.wasted(run(a), run(b))
        if v.winner in ("a", "b"):
            assert line.endswith(f"as {v.winner.upper()}.")
        # a ratio or nothing: no unit of time, distance, speed or mass
        assert not re.search(r"\d\s*(days?|km|m/s|kg|%|N\b|hours?)", line)


# ---- on real runs ----------------------------------------------------------


def test_reference_verdicts_follow_the_run_numbers():
    """Every sentence in the payload is the rule applied to that run's own scores."""
    seen = set()
    for case in bench.payload(solo=False)["reference"]:
        runs = case["runs"]
        for pair, said in case["verdicts"].items():
            a, b = (runs[cid] for cid in pair.split(">"))
            assert said == bench.verdict_for(a, b, case["pushed"])
            seen.add(said["winner"])
            if a["failure"] or b["failure"]:
                assert "lost control" in said["rest"]
                continue
            side, ratio = V.compare(a["iae"], b["iae"])
            if side == "same":
                assert said["winner"] == "tie"
                assert said["rest"].startswith("total errors less than 10% apart.")
            else:
                assert said["winner"] == side == ("a" if a["iae"] < b["iae"] else "b")
                assert f"total error was {V.times(ratio)}× as large as" in said["rest"]
            # the Mars line is the same ratio under another name
            if side != "same":
                assert f"wasted {V.times(ratio)}× as much output" in said["wasted"]
    # the reference runs exercise a win on each side, so the rule is not vacuous
    assert {"a", "b"} <= seen


def test_only_a_run_with_a_disturbance_is_said_to_have_one():
    """Default faders add a disturbance; with its fader at zero the sentence must not name one."""
    ep = bench.family_episodes(bench.FAMILY)[0]
    base = bench.run_case(ep, bench.defaults())
    calm = bench.run_case(ep, dict(bench.defaults(), disturbance=0.0))
    assert base["pushed"] is True and calm["pushed"] is False
    assert (
        base["window"][1] < calm["window"][1]
    )  # the disturbance ends the measured stretch early
    assert any(
        "Before the disturbance, " in v["rest"] for v in base["verdicts"].values()
    )
    assert not any("disturbance" in v["rest"] for v in calm["verdicts"].values())


def test_verdict_text_is_plain():
    """No study jargon in any sentence the bench can print for the reference runs."""
    for case in bench.payload(solo=False)["reference"]:
        for said in case["verdicts"].values():
            for text in (said["lead"], said["rest"], said["wasted"]):
                assert not JARGON.search(text), text
                assert "!" not in text
    for solo in (True, False):
        for case in bench.payload(solo=solo)["reference"]:
            for text in case["stories"].values():
                assert not JARGON.search(text), text
                assert "!" not in text


@pytest.mark.parametrize("solo", [True, False])
def test_browser_copy_gives_the_same_sentences(solo):
    """sim.js repeats every reference run and sentence; any difference fails.

    In both views: a visitor's bench (one sentence per run) and the developer's
    (one more per pair of controllers).
    """
    node = shutil.which("node")
    if node is None:
        pytest.skip(
            "Node.js is not installed; the browser runs the same check on every load"
        )
    script = (
        "const fs = require('fs');"
        "const data = JSON.parse(fs.readFileSync(0, 'utf8'));"
        f"require({json.dumps(str(SIM_JS))});"
        "const r = globalThis.FMSim.selfCheck(data);"
        "process.stdout.write(JSON.stringify(r));"
    )
    done = subprocess.run(
        [node, "-e", script],
        input=json.dumps(bench.payload(solo=solo)),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    report = json.loads(done.stdout)
    assert report["ok"], report["notes"]
    assert report["same"] == report["runs"] > 0
    assert report["linesSame"] == report["lines"] > 0
    assert report["hashSame"] == report["hashes"] > 0


def test_browser_copy_agrees_on_every_branch_of_the_rule():
    """The reference runs do not reach every branch (a failure, "barely", "more than 100").

    So the two copies are also given the same made-up scores: every mix of total
    errors, swings and settling the rule tells apart, with and without a
    disturbance. Each sentence must be the same, character for character.
    """
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is not installed")
    errors = (1.0, 1.05, 1.1, 2.0, 250.0)
    swings = (None, 0.0, 0.04, 0.05, 0.2, 0.49, 0.5, 6.0, 98.6)
    settles = ((20, True), (40, True), (48, False), (None, None))
    scores = [
        RunScore(total_error=e, overshoot=o, settle_steps=n, settled=s)
        for e in errors
        for o in swings
        for n, s in settles
    ]
    scores.append(FAILED)
    cases = [
        (a, b, pushed)
        for a in scores[::3] + [FAILED]
        for b in scores[::2] + [FAILED]
        for pushed in (False, True)
    ]
    want = []
    for a, b, pushed in cases:
        v = V.verdict(a, b, pushed)
        want.append([v.winner, v.lead, v.rest, V.wasted(a, b)])
    told = {
        text
        for _, _, rest, _ in want
        for text in (
            "barely",
            "did not swing",
            "as far as",
            "sooner",
            "only ",
            "lost control",
            "more than 100",
            "Before the disturbance",
        )
        if text in rest
    }
    assert len(told) == 8, told  # every branch is reached by the cases above

    def js(s: RunScore) -> dict:
        return {
            "total_error": s.total_error,
            "overshoot": s.overshoot,
            "settle_steps": s.settle_steps,
            "settled": s.settled,
            "failed": s.failed,
        }

    script = (
        "const fs = require('fs');"
        "const cases = JSON.parse(fs.readFileSync(0, 'utf8'));"
        f"require({json.dumps(str(SIM_JS))});"
        "const S = globalThis.FMSim;"
        "const out = cases.map(([a, b, pushed]) => { const v = S.verdict(a, b, pushed); return [v.winner, v.lead, v.rest, S.wasted(a, b)]; });"
        "process.stdout.write(JSON.stringify(out));"
    )
    done = subprocess.run(
        [node, "-e", script],
        input=json.dumps([[js(a), js(b), pushed] for a, b, pushed in cases]),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    assert len(got) == len(want) > 1000
    different = [(w, g) for w, g in zip(want, got, strict=True) if w != g]
    assert not different, different[:3]


# ---- one controller, one sentence: what a visitor's bench prints ---------------


def test_story_of_a_run_that_settled():
    assert V.story(run(1.0, over=0.0, steps=15)) == (
        "The output took 15 steps to reach the new target and stay there, without swinging past it."
    )
    assert V.story(run(1.0, over=17.2, steps=15)) == (
        "The output took 15 steps to reach the new target and stay there, "
        "after swinging past it by 17% of the change."
    )
    assert V.story(run(1.0, over=0.2, steps=1)) == (
        "The output took 1 step to reach the new target and stay there, barely swinging past it."
    )


def test_story_of_a_run_that_did_not_settle():
    assert V.story(run(1.0, over=76.3, steps=48, settled=False)) == (
        "The output swung past the new target by 76% of the change and did not settle on it."
    )
    # no swing to speak of and not settled: the output stopped short of the target
    assert V.story(run(1.0, over=0.0, steps=48, settled=False)) == (
        "The output did not settle on the new target: it ended the run short of it."
    )
    assert V.story(run(1.0, over=0.4, steps=48, settled=False)) == (
        "The output did not settle on the new target: it ended the run short of it."
    )


def test_story_says_which_part_of_the_run_it_is_about():
    """With a disturbance the measured stretch ends when it arrives; the sentence says so."""
    assert V.story(run(1.0, over=0.0, steps=15), pushed=True) == (
        "Before the disturbance, the output took 15 steps to reach the new target and stay there, "
        "without swinging past it."
    )
    assert V.story(run(1.0, over=0.0, steps=19, settled=False), pushed=True) == (
        "Before the disturbance, the output did not settle on the new target: it was still short of it."
    )
    assert V.story(run(1.0, over=9.6, steps=19, settled=False), pushed=True) == (
        "Before the disturbance, the output swung past the new target by 9.6% of the change "
        "and did not settle on it."
    )


def test_story_of_a_failed_run_and_of_one_with_nothing_measured():
    assert V.story(FAILED) == "The controller lost control: its output ran away."
    assert V.story(FAILED, pushed=True) == V.story(FAILED)
    blank = RunScore(total_error=1.0, overshoot=None, settle_steps=None, settled=None)
    assert (
        V.story(blank)
        == V.story(blank, pushed=True)
        == "The controller completed the run."
    )


def test_story_compares_nothing_and_gives_no_score():
    """One controller, no name of another, no total error, no word of praise or blame."""
    scores = [
        run(e, over=o, steps=n, settled=s)
        for e in (0.5, 40.0)
        for o in (0.0, 0.04, 0.2, 6.0, 250.0)
        for n, s in ((1, True), (20, True), (48, False))
    ]
    for score in [*scores, FAILED]:
        for pushed in (False, True):
            said = V.story(score, pushed)
            assert said.endswith(".") and "!" not in said
            assert not re.search(r"\b[AB]\b", said), said
            for word in (
                "better",
                "worse",
                "error",
                "×",
                "good",
                "bad",
                "best",
            ):
                assert word not in said, (word, said)
            assert not JARGON.search(said), said
            # the total error of the run plays no part in the sentence
            twin = RunScore(
                total_error=None if score.failed else 999.0,
                overshoot=score.overshoot,
                settle_steps=score.settle_steps,
                settled=score.settled,
                failed=score.failed,
            )
            assert V.story(twin, pushed) == said


def test_browser_copy_tells_the_same_story_on_every_branch():
    """The two copies get the same made-up scores; each sentence must be the same, character for character."""
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is not installed")
    swings = (None, 0.0, 0.04, 0.05, 0.2, 0.49, 0.5, 6.0, 9.96, 76.3, 98.6, 250.0)
    settles = ((1, True), (20, True), (48, False), (None, None))
    scores = [
        RunScore(total_error=1.0, overshoot=o, settle_steps=n, settled=s)
        for o in swings
        for n, s in settles
    ]
    scores.append(FAILED)
    cases = [(s, pushed) for s in scores for pushed in (False, True)]
    want = [V.story(s, pushed) for s, pushed in cases]
    told = {
        text
        for said in want
        for text in (
            "1 step ",
            " steps ",
            "without swinging",
            "barely swinging",
            "after swinging",
            "and did not settle",
            "still short",
            "ended the run short",
            "lost control",
            "completed the run",
            "more than 100%",
            "Before the disturbance",
        )
        if text in said
    }
    assert len(told) == 12, told  # every branch is reached by the cases above

    def js(s: RunScore) -> dict:
        return {
            "total_error": s.total_error,
            "overshoot": s.overshoot,
            "settle_steps": s.settle_steps,
            "settled": s.settled,
            "failed": s.failed,
        }

    script = (
        "const fs = require('fs');"
        "const cases = JSON.parse(fs.readFileSync(0, 'utf8'));"
        f"require({json.dumps(str(SIM_JS))});"
        "const S = globalThis.FMSim;"
        "process.stdout.write(JSON.stringify(cases.map(([run, pushed]) => S.story(run, pushed))));"
    )
    done = subprocess.run(
        [node, "-e", script],
        input=json.dumps([[js(s), pushed] for s, pushed in cases]),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    assert got == want
