"""V0.1 legacy toy demo compatibility wrapper (TRD §3.8)."""

from __future__ import annotations

from operator import index

import numpy as np
import pandas as pd

from .controllers.legacy_ffp import LegacyFFP
from .plants.base import PlantParams
from .scenarios.profiles import PulseDisturbance, StepSetpoint
from .sim.actuator import clip
from .sim.inputs import DEV_SPLIT_ID, EpisodeInputs, EpisodeKey
from .sim.runner import run_episode


def clamp(value: float, minimum: float = 0.0, maximum: float = 100.0) -> float:
    return clip(value, minimum, maximum)


def simulate(target: float, disturbance: bool = False, steps: int = 80) -> pd.DataFrame:
    if not 0 <= target <= 100:
        raise ValueError("target must be between 0 and 100")
    if not 1 <= steps <= 2000:
        raise ValueError("steps must be between 1 and 2000")
    steps = index(steps)

    # Historical V0.1 constants, exempt under ADR-005 Amendment 1.
    x0 = 20.0
    inputs = EpisodeInputs(
        key=EpisodeKey("legacy-v0.1", DEV_SPLIT_ID, 0, 0),
        plant_params=PlantParams(
            alpha=0.12, K=1.0, d=0, u_min=0.0, u_max=100.0, state_bounds=(0.0, 100.0)
        ),
        setpoint=StepSetpoint(x0, float(target), step=8).values(steps),
        disturbance=PulseDisturbance(-1.7 if disturbance else 0.0, 30, 44).values(
            steps
        ),
        meas_noise=np.zeros(steps),
        x0=x0,
        u_init=x0,
        dt=1.0,
    )
    trace = run_episode(inputs, LegacyFFP(Kp=0.7), dt=inputs.dt)
    return pd.DataFrame(
        {
            "step": trace.k,
            "target": trace.r,
            "response": np.concatenate((trace.y_true[1:], [trace.x_final])),
            "command": trace.u_applied,
            "disturbance": trace.w,
        }
    )
