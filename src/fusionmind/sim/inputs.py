"""Immutable exogenous inputs and isolated episode streams (TRD §3.2)."""

from dataclasses import dataclass, field
from hashlib import sha256
from typing import ClassVar

import numpy as np
from numpy.random import Generator, SeedSequence, default_rng

from ..config import canonical_json
from ..parameters import ConfigError, finite_float, nonnegative_int
from ..plants.base import PlantParams

DEV_SPLIT_ID = 0
TUNE_SPLIT_ID = 1
TEST_SPLIT_ID = 2


@dataclass(frozen=True)
class EpisodeKey:
    suite_version: str
    split_id: int
    scenario_index: int
    sample_index: int

    def __post_init__(self) -> None:
        if not isinstance(self.suite_version, str) or not self.suite_version.strip():
            raise ConfigError("suite_version must be a non-empty string")
        for name in ("split_id", "scenario_index", "sample_index"):
            nonnegative_int(getattr(self, name), name)


@dataclass(frozen=True)
class Streams:
    params: Generator
    disturbance: Generator
    noise: Generator

    @classmethod
    def from_key(cls, suite_seed: int, key: EpisodeKey) -> "Streams":
        """Derive streams from the seed and numeric IDs. The version labels the key."""
        seed = SeedSequence(
            entropy=nonnegative_int(suite_seed, "suite_seed"),
            spawn_key=(key.split_id, key.scenario_index, key.sample_index),
        )
        return cls(*(default_rng(child) for child in seed.spawn(3)))


class _ReadOnlyArray(np.ndarray):
    """Protect the layout as well as the byte buffer of a frozen array."""

    def __setattr__(self, name: str, value: object) -> None:
        if name in ("shape", "dtype", "strides") and not self.flags.writeable:
            raise ValueError("cannot change the layout of a read-only array")
        super().__setattr__(name, value)

    def resize(self, *new_shape: int, refcheck: bool = True) -> None:
        if not self.flags.writeable:
            raise ValueError("cannot resize a read-only array")
        super().resize(*new_shape, refcheck=refcheck)


def frozen_array(values: np.ndarray, dtype: np.dtype) -> np.ndarray:
    """Copy into a C-contiguous array backed by immutable bytes."""
    array = np.array(values, dtype=dtype, copy=True, order="C")
    array.flags.writeable = False
    return (
        np.frombuffer(array.tobytes(), dtype=array.dtype)
        .reshape(array.shape)
        .view(_ReadOnlyArray)
    )


@dataclass(frozen=True, eq=False)
class EpisodeInputs:
    key: EpisodeKey
    plant_params: PlantParams
    setpoint: np.ndarray
    disturbance: np.ndarray
    meas_noise: np.ndarray
    x0: float
    u_init: float
    dt: float
    sha256: str = field(init=False)

    _ARRAYS: ClassVar = ("setpoint", "disturbance", "meas_noise")

    def __post_init__(self) -> None:
        if not isinstance(self.key, EpisodeKey):
            raise ConfigError("key must be an EpisodeKey")
        if not isinstance(self.plant_params, PlantParams):
            raise ConfigError("plant_params must be PlantParams")
        dt = finite_float(self.dt, "dt")
        if dt <= 0:
            raise ConfigError("dt must be positive")
        object.__setattr__(self, "dt", dt)

        for name in self._ARRAYS:
            array = frozen_array(getattr(self, name), np.dtype(np.float64))
            if array.ndim != 1 or not array.size or not np.isfinite(array).all():
                raise ConfigError(
                    f"{name} must be a nonempty finite one-dimensional array"
                )
            object.__setattr__(self, name, array)
        if not (self.setpoint.size == self.disturbance.size == self.meas_noise.size):
            raise ConfigError("episode input lengths must match")

        x0 = finite_float(self.x0, "x0")
        u_init = finite_float(self.u_init, "u_init")
        if not self.plant_params.u_min <= u_init <= self.plant_params.u_max:
            raise ConfigError("u_init must be within actuator limits")
        object.__setattr__(self, "x0", x0)
        object.__setattr__(self, "u_init", u_init)
        object.__setattr__(self, "sha256", self.compute_sha256())

    def compute_sha256(self) -> str:
        arrays = [getattr(self, name) for name in self._ARRAYS]
        header = {
            "key": self.key,
            "plant_params": self.plant_params,
            "x0": self.x0,
            "u_init": self.u_init,
            "dt": self.dt,
            "arrays": [
                {"name": name, "dtype": "<f8", "shape": array.shape}
                for name, array in zip(self._ARRAYS, arrays, strict=True)
            ],
        }
        digest = sha256(canonical_json(header) + b"\n")
        for array in arrays:
            digest.update(array.astype("<f8", copy=False).tobytes())
        return digest.hexdigest()
