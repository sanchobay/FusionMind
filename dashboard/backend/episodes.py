"""Dev-split episodes and controller runs through the public core API.

Core calls (all read-only): ``scenarios.suite.load_suite``,
``scenarios.base.sample_episode`` (refuses any split other than dev),
``controllers.pid.PID``, ``controllers.legacy_ffp.LegacyFFP``,
``sim.runner.run_episode`` and ``metrics.measure``.

Caching: results are cached with ``functools.lru_cache`` on primitive keys
(family id, sample index, gains tuple). Traces stay frozen numpy arrays
because nothing is pickled. A fresh controller instance is created for every
run (``PID`` is stateful, A0 audit).
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from functools import lru_cache
from string import ascii_uppercase

from fusionmind.controllers.legacy_ffp import LegacyFFP
from fusionmind.controllers.pid import PID
from fusionmind.metrics import EpisodeMetrics, measure
from fusionmind.scenarios.base import sample_episode
from fusionmind.scenarios.suite import Suite, load_suite
from fusionmind.sim.inputs import DEV_SPLIT_ID, EpisodeInputs
from fusionmind.sim.runner import EpisodeTrace, run_episode
from fusionmind.tuning.common import Gains

from .paths import CONTROLLERS_PATH, PARAMETERS_PATH, SUITE_PATH

SPLIT = "dev"


class DevOnlyError(RuntimeError):
    """Raised when anything but a dev-split key reaches the dashboard."""


def require_dev(inputs: EpisodeInputs) -> EpisodeInputs:
    if inputs.key.split_id != DEV_SPLIT_ID:
        raise DevOnlyError("the dashboard runs dev-split episodes only")
    return inputs


@lru_cache(maxsize=1)
def suite() -> Suite:
    return load_suite(SUITE_PATH, PARAMETERS_PATH)


@dataclass(frozen=True)
class DevEpisode:
    family_id: str
    sample_index: int
    inputs: EpisodeInputs
    window: tuple[int, int] | None
    epsilon: float
    ratio: int  # derivative-filter ratio N of the family (TRD §3.6)

    @property
    def letter(self) -> str:
        return ascii_uppercase[self.sample_index]

    @property
    def label(self) -> str:
        """Short label used in the mockup, e.g. ``step · dev sample A``."""
        return f"{self.family_id} · dev sample {self.letter}"

    @property
    def plain(self) -> str:
        """The name shown on screen, e.g. ``practice case 1``.

        A number, not a letter: in the developer view A and B are the two controllers.
        """
        return f"practice case {self.sample_index + 1}"

    @property
    def key(self) -> tuple[str, int]:
        return (self.family_id, self.sample_index)


@lru_cache(maxsize=1)
def dev_episodes() -> tuple[DevEpisode, ...]:
    """Every dev episode of every family, sampled through the public dev path."""
    s = suite()
    out = []
    for family in s.families:
        for key in s.keys(SPLIT, family):
            if key.split_id != DEV_SPLIT_ID:  # defensive; sample_episode also refuses
                raise DevOnlyError("the dashboard runs dev-split episodes only")
            inputs = sample_episode(family.scenario, key, suite_seed=s.suite_seed)
            out.append(
                DevEpisode(
                    family_id=family.scenario.id,
                    sample_index=key.sample_index,
                    inputs=require_dev(inputs),
                    window=family.window,
                    epsilon=s.epsilon.value,
                    ratio=int(family.scenario.parameters["N"].value),
                )
            )
    return tuple(out)


def episode(family_id: str, sample_index: int) -> DevEpisode:
    for ep in dev_episodes():
        if ep.key == (family_id, sample_index):
            return ep
    raise KeyError((family_id, sample_index))


def family_episodes(family_id: str) -> tuple[DevEpisode, ...]:
    return tuple(ep for ep in dev_episodes() if ep.family_id == family_id)


@lru_cache(maxsize=1)
def legacy_kp() -> float:
    """Legacy FFP gain from the committed controller config (illustrative [S])."""
    with CONTROLLERS_PATH.open("rb") as stream:
        return float(tomllib.load(stream)["legacy_ffp"]["Kp"])


@dataclass(frozen=True)
class ControllerSpec:
    """A controller the dashboard may show: the legacy law or a PID with gains."""

    label: str
    kind: str  # "legacy" or "pid"
    gains: tuple[float, float, float] | None = None  # (Kp, Ki, Kd) for kind == "pid"

    def __post_init__(self) -> None:
        if self.kind not in ("legacy", "pid"):
            raise ValueError("kind must be 'legacy' or 'pid'")
        if (self.kind == "pid") != (self.gains is not None):
            raise ValueError("a PID needs gains; the legacy law takes none")

    def build(self, ratio: int):
        if self.kind == "legacy":
            return LegacyFFP(legacy_kp())
        return PID(Gains(*self.gains).pid_config(ratio))


@dataclass(frozen=True)
class EpisodeRun:
    spec: ControllerSpec
    trace: EpisodeTrace
    metrics: EpisodeMetrics
    inputs_sha256: str


def run_inputs(
    spec: ControllerSpec,
    inputs: EpisodeInputs,
    *,
    window: tuple[int, int] | None,
    epsilon: float,
    ratio: int,
) -> EpisodeRun:
    """Run one controller on one (dev or dev-derived what-if) input set."""
    require_dev(inputs)
    trace = run_episode(inputs, spec.build(ratio), dt=inputs.dt)
    metrics = measure(trace, inputs, window, epsilon)
    return EpisodeRun(spec, trace, metrics, trace.episode_inputs_sha256)


@lru_cache(maxsize=512)
def run(spec: ControllerSpec, family_id: str, sample_index: int) -> EpisodeRun:
    """Run one controller on one unmodified dev episode (cached)."""
    ep = episode(family_id, sample_index)
    return run_inputs(
        spec, ep.inputs, window=ep.window, epsilon=ep.epsilon, ratio=ep.ratio
    )
