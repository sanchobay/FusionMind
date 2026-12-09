"""Four-outcome decision rule from the proposed ADR-007 Part B (not yet frozen).

Source of the rule: the "Exact outcome rule [S]" in the December 7-8 Part B proposal
(Sanzhar's package, ``Publication-v3/preview/docs/ADR-007.md`` lines 74-83, and the
December 7 human approval record lines 33-40), which transcribes the December 2 design.
``origin/main`` ``docs/ADR-007.md`` line 37 still says Part B has "none fixed yet".

Contrast: delta = C - B2 per paired case, where C is the cross-entropy search and B2 the
grid. Lower IAE is better, so a negative delta favours the cross-entropy search.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from math import floor, inf, isfinite, isnan

from fusionmind.stats import lower_median, paired_bootstrap

MARGIN = 0.5
"""Practical margin in IAE units (proposal table row "interval and decision margins")."""
FAILURE_CAP = 0.05
"""Inclusive cap on observed failures per primary controller (same row)."""
PRIMARY_N = 400
"""Primary E-P cases: "400 test cases per family" (proposal row U-19)."""
BOOTSTRAP_RESAMPLES = 9_999
BOOTSTRAP_SEED = 20_261_203

CEM_BETTER = "cross-entropy better"
GRID_BETTER = "grid better"
NO_PRACTICAL_DIFFERENCE = "no practical difference"
UNCLEAR = "unclear"
OUTCOMES = (CEM_BETTER, GRID_BETTER, NO_PRACTICAL_DIFFERENCE, UNCLEAR)


@dataclass(frozen=True)
class Decision:
    outcome: str
    rule: int
    """Number of the proposal's rule (1-6) that produced the outcome."""
    reason: str
    over_cap: tuple[str, ...] = ()


def failure_cap_count(n: int, cap: float = FAILURE_CAP) -> int:
    """Largest failure count that still passes the inclusive cap (20 of 400)."""
    return floor(Fraction(str(cap)) * _count(n, "n", positive=True))


def _count(value, name: str, *, positive: bool = False) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer")
    if value < (1 if positive else 0):
        raise ValueError(f"{name} must be {'positive' if positive else 'nonnegative'}")
    return value


def _endpoint(value) -> float | None:
    """A finite float, or None for missing, NaN, infinite or "unbounded" endpoints."""
    if value is None or isinstance(value, (bool, str)):
        return None
    value = float(value)
    return value if isfinite(value) else None


def decide(
    lower,
    upper,
    *,
    c_only: int,
    b_only: int,
    both: int,
    n: int = PRIMARY_N,
    margin: float = MARGIN,
    cap: float = FAILURE_CAP,
) -> Decision:
    """Apply rules 1-6 in order to the 95% CI [lower, upper] of the C - B2 median."""
    c, b, j, n = (
        _count(c_only, "c_only"),
        _count(b_only, "b_only"),
        _count(both, "both"),
        _count(n, "n", positive=True),
    )
    if c + b + j > n:
        raise ValueError("failure counts exceed the number of paired cases")
    if not (isinstance(margin, (int, float)) and isfinite(margin) and margin > 0):
        raise ValueError("margin must be a positive finite number")
    if not (isinstance(cap, (int, float)) and 0 <= cap < 1):
        raise ValueError("cap must be in [0, 1)")

    limit = failure_cap_count(n, cap)
    over = tuple(
        name
        for name, total in (("cross-entropy", c + j), ("grid", b + j))
        if total > limit
    )
    if over:
        return Decision(
            UNCLEAR,
            1,
            f"failures above the cap of {limit} of {n}: {', '.join(over)}",
            over,
        )

    low, high = _endpoint(lower), _endpoint(upper)
    if low is None or high is None:
        return Decision(UNCLEAR, 2, "missing, NaN or unbounded interval endpoint")
    if low > high:
        raise ValueError("lower endpoint exceeds upper endpoint")

    if high < -margin and c <= b:
        return Decision(CEM_BETTER, 3, f"U < -{margin} and c <= b")
    if low > margin and b <= c:
        return Decision(GRID_BETTER, 4, f"L > +{margin} and b <= c")
    if low > -margin and high < margin:
        return Decision(NO_PRACTICAL_DIFFERENCE, 5, f"-{margin} < L and U < +{margin}")
    if high < -margin or low > margin:
        return Decision(
            UNCLEAR, 6, "the interval favours the controller with more failures"
        )
    return Decision(UNCLEAR, 6, "the interval reaches or crosses a margin")


def _failed(value) -> bool:
    return value is None or isnan(float(value)) or not isfinite(float(value))


@dataclass(frozen=True)
class PairedSummary:
    n: int
    c_only: int
    b_only: int
    both: int
    median_delta: float | str | None
    ci95: tuple | None
    decision: Decision


def paired_deltas(
    c_iae: Sequence, b_iae: Sequence
) -> tuple[list[float], int, int, int]:
    """ADR-008 encoding: C-only failure +inf, B2-only -inf, both failed 0."""
    if len(c_iae) != len(b_iae):
        raise ValueError("paired sequences must have the same length")
    deltas, c, b, j = [], 0, 0, 0
    for left, right in zip(c_iae, b_iae, strict=True):
        lf, rf = _failed(left), _failed(right)
        if lf and rf:
            j += 1
            deltas.append(0.0)
        elif lf:
            c += 1
            deltas.append(inf)
        elif rf:
            b += 1
            deltas.append(-inf)
        else:
            deltas.append(float(left) - float(right))
    return deltas, c, b, j


def decide_from_iae(
    c_iae: Sequence,
    b_iae: Sequence,
    *,
    resamples: int = BOOTSTRAP_RESAMPLES,
    seed: int = BOOTSTRAP_SEED,
    margin: float = MARGIN,
    cap: float = FAILURE_CAP,
) -> PairedSummary:
    """Paired per-case IAEs (None or NaN = failure) to the four-outcome decision."""
    deltas, c, b, j = paired_deltas(c_iae, b_iae)
    if not deltas:
        decision = Decision(UNCLEAR, 2, "no paired cases")
        return PairedSummary(0, 0, 0, 0, None, None, decision)
    ci = paired_bootstrap(
        [("step", delta) for delta in deltas], resamples=resamples, seed=seed
    )
    median = lower_median(deltas)
    decision = decide(
        ci[0], ci[1], c_only=c, b_only=b, both=j, n=len(deltas), margin=margin, cap=cap
    )
    shown = median if isfinite(median) else ("+inf" if median > 0 else "-inf")
    return PairedSummary(len(deltas), c, b, j, shown, tuple(ci), decision)
