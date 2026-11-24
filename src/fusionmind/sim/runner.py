"""Run an episode in the normative order of TRD §3.5."""

from dataclasses import dataclass, fields

import numpy as np

from ..controllers.base import Controller
from ..parameters import ConfigError, finite_float
from ..plants.base import Plant
from ..plants.surrogate import SurrogatePlant
from .actuator import Actuator
from .inputs import EpisodeInputs, frozen_array


@dataclass(frozen=True, eq=False)
class EpisodeTrace:
    k: np.ndarray
    t_k: np.ndarray
    r: np.ndarray
    y_true: np.ndarray
    v: np.ndarray
    y_meas: np.ndarray
    u_cmd: np.ndarray
    u_applied: np.ndarray
    u_eff: np.ndarray
    w: np.ndarray
    sat: np.ndarray
    x_final: float
    episode_inputs_sha256: str

    def __post_init__(self) -> None:
        for column in fields(self):
            value = getattr(self, column.name)
            if isinstance(value, np.ndarray):
                object.__setattr__(self, column.name, frozen_array(value, value.dtype))


def run_episode(
    inputs: EpisodeInputs,
    controller: Controller,
    *,
    dt: float,
    plant: Plant | None = None,
) -> EpisodeTrace:
    dt = finite_float(dt, "dt")
    if dt != inputs.dt:
        raise ConfigError("runner dt must match EpisodeInputs.dt")
    if plant is None:
        plant = SurrogatePlant()
    if isinstance(plant, SurrogatePlant):
        plant.validate_dt(inputs.dt)
    dt = inputs.dt

    p = inputs.plant_params
    actuator = Actuator(p.u_min, p.u_max, p.d, inputs.u_init)
    state = plant.initial_state(p, inputs.x0)
    true = plant.output(state)
    initial_measurement = true + float(inputs.meas_noise[0])
    controller.reset(
        (p.u_min, p.u_max),
        inputs.u_init,
        float(inputs.setpoint[0]),
        initial_measurement,
        dt,
    )

    k_values = np.arange(inputs.setpoint.size, dtype=np.int64)
    y_true, y_meas, u_cmd, u_applied, u_eff = np.empty((5, k_values.size))
    sat = np.empty(k_values.size, dtype=np.bool_)
    for k, (r, v, w) in enumerate(
        zip(inputs.setpoint, inputs.meas_noise, inputs.disturbance, strict=True)
    ):
        measured = true + float(v)
        command = controller.act(k, float(r), measured)
        applied, saturated = actuator.apply(command)
        controller.observe_applied(k, command, applied)
        effective = actuator.delayed(applied)
        state = plant.step(state, effective, float(w), p, dt)
        y_true[k], y_meas[k] = true, measured
        u_cmd[k], u_applied[k], u_eff[k], sat[k] = (
            command,
            applied,
            effective,
            saturated,
        )
        true = plant.output(state)

    return EpisodeTrace(
        k=k_values,
        t_k=k_values * dt,
        r=inputs.setpoint,
        y_true=y_true,
        v=inputs.meas_noise,
        y_meas=y_meas,
        u_cmd=u_cmd,
        u_applied=u_applied,
        u_eff=u_eff,
        w=inputs.disturbance,
        sat=sat,
        x_final=true,
        episode_inputs_sha256=inputs.sha256,
    )
