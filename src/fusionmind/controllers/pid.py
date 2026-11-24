"""Parallel-form fixed PID with filtered measurement derivative (TRD §3.6)."""

from dataclasses import dataclass
from math import isfinite, sqrt

from ..config import ParameterConfig
from ..parameters import ConfigError, EvidenceTag, finite_float


@dataclass(frozen=True)
class PIDConfig:
    Kp: float
    Ki: float
    Kd: float
    N: int
    Tt: float | None = None
    Tf: float | None = None

    @classmethod
    def from_parameters(cls, parameters: ParameterConfig) -> "PIDConfig":
        """Resolve a fixed PID and verify the evidence tags of its overrides."""
        required = {"Kp", "Ki", "Kd", "N"}
        optional = {"Tt", "Tf"}
        names = {parameter.name for parameter in parameters.parameters}
        if not required <= names <= required | optional:
            raise ConfigError(
                "PID parameters must contain Kp, Ki, Kd and N, with optional Tt/Tf"
            )
        values = {}
        for parameter in parameters.parameters:
            name = parameter.name
            dtype = "int" if name == "N" else "float"
            if parameter.dtype != dtype or parameter.distribution != "fixed":
                raise ConfigError(f"{name}: expected a fixed {dtype} parameter")
            if (name in optional or name == "N") and parameter.tag != EvidenceTag.S:
                raise ConfigError(f"{name}: PID time overrides and N must have tag S")
            values[name] = parameter.value
        return cls(**values)

    def __post_init__(self) -> None:
        for name in ("Kp", "Ki", "Kd"):
            gain = finite_float(getattr(self, name), name)
            if gain < 0:
                raise ConfigError(f"{name} must be non-negative")
            object.__setattr__(self, name, gain)
        if type(self.N) is not int or self.N <= 0:
            raise ConfigError("N must be a positive integer")
        if self.Tt is not None:
            object.__setattr__(self, "Tt", finite_float(self.Tt, "Tt"))
            if self.Tt <= 0:
                raise ConfigError("Tt must be positive")
        if self.Tf is not None:
            object.__setattr__(self, "Tf", finite_float(self.Tf, "Tf"))
            if self.Tf < 0:
                raise ConfigError("Tf must be non-negative")
        if self.Kp == 0:
            if self.Ki > 0 and self.Tt is None:
                raise ConfigError("Ki > 0 with Kp = 0 requires explicit Tt")
            if self.Kd > 0 and self.Tf is None:
                raise ConfigError("Kd > 0 with Kp = 0 requires explicit Tf")


class PID:
    """PID with fixed gains supplied by the caller for an M2 harness check."""

    name = "pid_fixed"

    def __init__(self, config: PIDConfig) -> None:
        self.config = config

    def reset(
        self,
        limits: tuple[float, float],
        u_init: float,
        r0: float,
        y0: float,
        dt: float,
    ) -> None:
        dt = finite_float(dt, "dt")
        lower, upper = (finite_float(limit, "actuator limit") for limit in limits)
        if dt <= 0 or lower >= upper:
            raise ConfigError("PID requires dt > 0 and u_min < u_max")

        p = self.config
        self.Tt = p.Tt
        if self.Tt is None and p.Ki > 0:
            Ti = p.Kp / p.Ki
            self.Tt = sqrt(Ti * (p.Kd / p.Kp)) if p.Kd > 0 else Ti
        self.Tt_eff = max(self.Tt, dt) if self.Tt is not None else None
        if p.Kd == 0:
            self.Tf = 0.0
        elif p.Tf is not None:
            self.Tf = p.Tf
        else:
            self.Tf = (p.Kd / p.Kp) / p.N

        if not isfinite(self.Tf) or (self.Tt is not None and not isfinite(self.Tt)):
            raise ConfigError("derived PID time constants must be finite")
        self._dt = dt
        self._a = self.Tf / (self.Tf + dt)
        self._b = p.Kd / (self.Tf + dt)
        self.I = finite_float(u_init, "u_init")
        self.D = 0.0
        self.y_prev = None
        self._error = 0.0
        self._command = self.I

    def act(self, k: int, r: float, y_meas: float) -> float:
        self._error = r - y_meas
        if self.y_prev is None:
            self.y_prev = y_meas
        self.D = self._a * self.D - self._b * (y_meas - self.y_prev)
        self.y_prev = y_meas
        self._command = self.config.Kp * self._error + self.I + self.D
        return self._command

    def observe_applied(self, k: int, u_cmd: float, u_applied: float) -> None:
        if u_cmd != self._command:
            raise ConfigError("u_cmd must match the command cached by PID.act")
        if self.config.Ki > 0:
            integral = self._dt * self.config.Ki * self._error
            tracking = (self._dt / self.Tt_eff) * (u_applied - u_cmd)
            self.I = self.I + integral + tracking
