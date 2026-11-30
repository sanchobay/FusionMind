"""Resolved settings, publication payloads, and offline checks for ADR-006 A10."""

import csv
import io
import re
from dataclasses import dataclass
from math import inf, isfinite

from ..config import canonical_json, canonical_sha256
from ..parameters import ConfigError, nonnegative_int
from ..stats import bound
from .cem import CEM
from .common import CandidateRecord, CandidateResult, GainBounds, Gains
from .grid import GridSearch
from .nominal import NominalPlant, NominalResult, nominal_gains

TUNERS = ("B2", "C", "C_nom")
CONTROLLERS = (*TUNERS, "B1")
CITATION_REGISTER = "docs/citations.toml"
CANDIDATE_FIELDS = (
    "tuner",
    "candidate_index",
    "iteration",
    "Kp",
    "Ki",
    "Kd",
    "J",
    "episodes_used",
    "failure_count",
    "first_failure",
)


@dataclass(frozen=True)
class TuningSettings:
    M: int
    n_T: int
    tuning_seed: int
    bounds: GainBounds
    nominal: NominalPlant
    grid: GridSearch
    cem: CEM

    @classmethod
    def read(cls, settings: dict) -> "TuningSettings":
        if not isinstance(settings, dict) or settings.keys() != {
            "M",
            "n_T",
            "tuning_seed",
            "bounds",
            "nominal",
            "grid",
            "cem",
            "batch",
        }:
            raise ConfigError(
                "tuning settings must declare M, n_T, tuning_seed, bounds, nominal, grid, cem and batch"
            )
        m = nonnegative_int(settings["M"], "candidate budget M")
        n = nonnegative_int(settings["n_T"], "batch size n_T")
        batch = settings["batch"]
        if n == 0 or not isinstance(batch, list) or len(batch) != n:
            raise ConfigError("n_T must equal the nonempty ordered batch size")
        keys = set()
        for row in batch:
            if not isinstance(row, dict) or row.keys() != {
                "scenario_index",
                "sample_index",
            }:
                raise ConfigError(
                    "each tuning batch entry requires scenario_index and sample_index"
                )
            keys.add(
                tuple(
                    nonnegative_int(row[field], field)
                    for field in ("scenario_index", "sample_index")
                )
            )
        if len(keys) != n:
            raise ConfigError("tuning batch keys must be unique")
        if not isinstance(settings["bounds"], dict) or settings["bounds"].keys() != {
            "lower",
            "upper",
        }:
            raise ConfigError("tuning bounds must have lower and upper tables")
        try:
            grid = GridSearch(**settings["grid"])
            bounds = GainBounds(
                Gains(**settings["bounds"]["lower"]),
                Gains(**settings["bounds"]["upper"]),
            )
            cem = CEM(**settings["cem"])
            nominal = NominalPlant(**settings["nominal"])
        except TypeError as exc:
            raise ConfigError(f"invalid tuning settings: {exc}") from exc
        # Preflight resolutions and nominal validity before generating protected inputs.
        grid.candidates(bounds, m)
        if not m or m % cem.population_size:
            raise ConfigError(
                "candidate budget M must be divisible by CEM population size"
            )
        seed = nonnegative_int(settings["tuning_seed"], "tuning_seed")
        return cls(m, n, seed, bounds, nominal, grid, cem)


def verified_method_sources(settings, register) -> dict:
    source_ids = {"B1": NominalResult.source_id, "C": CEM.source_id}
    by_id = {source["id"]: source for source in register["sources"]}
    if register.get("schema_version") != 1 or len(by_id) != len(register["sources"]):
        raise ConfigError("invalid citation register")
    result = {}
    for method, source_id in source_ids.items():
        source = by_id.get(source_id, {})
        if (
            settings.get(method, {}).get("source_id") != source_id
            or source.get("status") != "verified"
            or not source.get("verified_by")
            or not source.get("verified_on")
            or not source.get("claims")
            or any(
                claim.get("status") != "verified" or not claim.get("locator")
                for claim in source["claims"]
            )
        ):
            raise ConfigError(
                f"tuning requires verified source {source_id} for {method}"
            )
        result[method] = {
            key: source[key] for key in ("id", "verified_by", "verified_on")
        }
    if settings["C"].get("sampling_assumption_tag") != "S":
        raise ConfigError("CEM Gaussian sampling must carry the [S] assumption tag")
    result["C"]["sampling_assumption"] = CEM.sampling_assumption
    result["C_nom"] = result["C"].copy()
    return result


def candidate_payload(results) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(CANDIDATE_FIELDS)
    for result in results:
        for record in result.candidates:
            gains, evaluation = record.gains, record.result
            writer.writerow(
                (
                    result.tuner,
                    record.candidate_index,
                    record.iteration,
                    gains.Kp,
                    gains.Ki,
                    gains.Kd,
                    bound(evaluation.score),
                    evaluation.episodes_used,
                    evaluation.failure_count,
                    evaluation.first_failure,
                )
            )
    return stream.getvalue().encode()


def verify_tuning_payload(
    manifest,
    candidate_csv,
    summary_json,
    *,
    source_settings=None,
    check_logged_draws=False,
) -> dict:
    """Check internal consistency. Logged scores are untrusted until numerical replay."""
    raw = manifest["tuning_settings"]
    settings = TuningSettings.read(raw)
    if (
        manifest["tuning_settings_sha256"] != canonical_sha256(raw)
        or type(manifest["tuning_seed"]) is not int
        or manifest["tuning_seed"] != settings.tuning_seed
        or (
            source_settings is not None
            and canonical_json(raw) != canonical_json(source_settings)
        )
    ):
        raise ConfigError(
            "tuning settings or seed do not match their frozen provenance"
        )
    expected_keys = [
        {
            "suite_version": manifest["suite_version"],
            "split_id": manifest["split_id"],
            **item,
        }
        for item in raw["batch"]
    ]
    ordered = manifest["tuning_batch"]
    if (
        [item["key"] for item in ordered] != expected_keys
        or any(not re.fullmatch(r"[0-9a-f]{64}", item["sha256"]) for item in ordered)
        or canonical_sha256([item["sha256"] for item in ordered])
        != manifest["episode_inputs_sha256"]
    ):
        raise ConfigError(
            "tuning batch keys or hashes do not match the ordered frozen batch"
        )
    reader = csv.DictReader(io.StringIO(candidate_csv.decode(), newline=""))
    if tuple(reader.fieldnames or ()) != CANDIDATE_FIELDS:
        raise ConfigError("invalid candidate log columns")
    rows = list(reader)
    if len(rows) != len(TUNERS) * settings.M:
        raise ConfigError(
            "candidate log does not contain exactly M candidates per tuner"
        )
    expected = nominal_gains(settings.nominal, dt=1).summary()
    grid = tuple(settings.grid.candidates(settings.bounds, settings.M))
    for i, name in enumerate(TUNERS):
        records = []
        for index, row in enumerate(rows[i * settings.M : (i + 1) * settings.M]):
            expected_iteration = (
                "" if name == "B2" else str(index // settings.cem.population_size)
            )
            if (row["tuner"], row["candidate_index"], row["iteration"]) != (
                name,
                str(index),
                expected_iteration,
            ):
                raise ConfigError(
                    "candidate log does not match the tuner and iteration order"
                )
            if row["episodes_used"] != str(settings.n_T):
                raise ConfigError("candidate episode count does not equal n_T")
            failure_count = int(row["failure_count"])
            score = float(row["J"])
            invalid_score = (
                row["J"] != "+inf" or not row["first_failure"]
                if failure_count
                else not isfinite(score) or score < 0 or bool(row["first_failure"])
            )
            if not 0 <= failure_count <= settings.n_T or invalid_score:
                raise ConfigError("candidate failure accounting is invalid")
            gains = Gains(*(float(row[field]) for field in ("Kp", "Ki", "Kd")))
            if name == "B2" and gains != grid[index]:
                raise ConfigError("logged B2 candidate does not match the frozen grid")
            for field in ("Kp", "Ki", "Kd"):
                if (
                    not getattr(settings.bounds.lower, field)
                    <= getattr(gains, field)
                    <= getattr(settings.bounds.upper, field)
                ):
                    raise ConfigError(
                        "logged candidate lies outside frozen gain bounds"
                    )
            records.append(
                CandidateRecord(
                    index,
                    gains,
                    CandidateResult(
                        score, settings.n_T, failure_count, row["first_failure"] or None
                    ),
                    int(expected_iteration) if expected_iteration else None,
                )
            )
        if check_logged_draws and name != "B2":
            settings.cem.verify_draw_order(
                settings.bounds, settings.tuning_seed, records
            )
        score, gains = min(record.rank for record in records)
        expected[name] = {
            "gains": {"Kp": gains.Kp, "Ki": gains.Ki, "Kd": gains.Kd},
            "J": bound(score),
            "selection_is_finite": score != inf,
            "budget_used": settings.M,
            "episodes_used": settings.M * settings.n_T,
        }
    for field in ("budget_used", "episodes_used", "gains"):
        if canonical_json(manifest[field]) != canonical_json(
            {name: entry[field] for name, entry in expected.items()}
        ):
            raise ConfigError(
                f"manifest {field} does not match the actual tuning budget or selections"
            )
    if canonical_json(expected) + b"\n" != summary_json:
        raise ConfigError(
            "tuning summary does not match the candidate log and B1 calculation"
        )
    return expected
