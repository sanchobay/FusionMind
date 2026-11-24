"""Legacy feedforward plus proportional controller (TRD §3.6)."""

from ..parameters import ConfigError, finite_float


class LegacyFFP:
    name = "legacy_ffp"

    def __init__(self, Kp: float) -> None:
        self.Kp = finite_float(Kp, "Kp")
        if self.Kp < 0:
            raise ConfigError("Kp must be non-negative")

    def reset(
        self,
        limits: tuple[float, float],
        u_init: float,
        r0: float,
        y0: float,
        dt: float,
    ) -> None:
        pass

    def act(self, k: int, r: float, y_meas: float) -> float:
        return r + self.Kp * (r - y_meas)

    def observe_applied(self, k: int, u_cmd: float, u_applied: float) -> None:
        pass
