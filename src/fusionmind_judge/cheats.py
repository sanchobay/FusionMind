"""Three ways to rig a comparison of two tuning methods, and what the protocol does.

A demonstration on made-up data with a fixed seed (label: ``DEMO_LABEL``). Nothing here
uses the project's cases or results, and nothing here says how the project's two tuning
methods compare.

The made-up world
-----------------
A method tunes two settings in the unit square. Every case has its own best settings,
scattered around one point; the error of settings on a case grows with the squared
distance from that case's best settings, plus a fixed per-case wobble (the same
settings on the same case always give the same error). Lower error is better.

Method A and Method B are **the same search**: random tries in the square, keep the
settings with the lowest mean error on the tuning cases. So a fair judge should find
no practical difference between them. Any "advantage" one of them shows is made by
how the comparison was run.

The three rigged comparisons (``CHEATS``)
-----------------------------------------
- ``budget``: Method A gets many more tries than Method B.
- ``peek``: Method A is scored on the very cases it was tuned on; Method B on new ones.
- ``seeds``: Method A is run with many seeds and only its best run is reported.

The protocol (``RULES``) checks the set-up of a comparison before it believes it:
equal budget, check cases kept apart from tuning cases, one seed fixed in advance. Its
own comparison (:func:`honest`) follows those rules and applies the project's
four-outcome decision rule (``fusionmind_devanalysis.decision``, used unchanged as a
library) to the paired per-case errors.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from fusionmind_devanalysis.decision import (
    CEM_BETTER,
    GRID_BETTER,
    NO_PRACTICAL_DIFFERENCE,
    UNCLEAR,
    decide_from_iae,
)

from . import DEMO_LABEL

SEED = 20261211  # the fixed seed of the demonstration
TUNING_CASES = 10
CHECK_CASES = 200
CASE_POOL = TUNING_CASES + CHECK_CASES  # tuning cases first, then the check cases
CENTER = (0.62, 0.38)
SPREAD = 0.08  # scatter of the cases' best settings
STEEPNESS = 12.0  # error per squared unit of distance
WOBBLE = 0.3  # standard deviation of the per-case wobble
FLOOR = 0.0
FAIR_BUDGET = 100  # tries per method in the protocol's own comparison
MARGIN = 0.2  # practical margin, in error units of this made-up world
RESAMPLES = 2000  # bootstrap resamples for the decision rule (demonstration size)

# Outcome names of the decision rule, said for "Method A minus Method B".
OUTCOME_WORDS = {
    CEM_BETTER: "Method A has lower error",
    GRID_BETTER: "Method B has lower error",
    NO_PRACTICAL_DIFFERENCE: "No practical difference",
    UNCLEAR: "Unclear: the test does not settle it",
}

_A, _B = 1, 2  # stream tags of the two methods


@dataclass(frozen=True)
class Setup:
    """How a comparison is run. The fair set-up is ``Setup()``."""

    budget_a: int = FAIR_BUDGET
    budget_b: int = FAIR_BUDGET
    a_scored_on_tuning_cases: bool = False
    seeds_tried_a: int = 1

    def __post_init__(self) -> None:
        for name in ("budget_a", "budget_b", "seeds_tried_a"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")


@dataclass(frozen=True)
class Rule:
    key: str
    name: str
    question: str


RULES = (
    Rule("budget", "Equal budget", "Did both methods get the same number of tries?"),
    Rule(
        "cases",
        "Separate check cases",
        "Were both methods scored on cases neither was tuned on?",
    ),
    Rule(
        "seed",
        "One seed, fixed in advance",
        "Was each method run once, with a seed chosen before any score was seen?",
    ),
)


@dataclass(frozen=True)
class Broken:
    rule: Rule
    why: str


def judge(setup: Setup) -> tuple[Broken, ...]:
    """The rules a set-up breaks, in the order of ``RULES``; empty for a fair set-up."""
    found = []
    if setup.budget_a != setup.budget_b:
        found.append(
            Broken(
                RULES[0],
                f"Method A had {setup.budget_a} tries, Method B {setup.budget_b}.",
            )
        )
    if setup.a_scored_on_tuning_cases:
        found.append(
            Broken(
                RULES[1],
                "Method A was scored on the same cases it was tuned on.",
            )
        )
    if setup.seeds_tried_a > 1:
        found.append(
            Broken(
                RULES[2],
                f"Method A was run {setup.seeds_tried_a} times and only its best run was kept.",
            )
        )
    return tuple(found)


@dataclass(frozen=True)
class Cheat:
    key: str
    title: str
    question: str
    rigged: Setup
    knob: str  # what the visitor turns


CHEATS = (
    Cheat(
        "budget",
        "Give one method more tries",
        "What if Method A gets more tries than Method B?",
        Setup(budget_a=50, budget_b=5),
        "Tries for Method A (Method B gets 5)",
    ),
    Cheat(
        "peek",
        "Score on the cases it was tuned on",
        "What if Method A is scored on the cases it already saw?",
        Setup(a_scored_on_tuning_cases=True),
        "Score Method A on the cases it was tuned on",
    ),
    Cheat(
        "seeds",
        "Keep only the luckiest run",
        "What if Method A runs many times and keeps only its best run?",
        Setup(budget_a=5, budget_b=5, seeds_tried_a=20),
        "Runs of Method A to pick the best from (Method B runs once)",
    ),
)
CHEAT = {cheat.key: cheat for cheat in CHEATS}


@lru_cache(maxsize=4)
def _cases(seed: int) -> np.ndarray:
    """The best settings of every case in the pool (tuning cases first)."""
    rng = np.random.default_rng([seed, 0])
    return np.asarray(CENTER) + SPREAD * rng.standard_normal((CASE_POOL, 2))


def _wobble(seed: int, candidate: int) -> np.ndarray:
    """The fixed per-case wobble of one candidate, for every case in the pool."""
    return np.random.default_rng([seed, 1, candidate]).normal(0.0, WOBBLE, CASE_POOL)


def _errors(
    seed: int, candidate: int, settings: np.ndarray, cases: slice
) -> np.ndarray:
    best = _cases(seed)[cases]
    base = 1.0 + STEEPNESS * np.sum((settings - best) ** 2, axis=1)
    return np.maximum(base + _wobble(seed, candidate)[cases], FLOOR)


TUNING = slice(0, TUNING_CASES)
CHECK = slice(TUNING_CASES, CASE_POOL)


@dataclass(frozen=True)
class Tuned:
    candidate: int
    settings: tuple[float, float]
    tuning_error: float  # mean error on the tuning cases (what the search saw)


def _search(seed: int, run: int, method: int, budget: int) -> Tuned:
    """Random search: ``budget`` tries, keep the lowest mean error on the tuning cases."""
    rng = np.random.default_rng([seed, 2, method, run])
    tries = rng.random((budget, 2))
    ids = rng.integers(0, 2**62, budget)
    means = [
        float(_errors(seed, int(i), t, TUNING).mean())
        for i, t in zip(ids, tries, strict=True)
    ]
    best = int(np.argmin(means))
    return Tuned(
        int(ids[best]), (float(tries[best][0]), float(tries[best][1])), means[best]
    )


def _check_errors(seed: int, tuned: Tuned) -> np.ndarray:
    return _errors(seed, tuned.candidate, np.asarray(tuned.settings), CHECK)


@dataclass(frozen=True)
class Claim:
    """What a comparison reports: the mean error of each method and who looks ahead."""

    error_a: float
    error_b: float

    @property
    def a_ahead(self) -> bool:
        return self.error_a < self.error_b

    @property
    def gap_percent(self) -> float:
        """How much lower A's error is than B's, in percent of B's (negative: higher)."""
        return 100.0 * (self.error_b - self.error_a) / self.error_b


def rigged(setup: Setup, seed: int = SEED) -> Claim:
    """The comparison as the cheater runs it, and the numbers the cheater reports."""
    b = _search(seed, 0, _B, setup.budget_b)
    error_b = float(_check_errors(seed, b).mean())
    runs = [
        _search(seed, run, _A, setup.budget_a) for run in range(setup.seeds_tried_a)
    ]
    if setup.a_scored_on_tuning_cases:
        # the tuning cases are the ones the search already saw: its own best score
        error_a = min(run.tuning_error for run in runs)
    else:
        error_a = min(float(_check_errors(seed, run).mean()) for run in runs)
    return Claim(error_a, error_b)


@dataclass(frozen=True)
class Verdict:
    """The protocol's own comparison: equal budget, separate cases, one fixed seed."""

    claim: Claim
    outcome: str
    words: str
    reason: str
    median_gap: float
    interval: tuple[float, float]
    cases: int
    budget: int
    margin: float


@lru_cache(maxsize=8)
def honest(seed: int = SEED) -> Verdict:
    """Run both methods by the rules and apply the four-outcome decision rule."""
    a = _search(seed, 0, _A, FAIR_BUDGET)
    b = _search(seed, 0, _B, FAIR_BUDGET)
    errors_a, errors_b = _check_errors(seed, a), _check_errors(seed, b)
    summary = decide_from_iae(
        [float(x) for x in errors_a],
        [float(x) for x in errors_b],
        resamples=RESAMPLES,
        seed=seed,
        margin=MARGIN,
    )
    low, high = summary.ci95
    return Verdict(
        Claim(float(errors_a.mean()), float(errors_b.mean())),
        summary.decision.outcome,
        OUTCOME_WORDS[summary.decision.outcome],
        summary.decision.reason,
        float(summary.median_delta),
        (float(low), float(high)),
        summary.n,
        FAIR_BUDGET,
        MARGIN,
    )


@dataclass(frozen=True)
class Trial:
    """One rigged comparison, what the judge found, and the protocol's own answer."""

    cheat: Cheat | None
    setup: Setup
    claim: Claim
    broken: tuple[Broken, ...]
    verdict: Verdict
    label: str = DEMO_LABEL

    @property
    def caught(self) -> bool:
        return bool(self.broken)


def trial(setup: Setup, cheat: Cheat | None = None, seed: int = SEED) -> Trial:
    return Trial(cheat, setup, rigged(setup, seed), judge(setup), honest(seed))
