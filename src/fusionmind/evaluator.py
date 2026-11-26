"""Execute the declared Tier 1 schedule with one input object per paired episode."""

import csv
import io
import tomllib
from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from .config import canonical_json, canonical_sha256, load_tier1_config
from .controllers.legacy_ffp import LegacyFFP
from .controllers.pid import PID, PIDConfig
from .metrics import EpisodeMetrics, measure
from .parameters import ConfigError, nonnegative_int
from .protocol import (
    ProtocolError,
    authorize,
    config_paths,
    digest,
    git,
    require_tune_access,
    start_attempt,
)
from .provenance import write_run
from .scenarios.base import _sample_episode
from .scenarios.suite import identifier, load_suite
from .sim.actuator import clip
from .sim.inputs import EpisodeKey
from .sim.runner import run_episode
from .stats import aggregate, compare
from .tuning.common import ObjectiveEpisode, PIDObjective
from .tuning.workflow import (
    CITATION_REGISTER,
    candidate_payload,
    verified_method_sources,
    verify_tuning_payload,
)

KEY_COLUMNS = ("suite_version", "split_id", "scenario_index", "sample_index")
ROW_COLUMNS = (
    "block",
    "variant",
    "override_sha256",
    "family",
    *KEY_COLUMNS,
    "controller",
    "episode_inputs_sha256",
    "alpha",
    "K",
    "d",
    "u_min",
    "u_max",
    "x0",
    "u_init",
    "u_init_clipped",
    "dt",
    "status",
    "failure",
    *EpisodeMetrics.names,
    "not_settled",
)


@dataclass(frozen=True)
class Block:
    id: str
    families: tuple[str, ...]
    controllers: tuple[str, ...]
    variants: tuple[dict, ...]
    contrasts: tuple[tuple[str, str], ...]


def load_blocks(experiment, suite, split):
    known = {f.scenario.id: f for f in suite.families}
    all_ids = [identifier(item["id"]) for item in experiment["blocks"]]
    if len(set(all_ids)) != len(all_ids) or any(
        item["split"] not in ("dev", "tune", "test") for item in experiment["blocks"]
    ):
        raise ConfigError("schedule needs unique block IDs and recognized splits")
    blocks = []
    for item in experiment["blocks"]:
        if item["split"] != split:
            continue
        name = item["id"]
        families, controllers = tuple(item["families"]), tuple(item["controllers"])
        if (
            not families
            or len(set(families)) != len(families)
            or not set(families) <= known.keys()
        ):
            raise ConfigError(f"{name}: unknown, duplicate or missing families")
        if not controllers or len(set(controllers)) != len(controllers):
            raise ConfigError(f"{name}: missing or duplicate controllers")
        for controller in controllers:
            identifier(controller)
        role = "supplementary" if name == "E-X" else "primary"
        if name in ("E-P", "E-S", "E-A", "E-X") and any(
            known[f].role != role for f in families
        ):
            raise ConfigError(f"{name}: expected {role} families")
        variants = tuple(item.get("variants", [{}]))
        if name == "E-S" and len({key for variant in variants for key in variant}) < 2:
            raise ConfigError(
                "E-S requires an ordered grid over at least two plant parameters"
            )
        if not variants or len({canonical_sha256(v) for v in variants}) != len(
            variants
        ):
            raise ConfigError(f"{name}: expected unique sensitivity points")
        if name != "E-S" and variants != ({},):
            raise ConfigError(f"{name}: parameter overrides are limited to E-S")
        for variant in variants:
            for family in families:
                known[family].with_overrides(variant)
        contrasts = []
        if "contrast" in item:
            pair = tuple(item["contrast"])
            if (
                len(pair) != 2
                or pair[0] == pair[1]
                or not set(pair) <= set(controllers)
            ):
                raise ConfigError(
                    f"{name}: contrast must name two included controllers"
                )
            contrasts.append(pair)
        if ("C", "B2") in contrasts and "B1" in controllers:
            contrasts.extend((("C", "B1"), ("B2", "B1")))
        if name == "E-P" and ("C", "B2") not in contrasts:
            raise ConfigError("E-P requires the C minus B2 contrast")
        blocks.append(Block(name, families, controllers, variants, tuple(contrasts)))
    if not blocks or (
        split == "test"
        and {block.id for block in blocks} != {"E-P", "E-S", "E-A", "E-X"}
    ):
        raise ConfigError(
            "schedule must contain all blocks required for the requested split"
        )
    if split == "tune" and [block.id for block in blocks] != ["T-tune"]:
        raise ConfigError("the tuning split requires the T-tune block")
    return blocks


def _controllers(blocks, settings, authorization, ratio):
    controllers = {}
    for name in sorted({name for block in blocks for name in block.controllers}):
        if name == "legacy_ffp":
            controllers[name] = LegacyFFP(**settings[name])
        else:
            definition = (authorization.gains or {}).get(name, settings.get(name))
            if definition is None:
                raise ConfigError(f"{name}: controller gains are unavailable")
            if (
                authorization.gains is not None
                and name != "pid_fixed"
                and name not in authorization.gains
            ):
                raise ConfigError(
                    f"{name}: evaluated gains must come from the gains lock"
                )
            controllers[name] = PID(PIDConfig(N=ratio, **definition))
    return controllers


def _override_inputs(family, inputs, overrides):
    if not overrides:
        return inputs
    p = replace(inputs.plant_params, **overrides)
    initial = inputs.u_init
    if family.scenario.u_init_rule == "equilibrium":
        initial = clip(inputs.x0 / p.K, p.u_min, p.u_max)
    return replace(inputs, plant_params=p, u_init=initial)


def _row(block, variant, family, inputs, name, metrics):
    p, key = inputs.plant_params, inputs.key
    row = {
        "block": block.id,
        "variant": str(variant),
        "override_sha256": canonical_sha256(block.variants[variant]),
        "family": family.scenario.id,
        "suite_version": key.suite_version,
        "split_id": str(key.split_id),
        "scenario_index": str(key.scenario_index),
        "sample_index": str(key.sample_index),
        "controller": name,
        "episode_inputs_sha256": inputs.sha256,
        "alpha": str(p.alpha),
        "K": str(p.K),
        "d": str(p.d),
        "u_min": str(p.u_min),
        "u_max": str(p.u_max),
        "x0": str(inputs.x0),
        "u_init": str(inputs.u_init),
        "dt": str(inputs.dt),
        "u_init_clipped": str(family.u_init_clipped(inputs)).lower(),
        "status": "failed" if metrics.failure else "ok",
        "failure": metrics.failure or "",
    }
    for metric in (*EpisodeMetrics.names, "not_settled"):
        value = getattr(metrics, metric)
        if family.response == "disturbance" and metric in (
            "overshoot",
            "settling_time",
            "not_settled",
        ):
            row[metric] = "N/A"
        elif metrics.failure:
            row[metric] = "failed"
        else:
            row[metric] = "N/A" if value is None else str(value).lower()
    return row


def _tuning_batch(suite, block, tuning):
    families = {
        family.index: family
        for family in suite.families
        if family.scenario.id in block.families
    }
    count = dict(suite.samples)["tune"]
    batch = []
    for item in tuning.get("batch", []):
        index = nonnegative_int(item["scenario_index"], "scenario_index")
        sample = nonnegative_int(item["sample_index"], "sample_index")
        if index not in families or sample >= count:
            raise ConfigError("tuning batch key is outside the declared tuning block")
        batch.append(
            (
                families[index],
                EpisodeKey(suite.version, suite.split_id("tune"), index, sample),
            )
        )
    if not batch or len({key for _, key in batch}) != len(batch):
        raise ConfigError("tune requires a nonempty, ordered batch of unique keys")
    if {family.scenario.id for family, _ in batch} != set(block.families):
        raise ConfigError("tuning batch must cover the declared tuning families")
    if "C_nom" in block.controllers:
        nominal = tuning.get("nominal", {})
        if set(nominal) != {"alpha", "K", "d"}:
            raise ConfigError("C_nom requires declared nominal plant parameters")
        for family in families.values():
            family.with_overrides(nominal)
    return batch


def _evaluate(suite, split, blocks, controllers, *, test_access=None):
    families = {f.scenario.id: f for f in suite.families}
    sampled = {}
    rows = []
    hashes = []
    for block in blocks:
        for variant, overrides in enumerate(block.variants):
            keys = (
                (families[name], key)
                for name in block.families
                for key in suite.keys(split, families[name])
            )
            for family, key in keys:
                if key not in sampled:
                    sampled[key] = _sample_episode(
                        family.scenario,
                        key,
                        suite_seed=suite.suite_seed,
                        test_access=test_access,
                    )
                inputs = _override_inputs(family, sampled[key], overrides)
                hashes.append(inputs.sha256)
                for controller in block.controllers:
                    try:
                        trace = run_episode(
                            inputs, controllers[controller], dt=inputs.dt
                        )
                    except Exception as exc:  # noqa: BLE001 - ADR-008 records any runner exception.
                        metrics = EpisodeMetrics(failure=f"{type(exc).__name__}: {exc}")
                    else:
                        metrics = measure(
                            trace, inputs, family.window, suite.epsilon.value
                        )
                    rows.append(
                        _row(block, variant, family, inputs, controller, metrics)
                    )
    return rows, canonical_sha256(hashes)


def make_summary(rows, settings):
    groups = defaultdict(list)
    for row in rows:
        key = (row["block"], row["variant"], row["controller"])
        groups[(*key, row["family"])].append(row)
        groups[(*key, None)].append(row)
    aggregates = [
        {
            "block": block,
            "variant": variant,
            "controller": controller,
            "family": family,
            "metrics": {
                metric: aggregate(group, metric) for metric in EpisodeMetrics.names
            },
        }
        for (block, variant, controller, family), group in groups.items()
    ]
    comparisons = []
    for (block, variant, controller, family), group in groups.items():
        if family is not None:
            continue
        for left, right in settings["contrasts"].get(block, []):
            if left != controller:
                continue
            other = groups[(block, variant, right, None)]
            keyed = [
                {tuple(row[k] for k in KEY_COLUMNS): row for row in entries}
                for entries in (group, other)
            ]
            comparisons.append(
                {
                    "block": block,
                    "variant": variant,
                    "contrast": [left, right],
                    "metrics": {
                        metric: compare(
                            *keyed,
                            metric,
                            resamples=settings["resamples"],
                            seed=settings["seed"],
                        )
                        for metric in EpisodeMetrics.names
                    },
                }
            )
    return {"aggregates": aggregates, "comparisons": comparisons}


def episode_csv(rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=ROW_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode()


def _sample_tuning_batch(access):
    access = require_tune_access(access)
    return tuple(
        ObjectiveEpisode(
            _sample_episode(
                family.scenario,
                key,
                suite_seed=access.suite.suite_seed,
                tune_access=access,
            ),
            access.suite,
        )
        for family, key in access.batch
    )


def _tuning_batch_manifest(cases):
    return [
        {"key": asdict(case.inputs.key), "sha256": case.inputs.sha256} for case in cases
    ]


def _compute_tuning(access, cases):
    settings = access.settings
    summary = access.b1.summary()
    objective = PIDObjective(
        cases,
        ratio=access.ratio,
        epsilon=access.suite.epsilon.value,
        tune_access=access,
    )
    results = (
        settings.grid.tune(objective, settings.bounds, settings.M),
        settings.cem.tune(
            objective, settings.bounds, settings.M, seed=settings.tuning_seed
        ),
        settings.cem.tune_nominal(
            objective,
            settings.nominal,
            settings.bounds,
            settings.M,
            seed=settings.tuning_seed,
        ),
    )
    for result in results:
        summary.update(result.summary())
    return candidate_payload(results), summary


def _replay_tuning(access, manifest, artifacts):
    require_tune_access(access, purpose="replay")
    cases = _sample_tuning_batch(access)
    if _tuning_batch_manifest(cases) != manifest["tuning_batch"]:
        raise ProtocolError(
            "numerical replay does not match the frozen tune batch hashes"
        )
    candidates, summary = _compute_tuning(access, cases)
    if candidates != artifacts["candidates.csv"]:
        # Compare parsed rows only to report the first discrepancy. Equality requires
        # the canonical CSV bytes, including the exact round-trippable floats.
        expected = csv.DictReader(io.StringIO(candidates.decode(), newline=""))
        logged = csv.DictReader(
            io.StringIO(artifacts["candidates.csv"].decode(), newline="")
        )
        for actual_row, logged_row in zip(expected, logged, strict=True):
            differences = [
                field for field in actual_row if actual_row[field] != logged_row[field]
            ]
            if differences:
                raise ProtocolError(
                    f"numerical replay mismatch for {actual_row['tuner']} candidate "
                    f"{actual_row['candidate_index']}: {', '.join(differences)}"
                )
        raise ProtocolError("numerical replay candidate CSV is not canonical")
    if canonical_json(summary) + b"\n" != artifacts["summary.json"]:
        raise ProtocolError("numerical replay does not match the committed selections")


def _run_tuning(root, suite, control_config, authorization, metadata):
    access = require_tune_access(authorization.tune_access, purpose="evaluate")
    if (
        access.scope.root != root
        or access.scope.head != authorization.code_commit
        or access.scope.prereg_hash != authorization.protocol_hash
        or access.suite != suite
        or canonical_sha256(control_config) != access.controller_sha256
    ):
        raise ProtocolError("controller settings changed after tuning authorization")
    raw = control_config["tuning"]
    registry = git(root, "show", f"{authorization.code_commit}:{CITATION_REGISTER}")
    sources = verified_method_sources(
        control_config.get("sources", {}), tomllib.loads(registry.decode())
    )
    cases = _sample_tuning_batch(access)
    candidates, summary = _compute_tuning(access, cases)
    metadata.update(
        {
            "episode_inputs_sha256": canonical_sha256(
                [case.inputs.sha256 for case in cases]
            ),
            "tuning_batch": _tuning_batch_manifest(cases),
            "tuning_seed": access.settings.tuning_seed,
            "tuning_settings": raw,
            "tuning_settings_sha256": canonical_sha256(raw),
            "sources": sources,
            "citation_register_sha256": digest(registry),
            "frozen_config_sha256": dict(access.frozen_files),
            "evidence_status": "tune split · diagnostic · not evidence",
            "summary_settings": {},
            **{
                field: {name: item[field] for name, item in summary.items()}
                for field in ("gains", "budget_used", "episodes_used")
            },
        }
    )
    verify_tuning_payload(metadata, candidates, canonical_json(summary) + b"\n")
    return write_run(root, metadata, candidates, summary, tune_access=access)[0]


def evaluate(
    root: Path, suite_version: str, split: str, *, rerun=False, deviation=None
) -> Path:
    """Single evaluation entry point. Protected input generation follows authorization."""
    root = root.resolve()
    identifier(suite_version)
    if split not in ("dev", "tune", "test"):
        raise ConfigError("unknown split")
    if split != "test" and (rerun or deviation is not None):
        raise ConfigError("rerun and deviation apply only to test")
    paths = config_paths(suite_version)
    suite = load_suite(root / paths["suite"], root / paths["parameters"])
    if suite.version != suite_version:
        raise ConfigError("suite version must match its file name")
    authorization = authorize(root, suite, split, paths.values())
    experiment = tomllib.loads(
        (root / paths["experiments"]).read_text(encoding="utf-8")
    )
    control_config = tomllib.loads(
        (root / paths["controllers"]).read_text(encoding="utf-8")
    )
    params = load_tier1_config(root / paths["parameters"])
    blocks = load_blocks(experiment, suite, split)
    if split not in dict(suite.samples):
        raise ConfigError(f"{split} sample count is pending")
    metadata = {
        "suite_version": suite.version,
        "suite_seed": suite.suite_seed,
        "split": split,
        "split_id": suite.split_id(split),
        "suite_hash": suite.sha256,
        "test_split_identity": {
            "suite_seed": suite.suite_seed,
            "split_id": suite.test_split_id,
        },
        "config_hashes": {
            "parameters": params.sha256,
            "controllers": canonical_sha256(control_config),
            "experiments": canonical_sha256(experiment),
        },
        "protocol_lock": authorization.protocol_lock,
        "protocol_hash": authorization.protocol_hash,
        "gains_lock": authorization.gains_lock,
        "gains_hash": authorization.gains_hash,
        "blocks": [block.id for block in blocks],
        "u_init_rules": {f.scenario.id: f.scenario.u_init_rule for f in suite.families},
        "attempt_id": None,
    }
    if split == "tune":
        return _run_tuning(root, suite, control_config, authorization, metadata)

    controllers = _controllers(blocks, control_config, authorization, params["N"].value)
    bootstrap = experiment.get("bootstrap", {})
    resamples = nonnegative_int(
        bootstrap.get(f"{split}_resamples", 0), "bootstrap resamples"
    )
    seed = bootstrap.get(f"{split}_seed", 0)
    nonnegative_int(seed, "bootstrap seed")
    if any(block.contrasts for block in blocks) and (
        not resamples or f"{split}_seed" not in bootstrap
    ):
        raise ConfigError(
            "paired comparisons require a recorded bootstrap seed and positive resample count"
        )
    settings = {
        "resamples": resamples,
        "seed": seed,
        "contrasts": {block.id: block.contrasts for block in blocks},
    }

    attempt = (
        start_attempt(root, suite, authorization, rerun=rerun, deviation=deviation)
        if split == "test"
        else None
    )
    try:
        rows, inputs_hash = _evaluate(
            suite,
            split,
            blocks,
            controllers,
            test_access=attempt.test_access if attempt is not None else None,
        )
    finally:
        if attempt is not None:
            attempt.close_sampling()
    if attempt is not None:
        attempt.verify_inputs(inputs_hash)
    metadata.update(
        {
            "attempt_id": attempt.id if attempt is not None else None,
            "episode_inputs_sha256": inputs_hash,
            "budget_used": authorization.budget_used
            or dict.fromkeys(("B2", "C", "C_nom"), 0),
            "gains": {
                name: controller.config
                if isinstance(controller, PID)
                else {"Kp": controller.Kp}
                for name, controller in controllers.items()
            },
            "summary_settings": settings,
            "evidence_status": "dev split · illustrative · not evidence"
            if split == "dev"
            else split,
        }
    )
    output, manifest = write_run(
        root, metadata, episode_csv(rows), make_summary(rows, settings)
    )
    if attempt is not None:
        attempt.complete(manifest["run_id"], inputs_hash, manifest["payload_sha256"])
    return output
