"""Exogenous setpoint steps and half-open disturbance pulses."""

from dataclasses import dataclass

import numpy as np

from ..parameters import ConfigError, finite_float, nonnegative_int


@dataclass(frozen=True)
class StepSetpoint:
    initial: float
    target: float
    step: int

    def __post_init__(self) -> None:
        finite_float(self.initial, "initial setpoint")
        finite_float(self.target, "target setpoint")
        nonnegative_int(self.step, "setpoint step")

    def values(self, steps: int) -> np.ndarray:
        setpoint = np.full(steps, self.initial, dtype=np.float64)
        setpoint[self.step :] = self.target
        return setpoint


@dataclass(frozen=True)
class PulseDisturbance:
    level: float
    start: int
    end: int

    def __post_init__(self) -> None:
        finite_float(self.level, "disturbance level")
        nonnegative_int(self.start, "disturbance start")
        nonnegative_int(self.end, "disturbance end")
        if self.start > self.end:
            raise ConfigError("disturbance start must be at or before its end")

    def values(self, steps: int) -> np.ndarray:
        disturbance = np.zeros(steps, dtype=np.float64)
        disturbance[self.start : self.end] = self.level
        return disturbance
