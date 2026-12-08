"""Exploratory Bayesian optimization of the three PID gains, with numpy only.

Label for every output made with this module: exploratory · dev split · not evidence.

The search keeps a Gaussian-process model of the score over the settings tried so far.
At each step an expected-improvement rule picks the next settings to try. The module
follows the tuner contract of the core package: the same ``tune`` call, every candidate
through the core's budget counter, and the core's own result type and tie rule.

It is not part of the project's planned comparison of search methods, and nothing here
says how any two search methods compare.
"""

from dataclasses import dataclass
from math import erfc, pi, sqrt
from typing import ClassVar

import numpy as np

from fusionmind.parameters import ConfigError, finite_float, nonnegative_int
from fusionmind.tuning.common import (
    CandidateBudget,
    GainBounds,
    Gains,
    Objective,
    TuningResult,
)

# How a candidate was chosen. The code is stored in the core's ``iteration`` log column.
INITIAL, MODEL, FALLBACK = 0, 1, 2
CHOSEN_BY = (
    "initial random point",
    "expected improvement on the model",
    "random point after a failed model fit",
)

_JITTER_FACTORS = (1.0, 10.0, 100.0, 1000.0)
_NEAR_SPREADS = (0.1, 0.03, 0.01)  # unit-cube spread of points near the lowest score
_NEAR_POINTS = 8  # points per spread


@dataclass(frozen=True)
class BayesSearch:
    """Settings of the exploratory search. They are checked before any simulation.

    ``initial_points`` settings are drawn at random before the model is used.
    ``acquisition_candidates`` random settings are scored by the model at each later step.
    ``length_scales`` is the short list of kernel length scales, in unit-cube units, from
    which the fit takes the one with the highest marginal likelihood. ``jitter`` is added
    to the diagonal of the kernel matrix.
    """

    initial_points: int = 8
    acquisition_candidates: int = 256
    length_scales: tuple[float, ...] = (0.1, 0.2, 0.4, 0.8)
    jitter: float = 1e-6
    name: ClassVar[str] = "exploratory_bayes"

    def __post_init__(self) -> None:
        for label in ("initial_points", "acquisition_candidates"):
            if nonnegative_int(getattr(self, label), label) < 1:
                raise ConfigError(f"{label} must be at least 1")
        if not isinstance(self.length_scales, (tuple, list)) or not self.length_scales:
            raise ConfigError("length_scales must be a nonempty list")
        scales = tuple(
            finite_float(scale, "kernel length scale") for scale in self.length_scales
        )
        if min(scales) <= 0 or len(set(scales)) != len(scales):
            raise ConfigError("kernel length scales must be positive and distinct")
        object.__setattr__(self, "length_scales", scales)
        object.__setattr__(self, "jitter", finite_float(self.jitter, "jitter"))
        if self.jitter <= 0:
            raise ConfigError("jitter must be positive")

    def tune(
        self,
        objective: Objective,
        bounds: GainBounds,
        budget_candidates: int,
        seed: int,
    ) -> TuningResult:
        """Spend exactly ``budget_candidates`` evaluations and return the core result.

        Each step draws a seeded candidate set in the unit cube of the three gains. The
        initial steps take the candidates in the order drawn. Later steps add a few
        points near the lowest score so far and rank all candidates by expected
        improvement on a Gaussian-process fit of every score so far. A step evaluates
        the highest-ranked candidate whose gains were not tried before, so a repeated
        proposal moves on to the next candidate in the same fixed order.
        """
        if nonnegative_int(budget_candidates, "candidate budget") < self.initial_points:
            raise ConfigError("the candidate budget must cover the initial points")
        rng = np.random.default_rng(nonnegative_int(seed, "tuning seed"))
        budget = CandidateBudget(self.name, objective, budget_candidates)
        lower = np.array([bounds.lower.Kp, bounds.lower.Ki, bounds.lower.Kd])
        upper = np.array([bounds.upper.Kp, bounds.upper.Ki, bounds.upper.Kd])

        def to_gains(unit: np.ndarray) -> Gains:
            # Same mapping as the core's CEM: exact endpoints, never outside the bounds.
            scaled = np.clip(lower + unit * (upper - lower), lower, upper)
            return Gains(*map(float, np.where(unit == 1, upper, scaled)))

        records, units, tried = [], [], set()
        for step in range(budget_candidates):
            candidates = rng.random((self.acquisition_candidates, 3))
            ranking, chosen_by = None, INITIAL
            if step >= self.initial_points:
                lowest = min(records, key=lambda record: record.rank)
                if lowest.result.score < np.inf:
                    near = _near(rng, units[lowest.candidate_index])
                    candidates = np.vstack((candidates, near))
                scores = [record.result.score for record in records]
                ranking = self._rank(np.array(units), _targets(scores), candidates)
                chosen_by = FALLBACK if ranking is None else MODEL
            order = range(len(candidates)) if ranking is None else ranking
            pick = next(
                (i for i in order if to_gains(candidates[i]) not in tried), order[0]
            )
            gains = to_gains(candidates[pick])
            records.append(budget.evaluate(gains, iteration=chosen_by))
            units.append(candidates[pick])
            tried.add(gains)
        return budget.finish()

    def _rank(
        self, x: np.ndarray, y: np.ndarray | None, candidates: np.ndarray
    ) -> np.ndarray | None:
        """Candidate indices by falling expected improvement, or None if no fit exists."""
        fit = None if y is None else self._fit(x, y)
        if fit is None:
            return None
        scale, lower, weights = fit
        cross = _kernel(candidates, x, scale)
        mean = cross @ weights
        variance = 1.0 - (np.linalg.solve(lower, cross.T) ** 2).sum(axis=0)
        gain = _expected_improvement(mean, np.sqrt(np.maximum(variance, 0.0)), y.min())
        return np.argsort(-gain, kind="stable") if np.isfinite(gain).all() else None

    def _fit(self, x: np.ndarray, y: np.ndarray) -> tuple | None:
        """Pick the length scale with the highest marginal likelihood.

        A Cholesky factorisation that fails is repeated with more jitter a few times.
        A length scale that still fails is skipped. None means that no scale could be
        fitted; the caller then takes a random candidate and logs the step as such.
        """
        chosen = None
        for scale in self.length_scales:
            base = _kernel(x, x, scale)
            for multiple in _JITTER_FACTORS:
                noise = multiple * self.jitter * np.eye(len(x))
                try:
                    lower = np.linalg.cholesky(base + noise)
                except np.linalg.LinAlgError:
                    continue
                weights = np.linalg.solve(lower.T, np.linalg.solve(lower, y))
                evidence = -0.5 * (y @ weights) - np.log(np.diag(lower)).sum()
                if np.isfinite(evidence) and (chosen is None or evidence > chosen[0]):
                    chosen = (evidence, scale, lower, weights)
                break
        return None if chosen is None else chosen[1:]


def _near(rng: np.random.Generator, anchor: np.ndarray) -> np.ndarray:
    """A few seeded points around ``anchor``, kept inside the unit cube."""
    spread = np.repeat(_NEAR_SPREADS, _NEAR_POINTS)[:, None]
    return np.clip(anchor + spread * rng.standard_normal((spread.size, 3)), 0.0, 1.0)


def _kernel(a: np.ndarray, b: np.ndarray, scale: float) -> np.ndarray:
    """Matern 5/2 kernel with unit variance and one length scale for all three gains."""
    distance = np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=2))
    r = sqrt(5.0) * distance / scale
    return (1.0 + r + r * r / 3.0) * np.exp(-r)


def _targets(scores: list[float]) -> np.ndarray | None:
    """Standardised scores for the model fit.

    A failed candidate has the score +inf. The model cannot use that, so it is entered
    as a finite penalty: the highest finite score seen so far plus the spread of the
    finite scores (or plus that score's size, at least 1, when they are all equal).
    With no finite score yet every target is zero. None means the numbers overflowed.
    """
    values = np.array(scores, dtype=np.float64)
    finite = values[np.isfinite(values)]
    if not finite.size:
        return np.zeros(values.size)
    with np.errstate(over="ignore", invalid="ignore"):
        spread = finite.max() - finite.min()
        penalty = finite.max() + (spread if spread > 0 else max(finite.max(), 1.0))
        filled = np.where(np.isfinite(values), values, penalty)
        deviation = filled.std()
        targets = (filled - filled.mean()) / (deviation if deviation > 0 else 1.0)
    return targets if np.isfinite(targets).all() else None


def _expected_improvement(
    mean: np.ndarray, deviation: np.ndarray, lowest: float
) -> np.ndarray:
    """Expected amount by which each point would fall below the lowest target so far."""
    gap = lowest - mean
    z = gap / np.where(deviation > 0, deviation, 1.0)
    below = 0.5 * np.array([erfc(-value / sqrt(2.0)) for value in z])
    density = np.exp(-0.5 * z * z) / sqrt(2.0 * pi)
    return np.where(
        deviation > 0, gap * below + deviation * density, np.maximum(gap, 0.0)
    )
