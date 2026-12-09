"""Simulation wrapper, Break-the-controller what-if, demo tuning (dev split only)."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from dashboard.backend import episodes as E
from dashboard.backend import tuning, whatif
from dashboard.backend.claims import LEGACY

LEG = E.ControllerSpec(LEGACY, "legacy")
PID = E.ControllerSpec("pid", "pid", tuning.SETTINGS.start)


def test_eight_dev_episodes_two_families():
    eps = E.dev_episodes()
    assert len(eps) == 8
    assert {e.family_id for e in eps} == {"step", "pulse"}
    assert all(e.inputs.key.split_id == 0 for e in eps)
    assert eps[0].label == "step · dev sample A"


def test_require_dev_refuses_other_splits():
    ep = E.episode("step", 0)
    other = dataclasses.replace(
        ep.inputs, key=dataclasses.replace(ep.inputs.key, split_id=2)
    )
    with pytest.raises(E.DevOnlyError):
        E.require_dev(other)


def test_same_inputs_for_both_controllers_and_deterministic():
    a, b = E.run(LEG, "step", 0), E.run(PID, "step", 0)
    assert a.inputs_sha256 == b.inputs_sha256
    again = E.run_inputs(
        PID, E.episode("step", 0).inputs, window=(5, 48), epsilon=1e-6, ratio=10
    )
    assert again.metrics == b.metrics


def test_spec_validation():
    with pytest.raises(ValueError):
        E.ControllerSpec("x", "pid")
    with pytest.raises(ValueError):
        E.ControllerSpec("x", "legacy", (1.0, 0.0, 0.0))


def test_identity_whatif_matches_plain_run():
    ep = E.episode("step", 0)
    _inputs, window, (run,) = whatif.run_whatif((PID,), ep, whatif.WhatIf())
    assert window == ep.window
    assert run.metrics.iae == pytest.approx(E.run(PID, "step", 0).metrics.iae)


def test_push_changes_result_and_hash():
    ep = E.episode("step", 0)
    change = whatif.WhatIf(pulse_level=0.8, gain_factor=1.5, extra_delay=2)
    _, _, (run,) = whatif.run_whatif((PID,), ep, change)
    base = E.run(PID, "step", 0)
    assert run.inputs_sha256 != base.inputs_sha256
    assert run.metrics.iae != pytest.approx(base.metrics.iae)


def test_actuator_limit_applies():
    ep = E.episode("step", 0)
    _, _, (run,) = whatif.run_whatif((PID,), ep, whatif.WhatIf(u_max=2.5))
    assert np.max(run.trace.u_applied) <= 2.5 + 1e-12


@pytest.mark.parametrize(
    "bad",
    [
        {"gain_factor": 3},
        {"extra_delay": 9},
        {"u_max": 1.0},
        {"pulse_level": 2},
        {"noise_factor": -1},
        {"pulse_length": 0},
    ],
)
def test_whatif_bounds(bad):
    with pytest.raises(ValueError):
        whatif.WhatIf(**bad)


def test_demo_tuning_equal_budget_and_deterministic():
    demo = tuning.run_demo_tuning()
    s = tuning.SETTINGS
    assert len(demo.grid.candidates) == len(demo.cem.candidates) == s.budget
    tuning.run_demo_tuning.cache_clear()
    again = tuning.run_demo_tuning()
    assert tuning.gains_tuple(again.cem) == tuning.gains_tuple(demo.cem)
    best = tuning.best_so_far(demo.grid)
    assert (
        best == sorted(best, reverse=True)
        and best[-1] == demo.grid.selected.result.score
    )
    assert tuning.mean_iae(tuning.gains_tuple(demo.grid)) == pytest.approx(best[-1])
