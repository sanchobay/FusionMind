"""Shared objectives and accounting from accepted ADR-006 A3–A6 and A10."""

import csv
import io
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field, replace
from math import inf, isfinite
from statistics import fmean, mean
from typing import TYPE_CHECKING, Protocol

from ..controllers.base import Controller
from ..controllers.pid import PID, PIDConfig
from ..metrics import measure, step_window
from ..parameters import ConfigError, finite_float, nonnegative_int
from ..protocol import TuneAccess, require_tune_access
from ..scenarios.suite import Family, Suite
from ..sim.inputs import DEV_SPLIT_ID, TUNE_SPLIT_ID, EpisodeInputs
from ..sim.runner import EpisodeTrace, run_episode
from ..stats import bound

if TYPE_CHECKING:
    from .nominal import NominalPlant


@dataclass(frozen=True, order=True)
class Gains:
    Kp: float
    Ki: float
    Kd: float

    def __post_init__(self) -> None:
        for name in ("Kp", "Ki", "Kd"):
            object.__setattr__(self, name, finite_float(getattr(self, name), name))
        if self.Kp <= 0 or self.Ki < 0 or self.Kd < 0:
            raise ConfigError("gains require Kp > 0, Ki >= 0 and Kd >= 0")

    def pid_config(self, ratio: int) -> PIDConfig:
        return PIDConfig(self.Kp, self.Ki, self.Kd, N=ratio)


@dataclass(frozen=True)
class GainBounds:
    lower: Gains
    upper: Gains

    def __post_init__(self) -> None:
        if any(
            getattr(self.lower, name) >= getattr(self.upper, name)
            for name in ("Kp", "Ki", "Kd")
        ):
            raise ConfigError(
                "each lower gain bound must be strictly below its upper bound"
            )


@dataclass(frozen=True)
class ObjectiveEpisode:
    inputs: EpisodeInputs
    suite: Suite = field(repr=False, compare=False)
    family: Family = field(init=False, repr=False, compare=False)
    window: tuple[int, int] | None = field(init=False)

    def __post_init__(self) -> None:
        suite = self.suite
        inputs = self.inputs
        if inputs.key.suite_version != suite.version:
            raise ConfigError(
                "objective episode must belong to the supplied suite version"
            )
        family = next(
            (
                family
                for family in suite.families
                if family.index == inputs.key.scenario_index
            ),
            None,
        )
        if family is None:
            raise ConfigError("objective episode has no matching suite family")
        if (
            len(inputs.setpoint) != family.scenario.horizon_steps
            or inputs.dt != family.scenario.dt
        ):
            raise ConfigError(
                "objective episode horizon and dt must match the suite family"
            )
        window = None
        if family.response == "step":
            window = step_window(
                inputs.setpoint,
                inputs.disturbance,
                minimum=suite.l_min.value,
                stochastic=family.scenario.parameters["disturbance_std"].value != 0,
            )
        elif (inputs.setpoint != inputs.setpoint[0]).any():
            raise ConfigError(
                "disturbance objective episode requires a constant setpoint"
            )
        if window != family.window:
            raise ConfigError(
                "objective episode window does not match the suite family"
            )
        object.__setattr__(self, "window", window)
        object.__setattr__(self, "family", family)


@dataclass(frozen=True)
class CandidateResult:
    score: float
    episodes_used: int
    failure_count: int = 0
    first_failure: str | None = None

    def __post_init__(self) -> None:
        if (
            not nonnegative_int(self.episodes_used, "episodes_used")
            or nonnegative_int(self.failure_count, "failure_count") > self.episodes_used
        ):
            raise ConfigError("candidate episode and failure counts are inconsistent")
        if self.failure_count:
            if self.score != inf or not self.first_failure:
                raise ConfigError(
                    "a failed candidate requires +inf and a first failure"
                )
        elif (
            not isfinite(self.score) or self.score < 0 or self.first_failure is not None
        ):
            raise ConfigError(
                "a successful candidate requires a finite, nonnegative IAE score"
            )


class EpisodeRunner(Protocol):
    def __call__(
        self, inputs: EpisodeInputs, controller: Controller, *, dt: float
    ) -> EpisodeTrace: ...


class Objective(Protocol):
    @property
    def episode_count(self) -> int: ...

    def __call__(self, gains: Gains, *, runner: EpisodeRunner) -> CandidateResult: ...


class PIDObjective:
    """Reuse an ordered batch of immutable inputs for every candidate."""

    def __init__(
        self,
        episodes: Sequence[ObjectiveEpisode],
        *,
        ratio: int,
        epsilon: float,
        tune_access: TuneAccess | None = None,
    ) -> None:
        self._episodes = tuple(episodes)
        self._tune_access = tune_access
        self._split_id = TUNE_SPLIT_ID if tune_access is not None else DEV_SPLIT_ID
        if tune_access is not None:
            access = require_tune_access(tune_access)
            if (
                any(case.suite is not access.suite for case in self._episodes)
                or tuple(case.inputs.key for case in self._episodes)
                != tuple(key for _, key in access.batch)
                or ratio != access.ratio
                or epsilon != access.suite.epsilon.value
            ):
                raise ConfigError("objective does not match the registered tune batch")
        if any(case.inputs.key.split_id != self._split_id for case in self._episodes):
            raise ConfigError(
                "the objective accepts only dev or the authorized tune batch"
            )
        if not self._episodes or len(
            {case.inputs.key for case in self._episodes}
        ) != len(self._episodes):
            raise ConfigError(
                "objective requires a nonempty batch of unique episode keys"
            )
        self._ratio = nonnegative_int(ratio, "derivative-filter ratio")
        self._epsilon = finite_float(epsilon, "epsilon")
        if not self._ratio or self._epsilon <= 0:
            raise ConfigError(
                "the derivative-filter ratio and epsilon must be positive"
            )

    @property
    def episode_count(self) -> int:
        return len(self._episodes)

    def with_nominal(self, nominal: "NominalPlant") -> "PIDObjective":
        """Use the same exogenous batch with the C_nom plant substitution."""
        if (
            self._tune_access is not None
            and nominal != self._tune_access.settings.nominal
        ):
            raise ConfigError(
                "nominal plant does not match the registered tune settings"
            )
        for family in {
            case.family.index: case.family for case in self._episodes
        }.values():
            family.with_overrides(asdict(nominal))
        return PIDObjective(
            [
                replace(
                    case,
                    inputs=nominal.apply(
                        case.inputs,
                        equilibrium=case.family.scenario.u_init_rule == "equilibrium",
                    ),
                )
                for case in self._episodes
            ],
            ratio=self._ratio,
            epsilon=self._epsilon,
            tune_access=self._tune_access,
        )

    def __call__(
        self, gains: Gains, *, runner: EpisodeRunner | None = None
    ) -> CandidateResult:
        if runner is None:
            if self._split_id != DEV_SPLIT_ID:
                raise ConfigError("authorized tune requires the budget-counted runner")
            runner = run_episode
        controller = PID(gains.pid_config(self._ratio))
        # A3 treats an invalid PID as a defect. Preflight its derived constants before
        # recording any simulation failures. The runner resets it for each episode.
        first = self._episodes[0].inputs
        p = first.plant_params
        controller.reset(
            (p.u_min, p.u_max), first.u_init, first.setpoint[0], first.x0, first.dt
        )

        values = []
        calls = 0
        failures = 0
        first_failure = None
        for case in self._episodes:
            inputs = case.inputs
            try:
                calls += 1
                trace = runner(inputs, controller, dt=inputs.dt)
                metrics = measure(trace, inputs, case.window, self._epsilon)
            except Exception as exc:  # noqa: BLE001 - ADR-006 A5 accounts for any episode error.
                failure = f"{type(exc).__name__}: {exc}"
            else:
                if metrics.failure is not None:
                    failure = metrics.failure
                elif metrics.iae is None or not isfinite(metrics.iae):
                    failure = "non-finite or missing IAE"
                else:
                    values.append(metrics.iae)
                    continue
            failures += 1
            if first_failure is None:
                first_failure = f"{inputs.key}: {failure}"

        score = inf
        if not failures:
            try:
                score = fmean(values)
            except OverflowError:
                # mean uses exact ratios when the finite IAEs have an overflowing sum.
                score = mean(values)
        return CandidateResult(score, calls, failures, first_failure)


@dataclass(frozen=True)
class CandidateRecord:
    candidate_index: int
    gains: Gains
    result: CandidateResult
    iteration: int | None = None

    @property
    def rank(self) -> tuple[float, Gains]:
        return self.result.score, self.gains


@dataclass(frozen=True)
class TuningResult:
    tuner: str
    candidates: tuple[CandidateRecord, ...]
    selected: CandidateRecord

    @property
    def budget_used(self) -> int:
        return len(self.candidates)

    @property
    def episodes_used(self) -> int:
        return sum(candidate.result.episodes_used for candidate in self.candidates)

    @property
    def selection_is_finite(self) -> bool:
        return isfinite(self.selected.result.score)

    def require_finite_selection(self) -> Gains:
        """Validation boundary for consumers of a selected gain vector."""
        if not self.selection_is_finite:
            raise ConfigError("a non-finite selection cannot be used for gains freeze")
        return self.selected.gains

    def summary(self) -> dict:
        gains = self.selected.gains
        return {
            self.tuner: {
                "gains": {"Kp": gains.Kp, "Ki": gains.Ki, "Kd": gains.Kd},
                "J": bound(self.selected.result.score),
                "selection_is_finite": self.selection_is_finite,
                "budget_used": self.budget_used,
                "episodes_used": self.episodes_used,
            }
        }

    def candidate_log_csv(self) -> bytes:
        """Serialize the candidate log without publishing a run."""
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        has_iterations = any(
            candidate.iteration is not None for candidate in self.candidates
        )
        writer.writerow(
            (
                "tuner",
                "candidate_index",
                *(("iteration",) if has_iterations else ()),
                "Kp",
                "Ki",
                "Kd",
                "J",
                "failure_count",
                "first_failure",
            )
        )
        for candidate in self.candidates:
            gains, result = candidate.gains, candidate.result
            writer.writerow(
                (
                    self.tuner,
                    candidate.candidate_index,
                    *((candidate.iteration,) if has_iterations else ()),
                    gains.Kp,
                    gains.Ki,
                    gains.Kd,
                    bound(result.score),
                    result.failure_count,
                    result.first_failure,
                )
            )
        return buffer.getvalue().encode("utf-8")


class CandidateBudget:
    """Enforce the candidate cap and select from the recorded evaluations."""

    def __init__(
        self, tuner: str, objective: Objective, budget_candidates: int
    ) -> None:
        self._limit = nonnegative_int(budget_candidates, "candidate budget")
        self._episode_count = nonnegative_int(
            objective.episode_count, "objective episode count"
        )
        if not self._limit or not self._episode_count:
            raise ConfigError(
                "candidate budget and objective episode count must be positive"
            )
        self._objective = objective
        self._tuner = tuner
        self._records: list[CandidateRecord] = []
        self._ordered_inputs = (
            tuple(case.inputs for case in objective._episodes)
            if isinstance(objective, PIDObjective)
            else None
        )

    def evaluate(
        self, gains: Gains, *, iteration: int | None = None
    ) -> CandidateRecord:
        if len(self._records) >= self._limit:
            raise ConfigError("candidate budget exhausted")
        observed_calls = 0

        def counted_runner(
            inputs: EpisodeInputs, controller: Controller, *, dt: float
        ) -> EpisodeTrace:
            nonlocal observed_calls
            if observed_calls >= self._episode_count:
                raise ConfigError("candidate episode budget exhausted")
            if self._ordered_inputs is None:
                if inputs.key.split_id != DEV_SPLIT_ID:
                    raise ConfigError("the objective accepts only dev episodes")
            elif (
                observed_calls >= len(self._ordered_inputs)
                or inputs is not self._ordered_inputs[observed_calls]
            ):
                raise ConfigError("objective inputs must match the ordered batch")
            observed_calls += 1
            return run_episode(inputs, controller, dt=dt)

        result = self._objective(gains, runner=counted_runner)
        if (
            observed_calls != self._episode_count
            or result.episodes_used != observed_calls
        ):
            raise ConfigError("objective did not evaluate the full ordered batch")
        record = CandidateRecord(len(self._records), gains, result, iteration)
        self._records.append(record)
        return record

    def finish(self) -> TuningResult:
        if len(self._records) != self._limit:
            raise ConfigError("candidate budget was not fully used")
        selected = min(self._records, key=lambda record: record.rank)
        return TuningResult(self._tuner, tuple(self._records), selected)
