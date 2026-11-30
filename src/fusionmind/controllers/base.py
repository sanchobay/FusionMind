"""Deterministic controller interface (TRD §3.3)."""

from typing import Protocol


class Controller(Protocol):
    name: str

    def reset(
        self,
        limits: tuple[float, float],
        u_init: float,
        r0: float,
        y0: float,
        dt: float,
    ) -> None: ...
    def act(self, k: int, r: float, y_meas: float) -> float: ...
    def observe_applied(self, k: int, u_cmd: float, u_applied: float) -> None: ...
