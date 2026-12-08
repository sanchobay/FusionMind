"""Register tuners under a name, list the names, create a tuner by name."""

import inspect
from collections.abc import Callable

from fusionmind.parameters import ConfigError
from fusionmind.scenarios.suite import identifier

from .api import TunerPlugin

# Names of the planned comparison and its references, in lower case. Nothing made
# here may carry one of them, in any letter case.
RESERVED = frozenset({"b1", "b2", "c", "c_nom", "legacy_ffp", "pid_fixed"})


class Registry:
    """Tuner factories by name. A factory is a class or a function without arguments."""

    def __init__(self) -> None:
        self._factories: dict[str, Callable[[], TunerPlugin]] = {}

    def register(self, factory, name: str | None = None):
        """Add a tuner class or factory and return it, so `@register` works.

        The name is `name` when given, otherwise the factory's own `name`.
        """
        if not callable(factory):
            raise ConfigError(
                "register a class or a function that builds the tuner, "
                "so that every run starts from a fresh object"
            )
        label = getattr(factory, "name", None) if name is None else name
        if not isinstance(label, str):
            raise ConfigError("a tuner needs a name: give it a `name` or pass name=...")
        identifier(label)
        folded = label.casefold()
        if folded in RESERVED:
            raise ConfigError(
                f"the name {label!r} is reserved for the planned comparison; "
                "choose another name"
            )
        if any(folded == known.casefold() for known in self._factories):
            raise ConfigError(f"a tuner named {label!r} is already registered")
        self._factories[label] = factory
        return factory

    def names(self) -> tuple[str, ...]:
        """Registered names in alphabetical order."""
        return tuple(sorted(self._factories))

    def create(self, name: str) -> TunerPlugin:
        """Build a fresh tuner and check that it follows the contract."""
        if name not in self._factories:
            known = ", ".join(self.names()) or "none"
            raise ConfigError(f"unknown tuner {name!r}; registered: {known}")
        tuner = self._factories[name]()
        if not isinstance(tuner, TunerPlugin):
            raise ConfigError(
                f"{name}: a tuner needs a name and a "
                "tune(objective, bounds, budget_candidates, seed) method"
            )
        try:
            inspect.signature(tuner.tune).bind(None, None, 1, 0)
        except (TypeError, ValueError) as exc:
            raise ConfigError(
                f"{name}: tune must accept (objective, bounds, budget_candidates, seed)"
            ) from exc
        if tuner.name != name:
            raise ConfigError(
                f"{name}: the tuner reports the name {tuner.name!r}; "
                "it must match the registered name"
            )
        return tuner


REGISTRY = Registry()
register = REGISTRY.register
names = REGISTRY.names
create = REGISTRY.create
