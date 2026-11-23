"""Dimensionless toy dynamical system for educational feedback visualization.

This module does NOT calculate nuclear, plasma, or rocket parameters.
"""

from __future__ import annotations

import pandas as pd


def clamp(value: float, minimum: float = 0.0, maximum: float = 100.0) -> float:
    return max(minimum, min(maximum, value))


def simulate(target: float, disturbance: bool = False, steps: int = 80) -> pd.DataFrame:
    if not 0 <= target <= 100:
        raise ValueError("target must be between 0 and 100")
    if not 1 <= steps <= 2000:
        raise ValueError("steps must be between 1 and 2000")

    response = 20.0
    alpha = 0.12
    kp = 0.7
    records = []
    for step in range(steps):
        setpoint = 20.0 if step < 8 else float(target)
        command = clamp(setpoint + kp * (setpoint - response))
        perturbation = -1.7 if disturbance and 30 <= step < 44 else 0.0
        response = clamp(response + alpha * (command - response) + perturbation)
        records.append(
            {
                "step": step,
                "target": setpoint,
                "response": response,
                "command": command,
                "disturbance": perturbation,
            }
        )
    return pd.DataFrame.from_records(records)
