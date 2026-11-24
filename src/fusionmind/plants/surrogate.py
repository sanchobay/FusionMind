"""Dimensionless Tier 1 first-order surrogate (TRD §3.7)."""

from ..parameters import ConfigError, finite_float
from .base import PlantParams, PlantState


def advance_state(x: float, u_eff: float, w: float, *, alpha: float, K: float) -> float:
    """Evaluate the recurrence, separate from the configuration domain checks."""
    return x + alpha * (K * u_eff - x) + w


class SurrogatePlant:
    @staticmethod
    def validate_dt(dt: float) -> None:
        if finite_float(dt, "dt") != 1.0:
            raise ConfigError("Tier 1 surrogate requires dt = 1")

    def initial_state(self, p: PlantParams, x0: float) -> PlantState:
        return PlantState(x0)

    def step(
        self, s: PlantState, u_eff: float, w: float, p: PlantParams, dt: float
    ) -> PlantState:
        self.validate_dt(dt)
        x = advance_state(s.x, u_eff, w, alpha=p.alpha, K=p.K)
        if p.state_bounds is not None:  # V0.1 compatibility only
            lower, upper = p.state_bounds
            x = max(lower, min(upper, x))
        return PlantState(x)

    def output(self, s: PlantState) -> float:
        return s.x
