"""The shared practice objective: the project's own objective on its practice cases.

Only the practice (dev) split can be reached from here. The cases come from the
project's public sampler, which refuses every other split, and the project's
objective then refuses any other key a second time. Practice keys always carry
split id 0, so no configuration can make this path produce the cases that are
held back for the planned final comparison.
"""

from collections.abc import Sequence
from pathlib import Path

from fusionmind.parameters import ConfigError
from fusionmind.scenarios.base import sample_episode
from fusionmind.scenarios.suite import load_suite
from fusionmind.tuning.common import (
    CandidateResult,
    EpisodeRunner,
    GainBounds,
    Gains,
    ObjectiveEpisode,
    PIDObjective,
)

SUITE_FILE = "configs/suites/tier1-v1.toml"
PARAMETER_FILE = "configs/parameters/tier1.toml"

# Illustrative search box, the one the repository's own practice tests use. The
# bounds of the planned comparison are not fixed yet and are declared elsewhere.
PRACTICE_BOUNDS = GainBounds(Gains(0.25, 0.0, 0.0), Gains(0.75, 0.25, 0.5))


class PracticeObjective(PIDObjective):
    """The one objective object of a run. It logs every score it hands out.

    The score itself is computed by the project's objective, unchanged.
    """

    def __init__(
        self, episodes: Sequence[ObjectiveEpisode], *, ratio: int, epsilon: float
    ) -> None:
        episodes = tuple(episodes)
        # No protected capability is passed on, so the project's objective accepts
        # practice keys only and raises on anything else.
        super().__init__(episodes, ratio=ratio, epsilon=epsilon)
        self.input_hashes = tuple(case.inputs.sha256 for case in episodes)
        self.log: list[tuple[Gains, CandidateResult]] = []

    def __call__(
        self, gains: Gains, *, runner: EpisodeRunner | None = None
    ) -> CandidateResult:
        if runner is None:
            raise ConfigError(
                "every candidate must go through the budget object: "
                "call CandidateBudget.evaluate, not the objective"
            )
        result = super().__call__(gains, runner=runner)
        self.log.append((gains, result))
        return result


def practice_objective(root: Path | None = None) -> PracticeObjective:
    """Every practice case of the suite, in suite order, as one shared objective.

    `root` is the repository that holds `configs/`. By default it is the
    checkout this package was imported from.
    """
    root = Path(__file__).resolve().parents[2] if root is None else Path(root)
    if not (root / SUITE_FILE).is_file():
        raise ConfigError(
            f"cannot find the practice cases under {root}: "
            "use the package from a checkout of the repository"
        )
    suite = load_suite(root / SUITE_FILE, root / PARAMETER_FILE)
    episodes = [
        ObjectiveEpisode(
            sample_episode(family.scenario, key, suite_seed=suite.suite_seed), suite
        )
        for family in suite.families
        for key in suite.keys("dev", family)
    ]
    ratio = suite.families[0].scenario.parameters["N"].value
    return PracticeObjective(episodes, ratio=ratio, epsilon=suite.epsilon.value)
