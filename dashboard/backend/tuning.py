"""Grid search vs CEM at an equal budget on the dev split (what-if, in-sample).

Port of ``stand/tuning_demo.py`` (branch ``wispo/stand-demo``). Only public,
dev-only APIs: ``PIDObjective`` without ``tune_access`` refuses non-dev keys,
``GridSearch`` and ``CEM`` are the repository tuners.

The settings below are [S] demo settings chosen for the booth. They are NOT
the pre-registered settings (those arrive with the protocol lock, G2). Whether
live dev tuning is allowed under NFR-06 is open (GAPS_FOR_SANZHAR.md item 2).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from fusionmind.tuning.cem import CEM
from fusionmind.tuning.common import (
    GainBounds,
    Gains,
    ObjectiveEpisode,
    PIDObjective,
    TuningResult,
)
from fusionmind.tuning.grid import GridSearch

from .episodes import DevEpisode, family_episodes, require_dev, suite

# The T-tune block in configs/experiments/tier1-v1.toml tunes on the step
# family; the demo mirrors that choice on the dev split.
TUNING_FAMILY = "step"


@dataclass(frozen=True)
class DemoSettings:
    """[S] Demo settings chosen for the booth. NOT the pre-registered settings."""

    budget: int = 64  # candidate evaluations, identical for grid and CEM
    grid_counts: tuple[int, int, int] = (4, 4, 4)  # 4 x 4 x 4 = 64 points
    cem_population: int = 16  # 4 generations x 16 = 64 candidates
    cem_elite: int = 4
    cem_sigma0: float = 0.25
    cem_sigma_min: float = 0.02
    seed: int = 2026  # fixed CEM seed -> deterministic
    kp_bounds: tuple[float, float] = (0.1, 2.5)
    ki_bounds: tuple[float, float] = (0.0, 0.6)
    kd_bounds: tuple[float, float] = (0.0, 1.5)
    # Start values of the "Your gains" sliders ([S], not a baseline).
    start: tuple[float, float, float] = (1.8, 0.4, 0.0)

    @property
    def bounds(self) -> GainBounds:
        return GainBounds(
            Gains(self.kp_bounds[0], self.ki_bounds[0], self.kd_bounds[0]),
            Gains(self.kp_bounds[1], self.ki_bounds[1], self.kd_bounds[1]),
        )

    @property
    def generations(self) -> int:
        return self.budget // self.cem_population


SETTINGS = DemoSettings()


def tuning_cases() -> tuple[DevEpisode, ...]:
    return family_episodes(TUNING_FAMILY)


def objective() -> PIDObjective:
    """The repository objective J(g) = mean IAE over the dev step episodes."""
    cases = tuning_cases()
    s = suite()
    episodes = [ObjectiveEpisode(require_dev(ep.inputs), s) for ep in cases]
    return PIDObjective(episodes, ratio=cases[0].ratio, epsilon=s.epsilon.value)


@dataclass(frozen=True)
class DemoTuning:
    grid: TuningResult
    cem: TuningResult
    settings: DemoSettings


@lru_cache(maxsize=4)
def run_demo_tuning(settings: DemoSettings = SETTINGS) -> DemoTuning:
    """Run grid search and CEM on the dev step episodes with an equal budget."""
    bounds = settings.bounds
    grid = GridSearch(*settings.grid_counts).tune(objective(), bounds, settings.budget)
    cem = CEM(
        settings.cem_population,
        settings.cem_elite,
        settings.cem_sigma0,
        settings.cem_sigma_min,
    ).tune(objective(), bounds, settings.budget, settings.seed)
    return DemoTuning(grid, cem, settings)


@lru_cache(maxsize=256)
def mean_iae(gains: tuple[float, float, float]) -> float:
    """Score exactly as the tuners do (the same objective); +inf on failure."""
    return objective()(Gains(*gains)).score


def best_so_far(result: TuningResult) -> list[float]:
    """Best objective value after each candidate evaluation, in budget order."""
    out, best = [], float("inf")
    for record in sorted(result.candidates, key=lambda c: c.candidate_index):
        best = min(best, record.result.score)
        out.append(best)
    return out


def gains_tuple(result: TuningResult) -> tuple[float, float, float]:
    g = result.selected.gains
    return (g.Kp, g.Ki, g.Kd)
