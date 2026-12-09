"""Harder models for illustration: two lags in a row, and a smooth input limit.

Label for every output made with this module: exploratory · dev split · not evidence.

Both models are still simplified and dimensionless, like the one-equation model of the
core package. They describe no device. They follow the core's plant interface, so the
core's own episode runner, actuator, transport delay and controllers are used as they
are. Both keep the core's time step of 1.
"""

from dataclasses import dataclass
from math import tanh

from fusionmind.parameters import ConfigError, finite_float
from fusionmind.plants.base import PlantParams, PlantState
from fusionmind.plants.surrogate import advance_state


def _check(p: PlantParams, dt: float) -> None:
    if finite_float(dt, "dt") != 1.0:
        raise ConfigError("the exploratory models require dt = 1")
    if p.state_bounds is not None:
        # Legacy option of the one-equation model only (TRD §3.7).
        raise ConfigError("the exploratory models do not support state bounds")


@dataclass(frozen=True)
class SecondOrderState:
    x1: float  # state of the lag that receives the command
    x2: float  # state of the lag that follows it; this is the output


@dataclass(frozen=True)
class SecondOrderPlant:
    """Two lags in a row, each of the core model's own form.

    ``x1[k+1] = x1[k] + alpha * (K * u_eff[k] - x1[k]) + w[k]`` and
    ``x2[k+1] = x2[k] + beta * (x1[k] - x2[k])``. The output is ``x2``.

    ``alpha``, ``K`` and the transport delay come from the episode, as in the core.
    ``beta`` (0 < beta <= 1) belongs to this model. Both states start at ``x0``, so the
    model starts at rest whenever the one-equation model does. With ``beta = 1`` the
    output repeats the one-equation model one step later, up to rounding.
    """

    beta: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "beta", finite_float(self.beta, "beta"))
        if not 0 < self.beta <= 1:
            raise ConfigError("beta must satisfy 0 < beta <= 1")

    def initial_state(self, p: PlantParams, x0: float) -> SecondOrderState:
        _check(p, 1.0)
        return SecondOrderState(x0, x0)

    def step(
        self, s: SecondOrderState, u_eff: float, w: float, p: PlantParams, dt: float
    ) -> SecondOrderState:
        _check(p, dt)
        return SecondOrderState(
            advance_state(s.x1, u_eff, w, alpha=p.alpha, K=p.K),
            advance_state(s.x2, s.x1, 0.0, alpha=self.beta, K=1.0),
        )

    def output(self, s: SecondOrderState) -> float:
        return s.x2


@dataclass(frozen=True)
class SoftLimitPlant:
    """The one-equation model with a mild, smooth limit on its input.

    ``x[k+1] = x[k] + alpha * (K * g(u_eff[k]) - x[k]) + w[k]`` with
    ``g(u) = scale * tanh(u / scale)``. For a large ``scale`` it tends to the linear
    one-equation model. A starting command that holds the linear model at rest does
    not hold this one exactly at rest.
    """

    scale: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "scale", finite_float(self.scale, "scale"))
        if self.scale <= 0:
            raise ConfigError("scale must be positive")

    def initial_state(self, p: PlantParams, x0: float) -> PlantState:
        _check(p, 1.0)
        return PlantState(x0)

    def step(
        self, s: PlantState, u_eff: float, w: float, p: PlantParams, dt: float
    ) -> PlantState:
        _check(p, dt)
        limited = self.scale * tanh(u_eff / self.scale)
        return PlantState(advance_state(s.x, limited, w, alpha=p.alpha, K=p.K))

    def output(self, s: PlantState) -> float:
        return s.x
