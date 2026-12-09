"""Exploratory models: hand-written synthetic cases and dev inputs only."""

import inspect
from dataclasses import replace
from math import inf, tanh

import numpy as np
import pytest
import test_preliminary_tuning as tuning_fixtures
import test_simulation as simulation_fixtures

from fusionmind.controllers.pid import PID
from fusionmind.parameters import ConfigError
from fusionmind.plants.base import PlantState
from fusionmind.plants.surrogate import SurrogatePlant
from fusionmind.scenarios.base import sample_episode
from fusionmind.sim.runner import run_episode
from fusionmind_exploratory.plants import (
    SecondOrderPlant,
    SecondOrderState,
    SoftLimitPlant,
)

F0 = simulation_fixtures.F0
FIXED_PID = simulation_fixtures.FIXED_PID
OpenLoop = simulation_fixtures.OpenLoop
episode = simulation_fixtures.episode
dev_suite = tuning_fixtures.dev_suite


def dev_inputs(suite, family_id):
    family = next(f for f in suite.families if f.scenario.id == family_id)
    return [
        sample_episode(family.scenario, key, suite_seed=suite.suite_seed)
        for key in suite.keys("dev", family)
    ]


@pytest.mark.parametrize("delay", [0, 2])
def test_beta_one_repeats_the_one_equation_model_one_step_later(delay):
    rng = np.random.default_rng(5)
    commands = rng.uniform(-3, 3, 40)
    p = replace(F0, K=1.7, d=delay)
    inputs = episode(commands, p=p, w=rng.normal(0, 0.2, 40), x0=0.5, u_init=0.25)
    one = run_episode(inputs, OpenLoop(), dt=1)
    two = run_episode(inputs, OpenLoop(), dt=1, plant=SecondOrderPlant(1.0))
    for name in ("u_cmd", "u_applied", "u_eff", "sat", "w", "v"):
        np.testing.assert_array_equal(getattr(two, name), getattr(one, name))
    assert two.y_true[0] == inputs.x0
    # x2 + 1.0 * (x1 - x2) can round by one unit in the last place, hence a tolerance.
    np.testing.assert_allclose(two.y_true[1:], one.y_true[:-1], rtol=0, atol=1e-12)
    assert two.x_final == pytest.approx(one.y_true[-1], rel=0, abs=1e-12)

    # The lag that receives the command is the core recurrence itself, bit for bit.
    core, model = SurrogatePlant(), SecondOrderPlant(1.0)
    state, pair = core.initial_state(p, 0.5), model.initial_state(p, 0.5)
    assert pair == SecondOrderState(0.5, 0.5)
    for command, disturbance in zip(one.u_eff, one.w, strict=True):
        previous = state.x
        state = core.step(state, float(command), float(disturbance), p, 1)
        pair = model.step(pair, float(command), float(disturbance), p, 1)
        assert pair.x1 == state.x
        assert pair.x2 == pytest.approx(previous, rel=0, abs=1e-12)
        assert model.output(pair) == pair.x2


@pytest.mark.parametrize("gain", [0.5, 2])
@pytest.mark.parametrize("beta", [0.3, 1.0])
def test_steady_state_equals_gain_times_a_constant_input(gain, beta):
    inputs = episode(np.full(200, 2.0), p=replace(F0, K=gain), x0=0)
    trace = run_episode(inputs, OpenLoop(), dt=1, plant=SecondOrderPlant(beta))
    assert not trace.sat.any()
    assert trace.y_true[-1] == pytest.approx(gain * 2, abs=1e-9, rel=0)
    assert trace.x_final == pytest.approx(gain * 2, abs=1e-9, rel=0)


@pytest.mark.parametrize("delay", [0, 1, 3])
def test_first_effect_of_a_command_change_comes_one_step_later(delay):
    k0 = 5
    r = np.repeat([1.0, 3.0], [k0, 10])
    inputs = episode(r, p=replace(F0, d=delay))
    one = run_episode(inputs, OpenLoop(), dt=1)
    two = run_episode(inputs, OpenLoop(), dt=1, plant=SecondOrderPlant(0.4))
    assert not two.sat.any() and k0 > delay
    assert np.flatnonzero(two.u_eff != 1.0)[0] == k0 + delay
    # The core's delay test T-MOD-05 for the one-equation model, then one step more.
    assert np.flatnonzero(one.y_true != 1.0)[0] == k0 + delay + 1
    assert np.flatnonzero(two.y_true != 1.0)[0] == k0 + delay + 2


@pytest.mark.parametrize("delay", [0, 3])
def test_second_order_model_starts_at_rest_under_the_equilibrium_command(delay):
    p = replace(F0, K=2, d=delay)
    trace = run_episode(
        episode(np.full(20, 2.0), p=p),
        PID(FIXED_PID),
        dt=1,
        plant=SecondOrderPlant(0.3),
    )
    assert not trace.sat.any()
    np.testing.assert_array_equal(trace.y_true, 2.0)
    assert trace.x_final == 2.0


def test_closed_loop_beta_one_matches_one_more_step_of_delay_on_dev_steps(dev_suite):
    # Without a disturbance, a pure one-step lag at the output is one more step of
    # transport delay. The dev step family has no disturbance.
    for inputs in dev_inputs(dev_suite, "step"):
        assert not inputs.disturbance.any()
        p = inputs.plant_params
        delayed = replace(inputs, plant_params=replace(p, d=p.d + 1))
        one = run_episode(delayed, PID(FIXED_PID), dt=inputs.dt)
        two = run_episode(
            inputs, PID(FIXED_PID), dt=inputs.dt, plant=SecondOrderPlant(1.0)
        )
        for name in ("y_true", "y_meas", "u_cmd", "u_applied"):
            np.testing.assert_allclose(
                getattr(two, name), getattr(one, name), rtol=0, atol=1e-9
            )


@pytest.mark.parametrize("family", ["step", "pulse"])
def test_harder_models_run_in_the_core_runner_on_dev_inputs(dev_suite, family):
    for inputs in dev_inputs(dev_suite, family):
        base = run_episode(inputs, PID(FIXED_PID), dt=inputs.dt)
        for plant in (SecondOrderPlant(0.3), SoftLimitPlant(8.0)):
            trace = run_episode(inputs, PID(FIXED_PID), dt=inputs.dt, plant=plant)
            assert trace.episode_inputs_sha256 == inputs.sha256
            np.testing.assert_array_equal(trace.w, inputs.disturbance)
            np.testing.assert_array_equal(trace.v, inputs.meas_noise)
            np.testing.assert_array_equal(trace.r, base.r)
            assert np.isfinite(trace.y_true).all() and np.isfinite(trace.u_cmd).all()
            assert np.isfinite(trace.x_final)
            assert (trace.y_true != base.y_true).any()


def test_soft_limit_tends_to_the_linear_model_for_a_large_scale(dev_suite):
    for inputs in dev_inputs(dev_suite, "step") + dev_inputs(dev_suite, "pulse"):
        linear = run_episode(inputs, PID(FIXED_PID), dt=inputs.dt)
        errors = []
        for scale in (8.0, 80.0, 1e9):
            soft = run_episode(
                inputs, PID(FIXED_PID), dt=inputs.dt, plant=SoftLimitPlant(scale)
            )
            errors.append(np.abs(soft.y_true - linear.y_true).max())
        assert errors[0] > errors[1] > errors[2]
        assert errors[2] < 1e-9


def test_soft_limit_steady_state_and_start():
    gain, scale = 1.5, 4.0
    inputs = episode(np.full(200, 6.0), p=replace(F0, K=gain), x0=0)
    trace = run_episode(inputs, OpenLoop(), dt=1, plant=SoftLimitPlant(scale))
    limited = scale * tanh(6.0 / scale)
    assert limited < scale < 6.0
    assert trace.x_final == pytest.approx(gain * limited, abs=1e-9, rel=0)
    # The command that holds the linear model at rest does not hold this model at rest.
    rest = episode(np.full(5, 2.0))
    assert run_episode(rest, OpenLoop(), dt=1).y_true[1] == 2.0
    moved = run_episode(rest, OpenLoop(), dt=1, plant=SoftLimitPlant(8.0))
    assert moved.y_true[1] == 2.0 + F0.alpha * (8.0 * tanh(0.25) - 2.0) < 2.0


@pytest.mark.parametrize(
    "beta", [0, -0.1, 1.0000001, 2, float("nan"), inf, True, "0.5", None]
)
def test_invalid_beta_is_refused(beta):
    with pytest.raises(ConfigError):
        SecondOrderPlant(beta)


@pytest.mark.parametrize("scale", [0, -1, float("nan"), inf, True, "8", None])
def test_invalid_soft_limit_scale_is_refused(scale):
    with pytest.raises(ConfigError):
        SoftLimitPlant(scale)


def test_valid_settings_are_stored_as_floats():
    assert SecondOrderPlant(1).beta == 1.0 and SecondOrderPlant(1e-9).beta == 1e-9
    assert type(SecondOrderPlant(1).beta) is float
    assert type(SoftLimitPlant(8).scale) is float


@pytest.mark.parametrize("plant", [SecondOrderPlant(0.3), SoftLimitPlant(8.0)])
def test_harder_models_refuse_another_time_step_and_state_bounds(plant):
    inputs = replace(episode([0]), dt=0.5)
    with pytest.raises(ConfigError, match="require dt = 1"):
        run_episode(inputs, OpenLoop(), dt=0.5, plant=plant)
    bounded = episode([0], p=replace(F0, state_bounds=(0, 100)))
    with pytest.raises(ConfigError, match="state bounds"):
        run_episode(bounded, OpenLoop(), dt=1, plant=plant)


def test_harder_models_follow_the_core_plant_interface():
    for name in ("initial_state", "step", "output"):
        expected = list(inspect.signature(getattr(SurrogatePlant, name)).parameters)
        for plant in (SecondOrderPlant, SoftLimitPlant):
            assert list(inspect.signature(getattr(plant, name)).parameters) == expected
    assert isinstance(SoftLimitPlant(8.0).initial_state(F0, 1.5), PlantState)
