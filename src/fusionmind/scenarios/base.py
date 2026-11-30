"""Scenario interface and controller-independent episode construction."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal, Protocol

from ..config import ParameterConfig
from ..parameters import ConfigError, finite_float
from ..plants.base import PlantParams
from ..sim.actuator import clip
from ..sim.inputs import DEV_SPLIT_ID, TUNE_SPLIT_ID, EpisodeInputs, EpisodeKey, Streams
from .profiles import PulseDisturbance, StepSetpoint

if TYPE_CHECKING:
    from ..protocol import TestAccess, TuneAccess


class Scenario(Protocol):
    id: str
    horizon_steps: int
    dt: float

    def build_inputs(self, key: EpisodeKey, streams: Streams) -> EpisodeInputs: ...


def sample_episode(
    scenario: Scenario, key: EpisodeKey, *, suite_seed: int
) -> EpisodeInputs:
    """Public sampling is limited to development (including synthetic fixtures)."""
    if key.split_id != DEV_SPLIT_ID:
        raise ConfigError("protected split inputs require the guarded evaluator")
    return _sample_episode(scenario, key, suite_seed=suite_seed)


def _sample_episode(
    scenario: Scenario,
    key: EpisodeKey,
    *,
    suite_seed: int,
    tune_access: "TuneAccess | None" = None,
    test_access: "TestAccess | None" = None,
) -> EpisodeInputs:
    if key.split_id == DEV_SPLIT_ID and tune_access is None and test_access is None:
        inputs = scenario.build_inputs(key, Streams.from_key(suite_seed, key))
    elif isinstance(scenario, ProfileScenario):
        inputs = scenario._build_inputs(
            key, suite_seed=suite_seed, tune_access=tune_access, test_access=test_access
        )
    else:
        raise ConfigError("protected evaluation requires a validated profile scenario")
    if inputs.key != key or inputs.setpoint.size != scenario.horizon_steps:
        raise ConfigError("scenario returned inputs for a different key or horizon")
    if inputs.dt != scenario.dt:
        raise ConfigError("episode dt must match scenario dt")
    return inputs


@dataclass(frozen=True)
class ProfileScenario:
    """M2 profile scenario built from a validated Tier 1 parameter set.

    Tier 1 defaults to equilibrium initialization. Supplying only an explicit
    u_init retains the original fixed-initialization call form.
    """

    id: str
    parameters: ParameterConfig
    u_init: float | None = None
    u_init_rule: Literal["equilibrium", "fixed"] | None = field(
        default=None, kw_only=True
    )

    @property
    def horizon_steps(self) -> int:
        return self.parameters["horizon_steps"].value

    @property
    def dt(self) -> float:
        return self.parameters["dt"].value

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ConfigError("scenario id must be a non-empty string")
        rule = self.u_init_rule
        if rule is None:
            rule = "equilibrium" if self.u_init is None else "fixed"
        if rule == "equilibrium":
            if self.u_init is not None:
                raise ConfigError(
                    "equilibrium u_init_rule derives u_init from the sampled gain"
                )
        elif rule == "fixed":
            u_init = finite_float(self.u_init, "fixed u_init")
            if (
                not self.parameters["u_min"].value
                <= u_init
                <= self.parameters["u_max"].value
            ):
                raise ConfigError("u_init must be within actuator limits")
            object.__setattr__(self, "u_init", u_init)
        else:
            raise ConfigError("u_init_rule must be equilibrium or fixed")
        object.__setattr__(self, "u_init_rule", rule)

    def build_inputs(self, key: EpisodeKey, streams: Streams) -> EpisodeInputs:
        if key.split_id != DEV_SPLIT_ID:
            raise ConfigError("protected split inputs require the guarded evaluator")
        return self._build_inputs(key, streams)

    def _build_inputs(
        self,
        key: EpisodeKey,
        streams: Streams | None = None,
        *,
        suite_seed: int | None = None,
        tune_access: "TuneAccess | None" = None,
        test_access: "TestAccess | None" = None,
    ) -> EpisodeInputs:
        if (
            key.split_id != DEV_SPLIT_ID
            or tune_access is not None
            or test_access is not None
        ):
            from ..protocol import (
                ProtocolError,
                require_test_sample,
                require_tune_access,
            )

            if streams is not None or (
                tune_access is not None and test_access is not None
            ):
                raise ProtocolError(
                    "protected sampling requires registered streams and one capability"
                )
            if key.split_id == TUNE_SPLIT_ID or tune_access is not None:
                access = require_tune_access(tune_access)
                if suite_seed != access.suite.suite_seed or not any(
                    key == registered and self is family.scenario
                    for family, registered in access.batch
                ):
                    raise ProtocolError(
                        "sample does not match the registered tune batch"
                    )
            else:
                require_test_sample(test_access, self, key, suite_seed)
            streams = Streams.from_key(suite_seed, key)
        if streams is None:
            raise ConfigError("development sampling requires explicit streams")
        values = self.parameters.sample(streams.params)
        plant = PlantParams(
            values["alpha"], values["K"], values["d"], values["u_min"], values["u_max"]
        )
        x0 = values["x0"]
        u_init = self.u_init
        if self.u_init_rule == "equilibrium":
            u_init = clip(x0 / plant.K, plant.u_min, plant.u_max)
        steps = self.horizon_steps
        setpoint = StepSetpoint(
            values["r_initial"], values["r_target"], values["setpoint_step"]
        ).values(steps)
        disturbance = PulseDisturbance(
            values["disturbance_level"],
            values["disturbance_start"],
            values["disturbance_end"],
        ).values(steps)
        if values["disturbance_std"]:
            disturbance += streams.disturbance.normal(
                0.0, values["disturbance_std"], steps
            )
        noise = streams.noise.normal(0.0, values["noise_std"], steps)
        return EpisodeInputs(
            key, plant, setpoint, disturbance, noise, x0, u_init, self.dt
        )
