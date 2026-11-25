"""TOML parameter loading and canonical encoding (ADR-011)."""

import json
import tomllib
from collections.abc import Collection
from dataclasses import asdict, dataclass, is_dataclass
from hashlib import sha256
from pathlib import Path

from numpy.random import Generator

from .parameters import ConfigError, Constraints, EvidenceTag, Parameter


def _as_fields(value: object) -> dict:
    if is_dataclass(value) and not isinstance(value, type):
        return asdict(value)
    raise TypeError(f"Cannot serialize {type(value).__name__}")


def canonical_json(value: object) -> bytes:
    """Return the exact UTF-8 canonical JSON encoding from ADR-011."""
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
        default=_as_fields,
    ).encode("utf-8")


def canonical_sha256(value: object) -> str:
    return sha256(canonical_json(value)).hexdigest()


@dataclass(frozen=True)
class ParameterConfig:
    """Validated parameters in name order, independent of TOML table order."""

    parameters: tuple[Parameter, ...]

    def __post_init__(self) -> None:
        parameters = tuple(
            sorted(self.parameters, key=lambda parameter: parameter.name)
        )
        if len({parameter.name for parameter in parameters}) != len(parameters):
            raise ConfigError("parameter names must be unique")
        object.__setattr__(self, "parameters", parameters)

    def __getitem__(self, name: str) -> Parameter:
        for parameter in self.parameters:
            if parameter.name == name:
                return parameter
        raise KeyError(name)

    @property
    def sha256(self) -> str:
        return canonical_sha256(self)

    def sample(self, rng: Generator) -> dict[str, int | float]:
        return {parameter.name: parameter.sample(rng) for parameter in self.parameters}


def load_config(
    path: str | Path, *, verified_source_ids: Collection[str] = ()
) -> ParameterConfig:
    """Load a parameter file. Verified IDs must come from trusted register evidence."""
    return parse_config(
        Path(path).read_bytes(), verified_source_ids=verified_source_ids
    )


def parse_config(
    raw: bytes, *, verified_source_ids: Collection[str] = ()
) -> ParameterConfig:
    try:
        document = tomllib.loads(raw.decode())
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(str(exc)) from exc
    if set(document) != {"parameters"} or not isinstance(document["parameters"], dict):
        raise ConfigError("expected a single [parameters] table")
    if not document["parameters"]:
        raise ConfigError("expected at least one parameter")

    parameters = []
    for name, fields in document["parameters"].items():
        if not isinstance(fields, dict):
            raise ConfigError(f"{name}: expected a parameter table")
        fields = fields.copy()
        try:
            constraints = Constraints(**fields.pop("constraints", {}))
            parameter = Parameter(name=name, constraints=constraints, **fields)
        except TypeError as exc:
            raise ConfigError(f"{name}: invalid parameter fields") from exc
        if (
            parameter.tag == EvidenceTag.E
            and parameter.source_id not in verified_source_ids
        ):
            raise ConfigError(f"{name}: tag E requires a verified source_id")
        parameters.append(parameter)
    return ParameterConfig(tuple(parameters))


def load_tier1_config(
    path: str | Path, *, verified_source_ids: Collection[str] = ()
) -> ParameterConfig:
    """Load the M2 parameter set and check its required domains."""
    return parse_tier1_config(
        Path(path).read_bytes(), verified_source_ids=verified_source_ids
    )


def parse_tier1_config(
    raw: bytes, *, verified_source_ids: Collection[str] = ()
) -> ParameterConfig:
    config = parse_config(raw, verified_source_ids=verified_source_ids)
    fixed_floats = (
        "dt",
        "u_min",
        "u_max",
        "x0",
        "r_initial",
        "r_target",
        "disturbance_level",
        "disturbance_std",
        "noise_std",
    )
    fixed_ints = (
        "horizon_steps",
        "setpoint_step",
        "disturbance_start",
        "disturbance_end",
        "N",
    )
    required = set(fixed_floats + fixed_ints) | {"alpha", "K", "d"}
    if {parameter.name for parameter in config.parameters} != required:
        raise ConfigError("unexpected or missing Tier 1 parameters")
    for keys, dtype in ((fixed_floats, "float"), (fixed_ints, "int")):
        for name in keys:
            parameter = config[name]
            if parameter.dtype != dtype or parameter.distribution != "fixed":
                raise ConfigError(f"{name}: expected a fixed {dtype} parameter")
    if config["alpha"].dtype != "float" or config["K"].dtype != "float":
        raise ConfigError("alpha and K must be floating-point parameters")
    if config["d"].dtype != "int" or config["d"].distribution != "int_uniform":
        raise ConfigError("d must use int_uniform")
    if not 0 < config["alpha"].endpoints[0] <= config["alpha"].endpoints[1] <= 1:
        raise ConfigError("alpha must satisfy 0 < alpha <= 1")
    if config["K"].endpoints[0] <= 0 or config["d"].endpoints[0] < 0:
        raise ConfigError("K must be positive and d must be non-negative")
    if config["u_min"].value >= config["u_max"].value:
        raise ConfigError("u_min must be less than u_max")
    if (
        config["dt"].value != 1
        or config["N"].value != 10
        or config["N"].tag != EvidenceTag.S
    ):
        raise ConfigError(
            "Tier 1 requires dt = 1 and the [S] derivative-filter ratio N = 10"
        )
    if config["horizon_steps"].value <= 0 or config["setpoint_step"].value < 0:
        raise ConfigError("invalid horizon or setpoint step")
    if not 0 <= config["disturbance_start"].value <= config["disturbance_end"].value:
        raise ConfigError("invalid disturbance pulse interval")
    if min(config["disturbance_std"].value, config["noise_std"].value) < 0:
        raise ConfigError("standard deviations must be non-negative")
    for name in (
        "alpha",
        "K",
        "d",
        "noise_std",
        "disturbance_std",
        "disturbance_level",
        "disturbance_start",
        "disturbance_end",
    ):
        if config[name].tag != EvidenceTag.S:
            raise ConfigError(f"{name}: Tier 1 model assumptions must have tag S")
    return config
