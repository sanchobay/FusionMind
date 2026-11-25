"""C-18 cross-entropy methodology with FusionMind's accepted A1 choices."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import ClassVar

import numpy as np

from ..parameters import ConfigError, finite_float, nonnegative_int
from .common import (
    CandidateBudget,
    CandidateRecord,
    GainBounds,
    Gains,
    Objective,
    PIDObjective,
    TuningResult,
)
from .nominal import NominalPlant


@dataclass(frozen=True)
class CEM:
    population_size: int
    elite_count: int
    sigma0: float
    sigma_min: float
    source_id: ClassVar[str] = "C-18"
    sampling_assumption: ClassVar[str] = (
        "[S] Independent Gaussian coordinates in the unit cube."
    )
    name: ClassVar[str] = "C"

    def __post_init__(self) -> None:
        population = nonnegative_int(self.population_size, "CEM population size")
        elite_count = nonnegative_int(self.elite_count, "CEM elite count")
        if not 2 <= elite_count < population:
            raise ConfigError("CEM requires 2 <= elite count < population size")
        for name in ("sigma0", "sigma_min"):
            spread = finite_float(getattr(self, name), name)
            if spread <= 0:
                raise ConfigError(f"{name} must be positive")
            object.__setattr__(self, name, spread)

    def tune(
        self,
        objective: Objective,
        bounds: GainBounds,
        budget_candidates: int,
        seed: int,
    ) -> TuningResult:
        return self._tune(self.name, objective, bounds, budget_candidates, seed)

    def tune_nominal(
        self,
        objective: PIDObjective,
        nominal: NominalPlant,
        bounds: GainBounds,
        budget_candidates: int,
        seed: int,
    ) -> TuningResult:
        return self._tune(
            "C_nom", objective.with_nominal(nominal), bounds, budget_candidates, seed
        )

    def _tune(
        self,
        name: str,
        objective: Objective,
        bounds: GainBounds,
        budget_candidates: int,
        seed: int,
    ) -> TuningResult:
        generations = self._generations(budget_candidates)
        seed = nonnegative_int(seed, "tuning seed")
        budget = CandidateBudget(name, objective, budget_candidates)
        self._search(
            bounds,
            generations,
            seed,
            lambda gains, iteration: budget.evaluate(gains, iteration=iteration),
        )
        return budget.finish()

    def verify_draw_order(
        self, bounds: GainBounds, seed: int, records: Sequence[CandidateRecord]
    ) -> None:
        """Replay the logged draws and scores without calling the objective."""
        recorded = iter(records)

        def read_record(gains: Gains, iteration: int) -> CandidateRecord:
            record = next(recorded)
            if record.gains != gains or record.iteration != iteration:
                raise ConfigError(
                    "logged CEM draws do not match the frozen seed and settings"
                )
            return record

        self._search(bounds, self._generations(len(records)), seed, read_record)

    def _generations(self, budget_candidates: int) -> int:
        generations, remainder = divmod(
            nonnegative_int(budget_candidates, "candidate budget"), self.population_size
        )
        if not generations or remainder:
            raise ConfigError(
                "CEM requires a positive candidate budget divisible by population size"
            )

        return generations

    def _search(
        self,
        bounds: GainBounds,
        generations: int,
        seed: int,
        evaluate: Callable[[Gains, int], CandidateRecord],
    ) -> None:
        rng = np.random.default_rng(seed)
        lower = np.array([bounds.lower.Kp, bounds.lower.Ki, bounds.lower.Kd])
        upper = np.array([bounds.upper.Kp, bounds.upper.Ki, bounds.upper.Kd])
        span = upper - lower
        mu = np.full(3, 0.5)
        sigma = np.full(3, self.sigma0)
        for iteration in range(generations):
            innovations = rng.standard_normal((self.population_size, 3))
            with np.errstate(over="ignore"):
                unit = np.clip(mu + sigma * innovations, 0, 1)
            # Set the endpoints exactly even when subtraction and addition round differently.
            gains = np.where(
                unit == 1, upper, np.clip(lower + unit * span, lower, upper)
            )
            records = [
                evaluate(Gains(*map(float, vector)), iteration) for vector in gains
            ]
            elite_indices = sorted(
                range(self.population_size), key=lambda index: records[index].rank
            )[: self.elite_count]
            elite = unit[elite_indices]
            mu = elite.mean(axis=0)
            sigma = np.maximum(elite.std(axis=0, ddof=0), self.sigma_min)
