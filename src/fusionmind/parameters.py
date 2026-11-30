"""Typed parameters, provenance and deterministic sampling (ADR-005)."""

from dataclasses import dataclass
from enum import StrEnum
from math import exp, isfinite, log

from numpy.random import Generator


class ConfigError(ValueError):
    """A configuration value violates its declared contract."""


class EvidenceTag(StrEnum):
    E = "E"
    S = "S"
    F = "F"


def finite_float(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigError(f"{name} must be a finite number")
    try:
        if isfinite(value):
            return float(value)
    except OverflowError:
        pass
    raise ConfigError(f"{name} must be a finite number")


def nonnegative_int(value: int, name: str) -> int:
    if type(value) is not int or value < 0:
        raise ConfigError(f"{name} must be a non-negative integer")
    return value


@dataclass(frozen=True)
class Constraints:
    minimum: int | float | None = None
    maximum: int | float | None = None
    minimum_inclusive: bool = True
    maximum_inclusive: bool = True

    def __post_init__(self) -> None:
        for name in ("minimum", "maximum"):
            value = getattr(self, name)
            if value is not None:
                finite_float(value, name)
        if not all(
            type(flag) is bool
            for flag in (self.minimum_inclusive, self.maximum_inclusive)
        ):
            raise ConfigError("constraint inclusivity must be boolean")
        if (
            self.minimum is not None
            and self.maximum is not None
            and (
                self.minimum > self.maximum
                or (
                    self.minimum == self.maximum
                    and not (self.minimum_inclusive and self.maximum_inclusive)
                )
            )
        ):
            raise ConfigError("constraints specify an empty interval")

    def validate(self, value: float, name: str) -> None:
        if self.minimum is not None and (
            value < self.minimum
            or (value == self.minimum and not self.minimum_inclusive)
        ):
            raise ConfigError(f"{name} violates its minimum constraint")
        if self.maximum is not None and (
            value > self.maximum
            or (value == self.maximum and not self.maximum_inclusive)
        ):
            raise ConfigError(f"{name} violates its maximum constraint")


@dataclass(frozen=True, kw_only=True)
class Parameter:
    name: str
    dtype: str
    unit: str
    tag: EvidenceTag
    note: str
    distribution: str
    value: int | float | None = None
    range: tuple[int | float, int | float] | None = None
    source_id: str | None = None
    constraints: Constraints = Constraints()

    def __post_init__(self) -> None:
        for name in ("name", "unit", "note"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ConfigError(f"parameter {name} must be a non-empty string")
        try:
            object.__setattr__(self, "tag", EvidenceTag(self.tag))
        except ValueError as exc:
            raise ConfigError(f"{self.name}: expected evidence tag E, S or F") from exc
        if self.source_id is not None and (
            not isinstance(self.source_id, str) or not self.source_id.strip()
        ):
            raise ConfigError(f"{self.name}: source_id must be a non-empty string")
        if self.tag == EvidenceTag.E and self.source_id is None:
            raise ConfigError(f"{self.name}: tag E requires a source_id")
        if not isinstance(self.constraints, Constraints):
            raise ConfigError(f"{self.name}: expected parameter constraints")

        distributions = {
            "float": ("fixed", "uniform", "loguniform"),
            "int": ("fixed", "int_uniform"),
        }
        if (
            self.dtype not in ("float", "int")
            or self.distribution not in distributions[self.dtype]
        ):
            raise ConfigError(f"{self.name}: distribution incompatible with dtype")
        if self.distribution == "fixed":
            if self.value is None or self.range is not None:
                raise ConfigError(f"{self.name}: fixed requires a value only")
            object.__setattr__(self, "value", self._number(self.value))
        else:
            if (
                self.value is not None
                or not isinstance(self.range, (tuple, list))
                or len(self.range) != 2
            ):
                raise ConfigError(
                    f"{self.name}: distribution requires a two-element range only"
                )
            lo, hi = (self._number(endpoint) for endpoint in self.range)
            if lo > hi:
                raise ConfigError(f"{self.name}: range must be ordered")
            if self.distribution == "loguniform" and lo <= 0:
                raise ConfigError(f"{self.name}: loguniform needs positive bounds")
            if self.distribution == "int_uniform" and not -(2**63) <= lo <= hi < 2**63:
                raise ConfigError(f"{self.name}: int_uniform range must fit in int64")
            object.__setattr__(self, "range", (lo, hi))

    def _number(self, value: object) -> int | float:
        if self.dtype == "int":
            if type(value) is not int:
                raise ConfigError(f"{self.name}: expected an integer")
        else:
            value = finite_float(value, self.name)
        self.constraints.validate(value, self.name)
        return value

    @property
    def endpoints(self) -> tuple[int | float, int | float]:
        if self.range is not None:
            return self.range
        return self.value, self.value

    def sample(self, rng: Generator) -> int | float:
        if self.distribution == "fixed":
            return self.value
        lo, hi = self.range
        if self.distribution == "int_uniform":
            # The exclusive endpoint is computed with Python integers, including at INT64_MAX.
            return int(rng.integers(lo, hi + 1, dtype="int64"))
        if self.distribution == "uniform":
            if isfinite(hi - lo):
                return float(rng.uniform(lo, hi))
            fraction = float(rng.random())
            return (1 - fraction) * lo + fraction * hi
        return max(lo, min(hi, exp(rng.uniform(log(lo), log(hi)))))
