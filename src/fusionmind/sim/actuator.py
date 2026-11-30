"""Actuator clipping and transport delay (TRD §3.4)."""

from collections import deque
from math import isfinite

from ..parameters import ConfigError, finite_float, nonnegative_int


def clip(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


class Actuator:
    def __init__(
        self, u_min: float, u_max: float, delay_steps: int, u_init: float
    ) -> None:
        self.u_min = finite_float(u_min, "u_min")
        self.u_max = finite_float(u_max, "u_max")
        u_init = finite_float(u_init, "u_init")
        if self.u_min >= self.u_max or not self.u_min <= u_init <= self.u_max:
            raise ConfigError("invalid actuator limits or initial applied command")
        self._initial_steps = nonnegative_int(delay_steps, "delay_steps")
        self._u_init = u_init
        self._delay: deque[float] = deque()

    def apply(self, u_cmd: float) -> tuple[float, bool]:
        if not isfinite(u_cmd):
            raise ConfigError("u_cmd must be finite")
        u_applied = clip(u_cmd, self.u_min, self.u_max)
        return u_applied, u_applied != u_cmd

    def delayed(self, u_applied: float) -> float:
        self._delay.append(u_applied)
        if self._initial_steps:
            # The initial slots all hold u_init, so count them without allocating them.
            self._initial_steps -= 1
            return self._u_init
        return self._delay.popleft()
