"""Dev-only tuning and evaluation runs with the existing ``fusionmind`` code.

Settings mirror the December 7-8 Part B proposal table (rows U-08 "search budget" and
"bounds and nominal"); they are not frozen. Only dev keys are built:
``fusionmind.scenarios.base.sample_episode`` refuses any other split.
"""

import platform
import subprocess
import time
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

import numpy as np

from fusionmind.controllers.pid import PID
from fusionmind.metrics import measure
from fusionmind.scenarios.base import sample_episode
from fusionmind.scenarios.suite import Suite, load_suite
from fusionmind.sim.inputs import DEV_SPLIT_ID, EpisodeKey
from fusionmind.sim.runner import run_episode
from fusionmind.tuning.cem import CEM
from fusionmind.tuning.common import GainBounds, Gains, ObjectiveEpisode, PIDObjective
from fusionmind.tuning.grid import GridSearch

PROJECT = Path(__file__).resolve().parents[2]
BOUNDS = GainBounds(Gains(0.05, 0.0, 0.0), Gains(2.5, 0.6, 2.0))
BUDGET = 1_000
GRID_AXES = (10, 10, 10)
CEM_SETTINGS = {
    "population_size": 50,
    "elite_count": 5,
    "sigma0": 0.25,
    "sigma_min": 0.02,
}
CEM_SEED = 20_261_201
N_TUNE = 32


def dev_suite(project: Path = PROJECT) -> Suite:
    return load_suite(
        project / "configs/suites/tier1-v1.toml",
        project / "configs/parameters/tier1.toml",
    )


def step_family(suite: Suite):
    return next(family for family in suite.families if family.response == "step")


def dev_cases(suite: Suite, samples) -> list[ObjectiveEpisode]:
    """Primary (step) dev episodes for the given sample indices."""
    family = step_family(suite)
    split = suite.split_id("dev")
    if split != DEV_SPLIT_ID:
        raise RuntimeError("dev analysis must use the dev split only")
    return [
        ObjectiveEpisode(
            sample_episode(
                family.scenario,
                EpisodeKey(suite.version, split, family.index, sample),
                suite_seed=suite.suite_seed,
            ),
            suite,
        )
        for sample in samples
    ]


def ratio_and_epsilon(suite: Suite) -> tuple[int, float]:
    return step_family(suite).scenario.parameters["N"].value, suite.epsilon.value


@dataclass(frozen=True)
class TunedRun:
    method: str
    seed: int | None
    batch: int
    gains: Gains
    score: float
    candidates: int
    failed_candidates: int
    failed_episodes: int
    episodes: int
    seconds: float


def tune(
    method: str,
    cases,
    *,
    ratio: int,
    epsilon: float,
    batch: int,
    seed: int | None = None,
    budget: int = BUDGET,
    grid_axes=GRID_AXES,
    cem_settings=None,
) -> TunedRun:
    objective = PIDObjective(cases, ratio=ratio, epsilon=epsilon)
    start = time.perf_counter()
    if method == "grid":
        result = GridSearch(*grid_axes).tune(objective, BOUNDS, budget)
    elif method == "cem":
        result = CEM(**(cem_settings or CEM_SETTINGS)).tune(
            objective, BOUNDS, budget, seed
        )
    else:
        raise ValueError(f"unknown method {method!r}")
    seconds = time.perf_counter() - start
    records = result.candidates
    return TunedRun(
        method,
        seed,
        batch,
        result.require_finite_selection(),
        float(result.selected.result.score),
        len(records),
        sum(record.result.failure_count > 0 for record in records),
        sum(record.result.failure_count for record in records),
        sum(record.result.episodes_used for record in records),
        seconds,
    )


def evaluate(gains: Gains, cases, *, ratio: int, epsilon: float) -> list[float | None]:
    """Per-episode IAE with the PIDObjective failure semantics; None marks a failure."""
    controller = PID(gains.pid_config(ratio))
    values: list[float | None] = []
    for case in cases:
        inputs = case.inputs
        try:
            trace = run_episode(inputs, controller, dt=inputs.dt)
            metrics = measure(trace, inputs, case.window, epsilon)
        except Exception:  # noqa: BLE001 - ADR-006 A5 counts any episode error.
            values.append(None)
            continue
        ok = (
            metrics.failure is None
            and metrics.iae is not None
            and isfinite(metrics.iae)
        )
        values.append(float(metrics.iae) if ok else None)
    return values


def environment() -> dict:
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "git_head": commit,
    }
