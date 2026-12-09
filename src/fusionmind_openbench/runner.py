"""Run registered tuners under one set of rules and report practice diagnostics."""

import csv
import io
import json
import os
import random
import subprocess
import tempfile
from collections.abc import Sequence
from dataclasses import asdict, astuple, dataclass
from pathlib import Path

import numpy as np

from fusionmind.parameters import ConfigError, nonnegative_int
from fusionmind.stats import bound
from fusionmind.tuning.common import GainBounds, TuningResult

from . import LABEL
from .api import TunerPlugin
from .cases import PRACTICE_BOUNDS, PracticeObjective, practice_objective
from .registry import REGISTRY, Registry

KIND = "tuning diagnostics on practice cases"
NOTE = "Not a result of the project. Never present these numbers as one."
FILES = (
    "openbench-report.txt",
    "openbench-diagnostics.csv",
    "openbench-diagnostics.json",
)
COLUMNS = (
    "tuner",
    "budget_used",
    "episodes_used",
    "failed_candidates",
    "failed_episodes",
    "Kp",
    "Ki",
    "Kd",
    "practice_score",
)
HEADINGS = (
    "tuner",
    "candidates",
    "episodes",
    "failed candidates",
    "failed episodes",
    "Kp",
    "Ki",
    "Kd",
    "practice score",
)
CANDIDATE_NOTE = (
    "A candidate is one set of controller settings (Kp, Ki, Kd). It is run once "
    "on every practice case; one such run is an episode."
)
SCORE_NOTE = (
    "Practice score: integrated absolute tracking error, averaged over the "
    "practice cases; +inf when a case failed."
)


@dataclass(frozen=True)
class BenchReport:
    """What one run produced. Every form starts with the label.

    There is one row per tuner, in the order the tuners were named, and no
    ranking. `results` holds the project's full candidate log of each tuner.
    """

    seed: int
    budget: int
    bounds: GainBounds
    input_hashes: tuple[str, ...]
    results: tuple[TuningResult, ...]

    def rows(self) -> list[dict]:
        rows = []
        for result in self.results:
            gains = result.selected.gains
            failures = [record.result.failure_count for record in result.candidates]
            rows.append(
                {
                    "tuner": result.tuner,
                    "budget_used": result.budget_used,
                    "episodes_used": result.episodes_used,
                    "failed_candidates": sum(map(bool, failures)),
                    "failed_episodes": sum(failures),
                    "Kp": gains.Kp,
                    "Ki": gains.Ki,
                    "Kd": gains.Kd,
                    "practice_score": bound(result.selected.result.score),
                }
            )
        return rows

    def to_text(self) -> str:
        lower, upper = self.bounds.lower, self.bounds.upper
        table = [HEADINGS] + [
            tuple(_cell(row[column]) for column in COLUMNS) for row in self.rows()
        ]
        widths = [max(len(line[i]) for line in table) for i in range(len(HEADINGS))]
        shared = (
            f"Shared by every tuner: {len(self.input_hashes)} practice cases in one "
            f"fixed order, {self.budget} candidates, seed {self.seed}."
        )
        box = (
            f"Settings are searched inside Kp {lower.Kp:g} to {upper.Kp:g}, "
            f"Ki {lower.Ki:g} to {upper.Ki:g}, Kd {lower.Kd:g} to {upper.Kd:g}."
        )
        lines = [
            LABEL,
            f"{KIND.capitalize()}. {NOTE}",
            shared,
            box,
            CANDIDATE_NOTE,
            SCORE_NOTE,
            "Rows are in the order given.",
            "",
            *(
                "  ".join(
                    cell.ljust(width) for cell, width in zip(line, widths, strict=True)
                ).rstrip()
                for line in table
            ),
        ]
        return "\n".join(lines) + "\n"

    __str__ = to_text

    def to_csv(self) -> str:
        stream = io.StringIO(newline="")
        stream.write(LABEL + "\n")
        writer = csv.DictWriter(
            stream, fieldnames=(*COLUMNS, "kind", "label"), lineterminator="\n"
        )
        writer.writeheader()
        for row in self.rows():
            writer.writerow({**row, "kind": KIND, "label": LABEL})
        return stream.getvalue()

    def to_json(self) -> str:
        payload = {
            "label": LABEL,
            "kind": KIND,
            "note": NOTE,
            "seed": self.seed,
            "budget_candidates": self.budget,
            "practice_cases": len(self.input_hashes),
            "episode_inputs_sha256": list(self.input_hashes),
            "bounds": asdict(self.bounds),
            "tuners": [{**row, "kind": KIND} for row in self.rows()],
        }
        return json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"

    def write(self, out: Path | None = None) -> Path:
        """Write the three forms and return the folder.

        Without `out`, a new folder under the system temp directory is used.
        """
        folder = output_folder(out)
        forms = (self.to_text(), self.to_csv(), self.to_json())
        for name, text in zip(FILES, forms, strict=True):
            (folder / name).write_bytes(text.encode("utf-8"))
        return folder


def _cell(value) -> str:
    return f"{value:.6g}" if isinstance(value, float) else str(value)


def output_folder(out: Path | None) -> Path:
    """Create and return the folder to write to, or refuse an unsafe place."""
    if out is None:
        base = Path(tempfile.gettempdir()).resolve()
        refuse_unsafe(base / "fusionmind-openbench")
        return Path(tempfile.mkdtemp(prefix="fusionmind-openbench-", dir=base))
    folder = Path(out).resolve()
    refuse_unsafe(folder)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def refuse_unsafe(folder: Path) -> None:
    """Keep practice output out of results folders and out of tracked trees.

    Inside a repository a folder is accepted only when git ignores the files
    that would be written, so that the working tree stays clean. Nothing is
    created here.
    """
    files = b"".join(os.fsencode(folder / name) + b"\0" for name in FILES)
    for repository in (folder, *folder.parents):
        if not (repository / ".git").exists():
            continue
        inside = folder.relative_to(repository).parts
        if any(part.casefold() == "results" for part in inside):
            raise ConfigError(
                f"refusing to write inside a repository's results folder: {folder}"
            )
        try:
            # Read-only question to this repository: which of these paths does it
            # ignore? The ceiling keeps git from answering for an outer repository.
            ignored = subprocess.run(
                ["git", "-C", str(repository), "check-ignore", "--stdin", "-z"],
                input=files,
                capture_output=True,
                check=False,
                env={
                    **os.environ,
                    "GIT_OPTIONAL_LOCKS": "0",
                    "GIT_CEILING_DIRECTORIES": str(repository.parent),
                },
            ).stdout
        except OSError:
            ignored = b""
        if ignored.count(b"\0") != len(FILES):
            raise ConfigError(
                "refusing to write inside a repository unless git ignores "
                f"the folder: {folder}"
            )


def run_bench(
    tuners: Sequence[str],
    *,
    budget: int,
    seed: int,
    bounds: GainBounds = PRACTICE_BOUNDS,
    root: Path | None = None,
    registry: Registry = REGISTRY,
) -> BenchReport:
    """Run each named tuner on the shared practice objective, in the given order.

    Every tuner gets the same objective object (the same practice cases in the
    same order), the same bounds, the same number of candidates and the same seed.
    """
    names = (tuners,) if isinstance(tuners, str) else tuple(tuners)
    if not names or len(set(names)) != len(names):
        raise ConfigError("name at least one tuner, and each tuner once")
    if not nonnegative_int(budget, "candidate budget"):
        raise ConfigError("the candidate budget must be positive")
    nonnegative_int(seed, "seed")
    if not isinstance(bounds, GainBounds):
        raise ConfigError("bounds must be the project's GainBounds")
    plugins = [registry.create(name) for name in names]
    objective = practice_objective(root)
    results = tuple(
        _run_one(plugin, objective, bounds, budget, seed) for plugin in plugins
    )
    return BenchReport(seed, budget, bounds, objective.input_hashes, results)


def _run_one(
    tuner: TunerPlugin,
    objective: PracticeObjective,
    bounds: GainBounds,
    budget: int,
    seed: int,
) -> TuningResult:
    """Run one tuner, then check what it did against the bench rules."""
    name = tuner.name
    start = len(objective.log)
    before = _global_random_state()
    result = tuner.tune(objective, bounds, budget, seed)
    scored = objective.log[start:]
    if _global_random_state() != before:
        raise ConfigError(f"{name}: a tuner must not use global random state")
    if not isinstance(result, TuningResult) or result.tuner != name:
        raise ConfigError(
            f"{name}: tune must return the budget object's result "
            "under the tuner's own name"
        )
    logged = [(record.gains, record.result) for record in result.candidates]
    if (
        len(scored) != budget
        or len(logged) != budget
        or any(
            ours[0] != theirs[0] or ours[1] is not theirs[1]
            for ours, theirs in zip(scored, logged, strict=True)
        )
    ):
        raise ConfigError(
            f"{name}: every candidate must go through the budget object, "
            f"exactly {budget} times"
        )
    limits = tuple(zip(astuple(bounds.lower), astuple(bounds.upper), strict=True))
    if any(
        not low <= value <= high
        for record in result.candidates
        for value, (low, high) in zip(astuple(record.gains), limits, strict=True)
    ):
        raise ConfigError(f"{name}: a candidate lies outside the bounds")
    if result.selected is not min(result.candidates, key=lambda record: record.rank):
        raise ConfigError(f"{name}: the selection must come from the budget object")
    return result


def _global_random_state() -> tuple:
    kind, keys, *rest = np.random.get_state()
    return random.getstate(), kind, keys.tobytes(), *rest
