"""Plant interface and validated sampled Tier 1 parameters."""

from dataclasses import dataclass
from typing import Protocol

from ..parameters import ConfigError, finite_float, nonnegative_int


@dataclass(frozen=True)
class PlantParams:
    alpha: float
    K: float
    d: int
    u_min: float
    u_max: float
    state_bounds: tuple[float, float] | None = None

    def __post_init__(self) -> None:
        for name in ("alpha", "K", "u_min", "u_max"):
            object.__setattr__(self, name, finite_float(getattr(self, name), name))
        if not 0 < self.alpha <= 1:
            raise ConfigError("alpha must satisfy 0 < alpha <= 1")
        if self.K <= 0:
            raise ConfigError("K must be positive")
        nonnegative_int(self.d, "d")
        if self.u_min >= self.u_max:
            raise ConfigError("u_min must be less than u_max")
        if self.state_bounds is not None:
            if (
                not isinstance(self.state_bounds, (tuple, list))
                or len(self.state_bounds) != 2
            ):
                raise ConfigError(
                    "state_bounds must contain a lower and an upper bound"
                )
            lower, upper = (
                finite_float(value, "state bound") for value in self.state_bounds
            )
            if lower >= upper:
                raise ConfigError("state bounds must be strictly ordered")
            object.__setattr__(self, "state_bounds", (lower, upper))


@dataclass(frozen=True)
class PlantState:
    x: float


class Plant(Protocol):
    def initial_state(self, p: PlantParams, x0: float) -> PlantState: ...
    def step(
        self, s: PlantState, u_eff: float, w: float, p: PlantParams, dt: float
    ) -> PlantState: ...
    def output(self, s: PlantState) -> float: ...
