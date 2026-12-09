"""What the bench says about one run, in plain words.

Everything here is computed from the core's own metrics of that run
(``fusionmind.metrics.measure``): total error (IAE), overshoot, settling time
and the failure flag. Nothing is typed in and no new metric is defined.

Two kinds of sentence:

- :func:`story` is what a visitor reads (the jury view, ``backend/mode.py``):
  one sentence about ONE controller in ONE run. Did the output reach the new
  target and stay there, after how many steps, and how far did it swing past
  it. It compares nothing and names no other controller.
- :func:`verdict` and :func:`wasted` compare two controllers of one run. They
  are printed in the developer view only.

Rules of the comparison (ROUND4 brief, section 3):

- Total error is the study's primary score, so it decides who "did better".
  It covers the whole run, the disturbance included.
- A difference under 10% is "about the same" (the larger is less than 1.1
  times the smaller).
- Overshoot and the time to settle are added only when they differ. The core
  measures both on the NEW TARGET, from the moment it changes until the
  disturbance arrives (ADR-008). So they get a sentence of their own, and when
  a disturbance ended that stretch the sentence starts "Before the
  disturbance": after it the trace may well cross the target, and the reader
  can see that on the display.
- A swing under half a percent beside a real one is "barely swung past": a
  ratio to it would be a large number about almost nothing (0.2% against
  98.6% is "more than 100x as far").
- A run the core marks as failed is said to have failed.

Ratios are written "N× as large as" and "N× as far": "N× lower" has no agreed
arithmetic meaning.

The bench runs in the browser, so ``assets/sim.js`` holds a line-by-line copy
of :func:`story`, :func:`verdict` and :func:`wasted`. The copy is checked on
every load against the sentences made here for the reference runs
(``bench.payload``). All arithmetic below is on integers or on a single
division, so the two languages give the same characters.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

SAME_BELOW = 1.1  # "about the same" while larger / smaller is under this
SWING_FLOOR = (
    0.5  # both overshoots under half a percent of the change: nothing to tell apart
)
NO_SWING_BELOW = (
    0.05  # an overshoot the score table prints as 0.0%: "did not swing past"
)


@dataclass(frozen=True)
class RunScore:
    """What the verdict reads from one controller's run."""

    total_error: float | None  # IAE; None when the run failed
    overshoot: float | None  # percent of the target change; None without a step window
    settle_steps: int | None  # steps until the output stays inside the 2% band
    settled: bool | None  # False when it was still outside the band at the window's end
    failed: bool = False


@dataclass(frozen=True)
class Verdict:
    winner: str  # "a", "b", "tie" or "none" (both failed)
    lead: str  # the answer in three words or fewer
    rest: str  # the numbers behind it

    @property
    def text(self) -> str:
        return f"{self.lead}: {self.rest}"


def times(ratio: float) -> str:
    """A ratio as it is printed: 2.1, 3, 14, or "more than 100"."""
    if not math.isfinite(ratio) or ratio >= 100:
        return "more than 100"
    if ratio >= 10:
        return str(math.floor(ratio + 0.5))
    tenths = math.floor(ratio * 10 + 0.5)
    whole, frac = divmod(tenths, 10)
    return str(whole) if frac == 0 else f"{whole}.{frac}"


def _ratio(larger: float, smaller: float) -> float:
    return math.inf if smaller <= 0 else larger / smaller


def compare(a: float, b: float) -> tuple[str, float]:
    """Lower is better. Returns (side that did better or "same", ratio)."""
    low, high = min(a, b), max(a, b)
    if high <= 0:
        return "same", 1.0
    ratio = _ratio(high, low)
    if ratio < SAME_BELOW:
        return "same", ratio
    return ("a" if a < b else "b"), ratio


def swing(a: RunScore, b: RunScore) -> tuple[str, float] | None:
    """Overshoot: (side that swung less or "same", ratio); inf when that side did not overshoot."""
    if a.overshoot is None or b.overshoot is None:
        return None
    if max(a.overshoot, b.overshoot) < SWING_FLOOR:
        return "same", 1.0
    none_a, none_b = a.overshoot < NO_SWING_BELOW, b.overshoot < NO_SWING_BELOW
    if none_a or none_b:
        return ("a" if none_a else "b"), math.inf
    return compare(a.overshoot, b.overshoot)


def _settle(a: RunScore, b: RunScore) -> tuple[str, bool] | None:
    """Time to settle: (side, only_one_settled), or None when it does not tell them apart."""
    if (
        a.settled is None
        or b.settled is None
        or a.settle_steps is None
        or b.settle_steps is None
    ):
        return None
    if a.settled and b.settled:
        side, _ = compare(float(a.settle_steps), float(b.settle_steps))
        return None if side == "same" else (side, False)
    if a.settled or b.settled:
        return ("a" if a.settled else "b"), True
    return None


def _other(side: str) -> str:
    return "b" if side == "a" else "a"


def verdict(a: RunScore, b: RunScore, pushed: bool = False) -> Verdict:
    """One line for one run. ``a`` and ``b`` ran on identical inputs.

    ``pushed``: a disturbance arrived after the new target and ended the
    measured stretch there. The swing and the time to settle are then facts
    about the run before the disturbance, and the sentence says so.
    """
    if a.failed and b.failed:
        return Verdict(
            "none", "Both failed", "A and B lost control; their output ran away."
        )
    if a.failed or b.failed:
        win = "b" if a.failed else "a"
        won, lost = win.upper(), _other(win).upper()
        return Verdict(
            win,
            f"{won} did better",
            f"{lost} lost control (its output ran away); {won} completed the run.",
        )

    error_side, error_ratio = compare(a.total_error, b.total_error)
    swung = swing(a, b)
    settle = _settle(a, b)
    score = {"a": a, "b": b}

    # the way to the new target: swing past it, then the time to settle on it
    parts = []
    if swung is not None and swung[0] != "same":
        less, more = swung[0].upper(), _other(swung[0]).upper()
        if math.isinf(swung[1]):
            parts.append(f"{less} did not swing past the new target")
        elif score[swung[0]].overshoot < SWING_FLOOR:
            # the table shows it (0.1% to 0.4%), so it is not "did not"; and it is no base for a ratio
            parts.append(f"{less} barely swung past the new target")
        else:
            parts.append(
                f"{more} swung past the new target {times(swung[1])}× as far as {less}"
            )
    if settle is not None:
        side, only = settle
        on = "it" if parts else "the new target"
        if only:
            parts.append(f"only {side.upper()} settled on {on}")
        else:
            parts.append(
                f"{side.upper()} settled on {on} sooner ({score[side].settle_steps} steps "
                f"against {score[_other(side)].settle_steps})"
            )
    tail = ""
    if parts:
        said = ", and ".join(parts)
        tail = (
            " "
            + (
                "Before the disturbance, " + said
                if pushed
                else said[0].upper() + said[1:]
            )
            + "."
        )

    if error_side != "same":
        won, lost = error_side.upper(), _other(error_side).upper()
        rest = f"{lost}'s total error was {times(error_ratio)}× as large as {won}'s."
        return Verdict(error_side, f"{won} did better", rest + tail)
    return Verdict("tie", "About the same", "total errors less than 10% apart." + tail)


def wasted(a: RunScore, b: RunScore) -> str:
    """The relative line of the Mars example (developer view). No absolute figure, ever.

    "Output wasted on corrections" is TAKEN AS proportional to the run's total
    error (an assumption of the illustration, printed under the view), so the
    ratio is the ratio of the two total errors on the bench.
    """
    if a.failed or b.failed:
        return "No comparison: a run failed."
    side, ratio = compare(a.total_error, b.total_error)
    if side == "same":
        return "A and B wasted about the same output on corrections."
    less, more = side.upper(), _other(side).upper()
    return f"{more} wasted {times(ratio)}× as much output on corrections as {less}."


def story(run: RunScore, pushed: bool = False) -> str:
    """One sentence about one controller in one run. No comparison.

    Read from the core's metrics of the measured stretch: from the step where
    the target changes until a disturbance arrives or the run ends (ADR-008).

    - ``settled``: the output was inside the core's band around the new target
      (2% of the change) at the end of that stretch; ``settle_steps`` is the
      number of steps after which it stayed inside.
    - ``overshoot``: how far the output went past the new target, in percent
      of the change. Under :data:`SWING_FLOOR` it is far inside the band, so a
      run that did not settle with so small a swing ended SHORT of the target.

    ``pushed``: a disturbance ended the measured stretch, so the sentence is
    about the run before it and says so.
    """
    if run.failed:
        return "The controller lost control: its output ran away."
    if run.overshoot is None or run.settled is None or run.settle_steps is None:
        return "The controller completed the run."
    swung = run.overshoot >= SWING_FLOOR
    if run.settled:
        steps = "1 step" if run.settle_steps == 1 else f"{run.settle_steps} steps"
        said = f"the output took {steps} to reach the new target and stay there"
        if swung:
            said += f", after swinging past it by {times(run.overshoot)}% of the change"
        elif run.overshoot < NO_SWING_BELOW:
            said += ", without swinging past it"
        else:
            said += ", barely swinging past it"
    elif swung:
        said = (
            f"the output swung past the new target by {times(run.overshoot)}% of the change "
            "and did not settle on it"
        )
    elif pushed:
        said = "the output did not settle on the new target: it was still short of it"
    else:
        said = (
            "the output did not settle on the new target: it ended the run short of it"
        )
    return (
        "Before the disturbance, " + said if pushed else said[0].upper() + said[1:]
    ) + "."
