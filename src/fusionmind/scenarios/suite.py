"""Load draft or frozen Tier 1 suites without sampling any episode."""

import re
import tomllib
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path

from ..config import ParameterConfig, load_tier1_config
from ..metrics import step_window
from ..parameters import (
    ConfigError,
    EvidenceTag,
    Parameter,
    finite_float,
    nonnegative_int,
)
from ..sim.inputs import DEV_SPLIT_ID, TEST_SPLIT_ID, TUNE_SPLIT_ID, EpisodeKey
from .base import ProfileScenario
from .profiles import PulseDisturbance, StepSetpoint


def identifier(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_-]*", value
    ):
        raise ConfigError(f"invalid identifier: {value!r}")
    return value


@dataclass(frozen=True)
class Family:
    scenario: ProfileScenario
    index: int
    role: str
    response: str
    window: tuple[int, int] | None

    def with_overrides(self, overrides):
        config = self.scenario.parameters
        if not overrides.keys() <= {"alpha", "K", "d"}:
            raise ConfigError("sensitivity overrides must be sampled plant parameters")
        parameters = ParameterConfig(
            tuple(
                replace(p, distribution="fixed", range=None, value=overrides[p.name])
                if p.name in overrides
                else p
                for p in config.parameters
            )
        )
        updated = replace(self, scenario=replace(self.scenario, parameters=parameters))
        _validate_initial_command(updated)
        return updated

    def u_init_clipped(self, inputs):
        return (
            self.scenario.u_init_rule == "equilibrium"
            and inputs.u_init != inputs.x0 / inputs.plant_params.K
        )


@dataclass(frozen=True)
class Suite:
    version: str
    suite_seed: int
    test_split_id: int
    samples: tuple[tuple[str, int], ...]
    epsilon: Parameter
    l_min: Parameter
    families: tuple[Family, ...]
    sha256: str

    def split_id(self, split):
        return {"dev": DEV_SPLIT_ID, "tune": TUNE_SPLIT_ID, "test": self.test_split_id}[
            split
        ]

    def keys(self, split, family):
        count = dict(self.samples).get(split)
        if count is None:
            raise ConfigError(f"{split} sample count is pending")
        return (
            EpisodeKey(self.version, self.split_id(split), family.index, j)
            for j in range(count)
        )


def _validate_initial_command(family):
    scenario = family.scenario
    if scenario.u_init_rule == "fixed":
        return
    p = scenario.parameters
    x0 = p["x0"].value
    if p["r_initial"].value != x0:
        raise ConfigError(f"{scenario.id}: equilibrium requires r_initial == x0")
    # Check the full configured support without generating protected samples.
    if (
        family.role == "primary"
        and family.response == "step"
        and any(
            not p["u_min"].value <= x0 / gain <= p["u_max"].value
            for gain in p["K"].endpoints
        )
    ):
        raise ConfigError(f"{scenario.id}: primary step equilibrium can clip")


def _family(spec, base, minimum):
    name = identifier(spec["id"])
    index = nonnegative_int(spec["scenario_index"], "scenario_index")
    role, response, rule = spec["role"], spec["response_type"], spec["u_init_rule"]
    if role not in ("primary", "supplementary") or response not in (
        "step",
        "disturbance",
    ):
        raise ConfigError(f"{name}: invalid role or response_type")
    if rule not in ("fixed", "equilibrium"):
        raise ConfigError(f"{name}: declare a valid u_init_rule")
    overrides = spec.get("profile", {})
    allowed = {
        "r_target",
        "r_initial",
        "x0",
        "setpoint_step",
        "disturbance_level",
        "disturbance_start",
        "disturbance_end",
        "disturbance_std",
    }
    if not overrides.keys() <= allowed:
        raise ConfigError(f"{name}: unknown profile settings")
    config = ParameterConfig(
        tuple(
            replace(p, value=overrides[p.name]) if p.name in overrides else p
            for p in base.parameters
        )
    )
    scenario = ProfileScenario(name, config, spec.get("u_init"), u_init_rule=rule)
    value = {p.name: p.value for p in config.parameters}
    r = StepSetpoint(
        value["r_initial"], value["r_target"], value["setpoint_step"]
    ).values(scenario.horizon_steps)
    w = PulseDisturbance(
        value["disturbance_level"], value["disturbance_start"], value["disturbance_end"]
    ).values(scenario.horizon_steps)
    stochastic = value["disturbance_std"] != 0
    window = None
    if response == "step":
        window = step_window(r, w, minimum=minimum, stochastic=stochastic)
    elif (
        (r != r[0]).any()
        or value["r_initial"] != value["r_target"]
        or not (w.any() or stochastic)
    ):
        raise ConfigError(
            f"{name}: disturbance family requires a constant target and a disturbance"
        )
    family = Family(scenario, index, role, response, window)
    _validate_initial_command(family)
    return family


def load_suite(path: Path, parameters: Path) -> Suite:
    return parse_suite(path.read_bytes(), load_tier1_config(parameters))


def parse_suite(raw: bytes, base: ParameterConfig) -> Suite:
    spec = tomllib.loads(raw.decode())
    version = identifier(spec["suite_version"])
    seed = nonnegative_int(spec["suite_seed"], "suite_seed")
    test_id = nonnegative_int(spec["test_split_id"], "test_split_id")
    if test_id < TEST_SPLIT_ID or (version == "tier1-v1" and test_id != TEST_SPLIT_ID):
        raise ConfigError("invalid test split identifier")
    samples = spec["samples"]
    if not samples.keys() <= {"dev", "tune", "test"} or any(
        nonnegative_int(count, "sample count") == 0 for count in samples.values()
    ):
        raise ConfigError("sample counts must be positive and identify a valid split")
    epsilon = Parameter(
        name="epsilon",
        dtype="float",
        unit="dimensionless",
        tag=EvidenceTag.S,
        distribution="fixed",
        note="Step amplitude threshold",
        value=finite_float(spec["epsilon"], "epsilon"),
    )
    l_min = Parameter(
        name="L_min",
        dtype="int",
        unit="step",
        tag=EvidenceTag.S,
        distribution="fixed",
        note="Minimum window length",
        value=nonnegative_int(spec["L_min"], "L_min"),
    )
    if epsilon.value <= 0 or l_min.value <= 0:
        raise ConfigError("epsilon and L_min must be positive")
    families = tuple(_family(f, base, l_min.value) for f in spec["families"])
    if len({f.index for f in families}) != len(families) or len(
        {f.scenario.id for f in families}
    ) != len(families):
        raise ConfigError(
            "family IDs and explicit scenario_index values must be unique"
        )
    if not any(f.role == "primary" for f in families):
        raise ConfigError("expected at least one primary family")
    return Suite(
        version,
        seed,
        test_id,
        tuple(sorted(samples.items())),
        epsilon,
        l_min,
        families,
        sha256(raw).hexdigest(),
    )
