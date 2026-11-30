"""Tier 1 metric and failure semantics from ADR-008."""

from dataclasses import dataclass
from typing import ClassVar

import numpy as np

from .parameters import ConfigError
from .sim.inputs import EpisodeInputs
from .sim.runner import EpisodeTrace


def step_window(r, w, *, minimum: int, stochastic: bool = False) -> tuple[int, int]:
    changes = np.flatnonzero(np.diff(r) != 0) + 1
    if stochastic or not changes.size:
        raise ConfigError(
            "step family requires a setpoint change and zero stochastic disturbance"
        )
    start = int(changes[0])
    if np.any(w[: start + 1]):
        raise ConfigError(
            "step family has a disturbance before its measurement window can begin"
        )
    next_disturbance = np.flatnonzero(w[start + 1 :])
    end = min(
        int(changes[1]) if changes.size > 1 else len(r),
        start + 1 + int(next_disturbance[0]) if next_disturbance.size else len(r),
    )
    if end - start < minimum:
        raise ConfigError("step window is shorter than L_min")
    return start, end


@dataclass(frozen=True)
class EpisodeMetrics:
    names: ClassVar = (
        "iae",
        "overshoot",
        "settling_time",
        "control_tv",
        "saturation_fraction",
    )
    iae: float | None = None
    overshoot: float | None = None
    settling_time: float | None = None
    control_tv: float | None = None
    saturation_fraction: float | None = None
    not_settled: bool | None = None
    failure: str | None = None


def measure(
    trace: EpisodeTrace,
    inputs: EpisodeInputs,
    window: tuple[int, int] | None,
    epsilon: float,
) -> EpisodeMetrics:
    """Measure pre-update true output, using the terminal value only for failure checks."""
    y, u = trace.y_true, trace.u_applied
    if not all(
        np.isfinite(values).all() for values in (y, trace.u_cmd, u, trace.x_final)
    ):
        return EpisodeMetrics(failure="non-finite y_true, u_cmd, u_applied or x_final")
    r = inputs.setpoint
    with np.errstate(over="ignore", invalid="ignore"):
        iae = float(inputs.dt * np.abs(r - y).sum())
        tv = float(abs(u[0] - inputs.u_init) + np.abs(np.diff(u)).sum())
        overshoot = settling = not_settled = None
        if window is not None:
            start, end = window
            delta = r[start] - y[start]
            amplitude = abs(delta)
            if amplitude >= epsilon:
                residual = y[start:end] - r[start]
                overshoot = float(
                    100 * (max(0.0, np.max(np.sign(delta) * residual)) / amplitude)
                )
                outside = np.flatnonzero(np.abs(residual) > 0.02 * amplitude)
                first = int(outside[-1]) + 1 if outside.size else 0
                settling = first * inputs.dt
                not_settled = first == end - start
    if not all(np.isfinite(v) for v in (iae, tv, overshoot) if v is not None):
        return EpisodeMetrics(failure="metric arithmetic overflow")
    return EpisodeMetrics(
        iae, overshoot, settling, tv, float(np.mean(trace.sat)), not_settled
    )
