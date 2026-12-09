""" "Break the controller": what-if changes to one dev episode.

The judge changes the plant or adds a disturbance; every controller then runs
on the SAME modified inputs. Inputs are rebuilt through the public
``EpisodeInputs`` / ``PlantParams`` constructors, so the core validates every
value (A0 audit Q1). The key stays the dev key (split 0): no protected data is
involved, and :func:`episodes.require_dev` refuses anything else.

These runs are what-ifs on dev data, never evidence. Their input hash differs
from the committed run by construction.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from fusionmind.metrics import step_window
from fusionmind.parameters import ConfigError
from fusionmind.plants.base import PlantParams
from fusionmind.sim.inputs import EpisodeInputs

from .episodes import (
    ControllerSpec,
    DevEpisode,
    EpisodeRun,
    require_dev,
    run_inputs,
    suite,
)

# [S] what-if ranges offered at the booth (not pre-registered, not evidence).
GAIN_FACTOR_RANGE = (0.5, 2.0)
EXTRA_DELAY_RANGE = (0, 6)
U_MAX_RANGE = (2.5, 8.0)
PULSE_LEVEL_RANGE = (-1.0, 1.0)
NOISE_FACTOR_RANGE = (0.0, 5.0)


@dataclass(frozen=True)
class WhatIf:
    """One judge-made change. The defaults leave the episode unchanged."""

    gain_factor: float = 1.0  # plant gain K multiplied by this factor
    extra_delay: int = 0  # steps added to the transport delay d
    u_max: float | None = None  # upper actuator limit (None = unchanged)
    pulse_level: float = 0.0  # extra disturbance added to the plant input
    pulse_start: int = 24
    pulse_length: int = 8
    noise_factor: float = 1.0  # measurement noise multiplied by this factor

    def __post_init__(self) -> None:
        lo, hi = GAIN_FACTOR_RANGE
        if not lo <= self.gain_factor <= hi:
            raise ValueError(f"gain_factor must be in [{lo}, {hi}]")
        lo, hi = EXTRA_DELAY_RANGE
        if not (isinstance(self.extra_delay, int) and lo <= self.extra_delay <= hi):
            raise ValueError(f"extra_delay must be an integer in [{lo}, {hi}]")
        if self.u_max is not None:
            lo, hi = U_MAX_RANGE
            if not lo <= self.u_max <= hi:
                raise ValueError(f"u_max must be in [{lo}, {hi}]")
        lo, hi = PULSE_LEVEL_RANGE
        if not lo <= self.pulse_level <= hi:
            raise ValueError(f"pulse_level must be in [{lo}, {hi}]")
        if self.pulse_start < 0 or self.pulse_length < 1:
            raise ValueError("pulse_start must be >= 0 and pulse_length >= 1")
        lo, hi = NOISE_FACTOR_RANGE
        if not lo <= self.noise_factor <= hi:
            raise ValueError(f"noise_factor must be in [{lo}, {hi}]")

    @property
    def is_identity(self) -> bool:
        return self == WhatIf()


def apply(ep: DevEpisode, change: WhatIf) -> EpisodeInputs:
    """Return new inputs for ``ep`` with ``change`` applied (core-validated)."""
    base = require_dev(ep.inputs)
    if change.is_identity:
        return base
    p = base.plant_params
    k_new = p.K * change.gain_factor
    u_max = p.u_max if change.u_max is None else change.u_max
    plant = PlantParams(
        alpha=p.alpha,
        K=k_new,
        d=p.d + change.extra_delay,
        u_min=p.u_min,
        u_max=u_max,
        state_bounds=p.state_bounds,
    )
    # Keep the episode starting at rest: the initial command is the equilibrium
    # command x0 / K of the changed plant, clipped to the actuator limits.
    u_init = float(np.clip(base.x0 / k_new, plant.u_min, plant.u_max))
    disturbance = np.array(base.disturbance, dtype=float)
    if change.pulse_level:
        start = min(change.pulse_start, disturbance.size)
        stop = min(start + change.pulse_length, disturbance.size)
        disturbance[start:stop] += change.pulse_level
    noise = np.array(base.meas_noise, dtype=float) * change.noise_factor
    return require_dev(
        EpisodeInputs(
            key=base.key,
            plant_params=plant,
            setpoint=np.array(base.setpoint, dtype=float),
            disturbance=disturbance,
            meas_noise=noise,
            x0=base.x0,
            u_init=u_init,
            dt=base.dt,
        )
    )


def window_for(ep: DevEpisode, inputs: EpisodeInputs) -> tuple[int, int] | None:
    """Measurement window for the what-if inputs.

    The step window ends at the first disturbance (ADR-008). A pulse placed
    inside the window shortens it; if it becomes shorter than L_min, there is
    no window and overshoot/settling are not reported (A0: ``measure`` does not
    check the window itself, which would give misleading overshoot values).
    """
    if ep.window is None:
        return None
    try:
        return step_window(
            inputs.setpoint, inputs.disturbance, minimum=suite().l_min.value
        )
    except ConfigError:
        return None


def run_whatif(
    specs: tuple[ControllerSpec, ...], ep: DevEpisode, change: WhatIf
) -> tuple[EpisodeInputs, tuple[int, int] | None, tuple[EpisodeRun, ...]]:
    """Run every controller on the same what-if inputs."""
    inputs = apply(ep, change)
    window = window_for(ep, inputs)
    runs = tuple(
        run_inputs(spec, inputs, window=window, epsilon=ep.epsilon, ratio=ep.ratio)
        for spec in specs
    )
    return inputs, window, runs
