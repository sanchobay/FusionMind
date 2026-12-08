"""A short illustration run on the practice cases only.

Label of every file written here: exploratory · dev split · not evidence.

Two outputs, each a CSV file with a JSON summary next to it:

* ``search_trace``: the trace of the exploratory search alone, one row per evaluation,
  with the lowest score so far. No other search method is shown next to it.
* ``model_response``: the output of the one-equation model and of the harder models for
  the same practice inputs under one fixed, hand-set controller. This illustrates the
  models, not a search.

The practice cases come from the core's public sampler, which refuses every case that
is not a practice case. Nothing here is evidence.
"""

import csv
import io
import json
import tempfile
import tomllib
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

from fusionmind.config import load_tier1_config
from fusionmind.controllers.pid import PID, PIDConfig
from fusionmind.parameters import ConfigError
from fusionmind.protocol import config_paths
from fusionmind.scenarios.base import sample_episode
from fusionmind.scenarios.suite import Suite, load_suite
from fusionmind.sim.inputs import DEV_SPLIT_ID
from fusionmind.sim.runner import run_episode
from fusionmind.stats import bound
from fusionmind.tuning.common import GainBounds, Gains, ObjectiveEpisode, PIDObjective

from . import LABEL
from .bayes import CHOSEN_BY, FALLBACK, BayesSearch
from .plants import SecondOrderPlant, SoftLimitPlant

SUITE_VERSION = "tier1-v1"
# [S] Illustrative choices for this run only. The project has not fixed its gain bounds.
BOUNDS = GainBounds(Gains(0.1, 0.0, 0.0), Gains(2.5, 0.6, 1.5))
BETA = 0.3
SOFT_LIMIT_SCALE = 8.0
FILES = (
    "search_trace.csv",
    "search_trace.json",
    "model_response.csv",
    "model_response.json",
)
_NOTE = "Illustration on practice cases only. Not evidence."


def repository_root() -> Path:
    """The repository that holds this package and the configuration files."""
    return Path(__file__).resolve().parents[2]


def practice_cases(suite: Suite) -> tuple[ObjectiveEpisode, ...]:
    """Every practice case of the suite, in suite order. Other cases are refused."""
    cases = []
    for family in suite.families:
        for key in suite.keys("dev", family):
            if key.split_id != DEV_SPLIT_ID:
                raise ConfigError("the illustration uses practice cases only")
            inputs = sample_episode(family.scenario, key, suite_seed=suite.suite_seed)
            cases.append(ObjectiveEpisode(inputs, suite))
    return tuple(cases)


def output_folder(out: Path | None, root: Path) -> Path:
    """Resolve the output folder. A repository's results folder is refused."""
    if out is None:
        return Path(tempfile.mkdtemp(prefix="fusionmind-exploratory-"))
    folder = Path(out).resolve()
    for part in (folder, *folder.parents):
        if part.name.casefold() == "results" and (
            part.parent == root or (part.parent / ".git").exists()
        ):
            raise ConfigError(
                "the illustration never writes inside a repository's results folder"
            )
    return folder


def run(
    out: Path | None = None,
    *,
    budget: int = 48,
    seed: int = 1,
    root: Path | None = None,
) -> Path:
    """Run the illustration and write the four labelled files. Return their folder."""
    root = repository_root() if root is None else Path(root).resolve()
    if out is not None:
        output_folder(out, root)  # Refuse a bad path before any simulation.
    paths = config_paths(SUITE_VERSION)
    suite = load_suite(root / paths["suite"], root / paths["parameters"])
    ratio = load_tier1_config(root / paths["parameters"])["N"].value
    cases = practice_cases(suite)
    payloads = {
        **_search_trace(suite, cases, ratio, budget, seed),
        **_model_response(root / paths["controllers"], cases, ratio),
    }
    folder = output_folder(out, root)
    folder.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        (folder / name).write_bytes(payloads[name])
    return folder


def _case_id(case: ObjectiveEpisode) -> dict:
    return {
        "family": case.family.scenario.id,
        "sample": case.inputs.key.sample_index,
        "inputs_sha256": case.inputs.sha256,
    }


def _search_trace(suite, cases, ratio, budget, seed) -> dict[str, bytes]:
    method = BayesSearch()
    objective = PIDObjective(cases, epsilon=suite.epsilon.value, ratio=ratio)
    result = method.tune(objective, BOUNDS, budget, seed)
    rows, lowest = [], float("inf")
    for record in result.candidates:
        lowest = min(lowest, record.result.score)
        gains = record.gains
        rows.append(
            (
                record.candidate_index + 1,
                CHOSEN_BY[record.iteration],
                gains.Kp,
                gains.Ki,
                gains.Kd,
                bound(record.result.score),
                bound(lowest),
            )
        )
    columns = {
        "evaluation": "count of evaluations so far, starting at 1",
        "chosen_by": "how the settings of this evaluation were chosen",
        "Kp": "proportional gain tried",
        "Ki": "integral gain tried",
        "Kd": "derivative gain tried",
        "score": "score of these settings on the practice cases; +inf marks a failed run",
        "lowest_score_so_far": "lowest score among all evaluations up to this one",
    }
    selected = result.selected
    summary = {
        "what": "Trace of one exploratory search on the practice cases.",
        "note": f"{_NOTE} One search method only. It is not part of the planned "
        "comparison of search methods.",
        "method": "exploratory Bayesian optimization with a Gaussian-process model",
        "reference": "[reference to be added by the paper author]",
        "score": "mean over the practice cases of the summed absolute difference "
        "between target and output; a lower score means closer tracking",
        "file": FILES[0],
        "columns": columns,
        "budget": budget,
        "seed": seed,
        "settings": asdict(method),
        "gain_bounds": {"lower": asdict(BOUNDS.lower), "upper": asdict(BOUNDS.upper)},
        "gain_bounds_note": "illustrative choice for this run",
        "practice_cases": [_case_id(case) for case in cases],
        "suite_file_sha256": suite.sha256,
        "evaluations": result.budget_used,
        "simulated_cases": result.episodes_used,
        "failed_evaluations": sum(
            record.result.failure_count > 0 for record in result.candidates
        ),
        "steps_without_a_model_fit": sum(
            record.iteration == FALLBACK for record in result.candidates
        ),
        "lowest_score": bound(selected.result.score),
        "gains_with_lowest_score": asdict(selected.gains),
    }
    return {FILES[0]: _csv(columns, rows), FILES[1]: _json(summary)}


def _model_response(controllers: Path, cases, ratio) -> dict[str, bytes]:
    raw = controllers.read_bytes()
    # The hand-set development controller, built as the core's evaluator builds it.
    config = PIDConfig(N=ratio, **tomllib.loads(raw.decode("utf-8"))["pid_fixed"])
    models = {
        "one_equation_model": None,
        "second_order_model": SecondOrderPlant(BETA),
        "soft_limit_model": SoftLimitPlant(SOFT_LIMIT_SCALE),
    }
    rows = []
    for case in cases:
        inputs = case.inputs
        outputs = [
            run_episode(inputs, PID(config), dt=inputs.dt, plant=plant).y_true.tolist()
            for plant in models.values()
        ]
        identity = _case_id(case)
        for k, target in enumerate(inputs.setpoint.tolist()):
            rows.append(
                (
                    identity["family"],
                    identity["sample"],
                    k,
                    target,
                    *(output[k] for output in outputs),
                )
            )
    columns = {
        "family": "kind of practice case: a step of the target, or a disturbance pulse",
        "sample": "number of the practice case within its family",
        "time": "time in steps, starting at 0",
        "target": "value the output should follow",
        "one_equation_model": "output of the one-equation model",
        "second_order_model": "output of the model with two lags in a row",
        "soft_limit_model": "output of the one-equation model with a smooth input limit",
    }
    summary = {
        "what": "Output of the one-equation model and of two harder models for the same "
        "practice inputs under one fixed controller.",
        "note": f"{_NOTE} This illustrates the models, not a search. All three models "
        "are simplified and dimensionless; they describe no device.",
        "file": FILES[2],
        "columns": columns,
        "controller": {
            "kind": "PID with fixed, hand-set gains, declared in the repository",
            "Kp": config.Kp,
            "Ki": config.Ki,
            "Kd": config.Kd,
            "derivative_filter_ratio": config.N,
            "settings_file_sha256": sha256(raw).hexdigest(),
        },
        "models": {
            "one_equation_model": "x[k+1] = x[k] + alpha*(K*u[k] - x[k]) + w[k]",
            "second_order_model": {
                "equations": "x1[k+1] = x1[k] + alpha*(K*u[k] - x1[k]) + w[k]; "
                "x2[k+1] = x2[k] + beta*(x1[k] - x2[k]); output x2",
                "beta": BETA,
            },
            "soft_limit_model": {
                "equation": "x[k+1] = x[k] + alpha*(K*g(u[k]) - x[k]) + w[k]; "
                "g(u) = scale*tanh(u/scale)",
                "scale": SOFT_LIMIT_SCALE,
            },
            "note": "u is the command after the actuator limits and the transport "
            "delay; beta and scale are illustrative choices for this run; the starting "
            "command holds the two linear models at rest, but not the model with the "
            "smooth input limit",
        },
        "practice_cases": [
            {
                **_case_id(case),
                "alpha": case.inputs.plant_params.alpha,
                "K": case.inputs.plant_params.K,
                "delay_steps": case.inputs.plant_params.d,
            }
            for case in cases
        ],
        "rows": len(rows),
    }
    return {FILES[2]: _csv(columns, rows), FILES[3]: _json(summary)}


def _csv(columns, rows) -> bytes:
    """CSV bytes whose top line is a comment line with the label."""
    buffer = io.StringIO(newline="")
    buffer.write(f"# {LABEL}\n")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def _json(summary: dict) -> bytes:
    """JSON bytes whose leading field is the label."""
    document = {"label": LABEL, **summary}
    text = json.dumps(document, ensure_ascii=False, indent=2, allow_nan=False)
    return (text + "\n").encode("utf-8")
