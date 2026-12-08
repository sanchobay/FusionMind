"""Template plug-in: a seeded uniform random search inside the bounds.

Copy this file, change the class name and `name`, and replace the body of the
loop with your own way of choosing the next candidate. Run your copy with
`python -m fusionmind_openbench --plugin your_file.py --tuner your_name ...`.
"""

import numpy as np

from fusionmind.parameters import nonnegative_int
from fusionmind_openbench.api import (
    CandidateBudget,
    GainBounds,
    Gains,
    Objective,
    TuningResult,
)
from fusionmind_openbench.registry import register


@register
class RandomSearch:
    """Draw every candidate uniformly at random inside the bounds."""

    name = "random_search"

    def tune(
        self,
        objective: Objective,
        bounds: GainBounds,
        budget_candidates: int,
        seed: int | None,
    ) -> TuningResult:
        # Your own random generator, built from the seed. Never use global
        # random state: the same seed must always give the same answer.
        rng = np.random.default_rng(nonnegative_int(seed, "seed"))
        # The budget object counts every candidate and refuses one too many.
        budget = CandidateBudget(self.name, objective, budget_candidates)
        lower = [bounds.lower.Kp, bounds.lower.Ki, bounds.lower.Kd]
        upper = [bounds.upper.Kp, bounds.upper.Ki, bounds.upper.Kd]
        for _ in range(budget_candidates):
            # Propose one candidate inside the bounds ...
            Kp, Ki, Kd = map(float, rng.uniform(lower, upper))
            # ... and send it through the budget. The call returns a record whose
            # `result.score` is the score of the candidate (+inf when a practice
            # case failed). A method that adapts would use it to choose the next.
            budget.evaluate(Gains(Kp, Ki, Kd))
        # The budget object selects the candidate with the lowest score and
        # breaks ties by the smallest settings. Return its result unchanged.
        return budget.finish()
