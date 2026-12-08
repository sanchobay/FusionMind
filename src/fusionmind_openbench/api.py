"""The plug-in contract: the project's existing tuner interface, written as a protocol.

Nothing here is a new rule. The names below are the project's own objects, imported
unchanged, so that a plug-in needs one import line.
"""

from typing import Protocol, runtime_checkable

from fusionmind.tuning.common import (
    CandidateBudget,
    GainBounds,
    Gains,
    Objective,
    TuningResult,
)

__all__ = [
    "CandidateBudget",
    "GainBounds",
    "Gains",
    "Objective",
    "TunerPlugin",
    "TuningResult",
]


@runtime_checkable
class TunerPlugin(Protocol):
    """A tuner that the open bench can run: a `name` and one `tune` call.

    The call and the returned type are those of the project's grid search and
    cross-entropy search. A plug-in must keep these rules:

    - Same seed, same answer. Build your own random generator from `seed`
      (`numpy.random.default_rng(seed)`) and never use global random state.
    - Every candidate goes through the budget object: create
      `budget = CandidateBudget(self.name, objective, budget_candidates)`, call
      `budget.evaluate(Gains(Kp, Ki, Kd))` once per candidate, and
      `return budget.finish()`. Use exactly `budget_candidates` candidates.
    - Every candidate stays inside `bounds`, both ends included.
    - No files, no network, and no case data other than what the objective
      gives back through `budget.evaluate`: the score of the candidate, which
      is `+inf` when a practice case failed.

    After each run the bench checks the budget, the bounds, the candidate log,
    the selection rule and global random state. It cannot check everything: a
    plug-in is ordinary Python code that runs in your own process.
    """

    name: str

    def tune(
        self,
        objective: Objective,
        bounds: GainBounds,
        budget_candidates: int,
        seed: int | None,
    ) -> TuningResult: ...
