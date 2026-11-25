"""Preliminary deterministic B2 grid search (accepted ADR-006 A2 and A6)."""

from collections.abc import Iterator
from dataclasses import dataclass
from itertools import pairwise, product
from math import prod
from typing import ClassVar

from ..parameters import ConfigError, nonnegative_int
from .common import CandidateBudget, GainBounds, Gains, Objective, TuningResult


def _axis(lower: float, upper: float, count: int) -> tuple[float, ...]:
    values = (
        lower,
        *(lower + i * (upper - lower) / (count - 1) for i in range(1, count - 1)),
        upper,
    )
    if any(left >= right for left, right in pairwise(values)):
        raise ConfigError(
            "grid resolution does not yield distinct floating-point gains"
        )
    return values


@dataclass(frozen=True)
class GridSearch:
    n_Kp: int
    n_Ki: int
    n_Kd: int
    name: ClassVar[str] = "B2"

    def __post_init__(self) -> None:
        if any(
            nonnegative_int(count, "grid axis count") < 2
            for count in (self.n_Kp, self.n_Ki, self.n_Kd)
        ):
            raise ConfigError("each grid axis requires at least two points")

    def candidates(self, bounds: GainBounds, budget_candidates: int) -> Iterator[Gains]:
        counts = (self.n_Kp, self.n_Ki, self.n_Kd)
        if prod(counts) != nonnegative_int(budget_candidates, "candidate budget"):
            raise ConfigError(
                "the product of grid axis counts must equal the candidate budget"
            )

        names = ("Kp", "Ki", "Kd")
        axes = [
            _axis(getattr(bounds.lower, name), getattr(bounds.upper, name), count)
            for name, count in zip(names, counts, strict=True)
        ]
        return (Gains(*point) for point in product(*axes))

    def tune(
        self,
        objective: Objective,
        bounds: GainBounds,
        budget_candidates: int,
        seed: int | None = None,
    ) -> TuningResult:
        """Use the shared tuner interface. B2 consumes no random seed."""
        points = self.candidates(bounds, budget_candidates)
        budget = CandidateBudget(self.name, objective, budget_candidates)
        for gains in points:
            budget.evaluate(gains)
        return budget.finish()
