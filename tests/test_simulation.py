"""M2 model and controller contracts. All numeric fixtures are synthetic."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

from fusionmind.controllers.legacy_ffp import LegacyFFP
from fusionmind.controllers.pid import PID, PIDConfig
from fusionmind.model import simulate
from fusionmind.parameters import ConfigError
from fusionmind.plants.base import PlantParams
from fusionmind.plants.surrogate import SurrogatePlant, advance_state
from fusionmind.sim.inputs import DEV_SPLIT_ID, EpisodeInputs, EpisodeKey
from fusionmind.sim.runner import run_episode

F0 = PlantParams(alpha=0.2, K=1.0, d=0, u_min=-100.0, u_max=100.0)
KEY = EpisodeKey("synthetic", DEV_SPLIT_ID, 0, 0)
STABLE_PI = PIDConfig(Kp=0.5, Ki=0.08, Kd=0, N=10)
FIXED_PID = PIDConfig(Kp=0.6, Ki=0.07, Kd=0.15, N=10)


def episode(r, *, p=F0, w=None, v=None, x0=None, u_init=None):
    if x0 is None:
        x0 = float(r[0])
    if u_init is None:
        u_init = x0 / p.K
    return EpisodeInputs(
        KEY,
        p,
        r,
        np.zeros(len(r)) if w is None else w,
        np.zeros(len(r)) if v is None else v,
        x0,
        u_init,
        dt=1,
    )


class OpenLoop(LegacyFFP):
    def __init__(self):
        super().__init__(Kp=0)

    def act(self, k, r, y_meas):
        return r


@pytest.fixture(scope="module")
def golden():
    path = Path(__file__).with_name("data") / "legacy_v01_golden.npz"
    digest = "d36397e77b27bd590ae56d707cb38cfc254bbf4ac314c0abfc4f8dd14c4d8b72"
    assert sha256(path.read_bytes()).hexdigest() == digest
    with np.load(path, allow_pickle=False) as stored:
        assert stored["targets"].tolist() == list(range(0, 101, 5))
        assert stored["disturbances"].tolist() == [False, True]
        yield stored


@pytest.mark.parametrize("target", range(0, 101, 5))
@pytest.mark.parametrize("disturbance", [False, True])
def test_t_mod_01_legacy_golden(golden, target, disturbance):
    output = simulate(target, disturbance)
    assert list(output.columns) == [
        "step",
        "target",
        "response",
        "command",
        "disturbance",
    ]
    for name in output.columns:
        expected = golden[name][target // 5, int(disturbance)]
        np.testing.assert_allclose(output[name], expected, rtol=0, atol=1e-12)


@pytest.mark.parametrize("steps", [1, 8, 9, 30, 31, 44, 45, 2000])
def test_legacy_horizon_boundaries(steps):
    output = simulate(73.5, True, steps)
    assert output["step"].tolist() == list(range(steps))
    assert output["target"].tolist() == [20.0] * min(steps, 8) + [73.5] * max(
        steps - 8, 0
    )
    assert output["disturbance"].tolist() == [
        -1.7 if 30 <= step < 44 else 0.0 for step in range(steps)
    ]


def test_t_mod_02_closed_loop_pole():
    kp = 0.5
    pole = 1 - F0.alpha * (1 + kp)
    assert abs(pole) < 1
    trace = run_episode(episode(np.ones(20), x0=0), LegacyFFP(kp), dt=1)
    assert not trace.sat.any()
    e = trace.r[0] - np.append(trace.y_true, trace.x_final)
    relevant = np.abs(e[:-1]) > 1e-12
    assert relevant.any()
    np.testing.assert_allclose(
        e[1:][relevant] / e[:-1][relevant], pole, rtol=0, atol=1e-9
    )


def test_t_mod_03_disturbance_offset():
    n, r, w, kp = 100, 1.0, -0.125, 0.5
    assert abs(1 - F0.alpha * (1 + kp)) ** n < 1e-9
    trace = run_episode(episode(np.full(n, r), w=np.full(n, w)), LegacyFFP(kp), dt=1)
    assert not trace.sat.any()
    assert trace.x_final - r == pytest.approx(
        w / (F0.alpha * (1 + kp)), abs=1e-6, rel=0
    )


@pytest.mark.parametrize(
    "controller", [LegacyFFP(0.5), PID(FIXED_PID)], ids=["ffp", "pid"]
)
def test_t_mod_04_disturbance_onset(controller):
    n, onset = 24, 5
    inputs = episode(np.ones(n))
    pulse = np.zeros(n)
    pulse[onset:] = -0.25
    baseline = run_episode(inputs, controller, dt=1)
    perturbed = run_episode(replace(inputs, disturbance=pulse), controller, dt=1)
    assert not baseline.sat.any() and not perturbed.sat.any()
    for name in ("r", "y_true", "v", "y_meas", "u_cmd", "u_applied", "u_eff", "sat"):
        np.testing.assert_array_equal(
            getattr(baseline, name)[: onset + 1], getattr(perturbed, name)[: onset + 1]
        )
    np.testing.assert_array_equal(perturbed.w != baseline.w, np.arange(n) >= onset)
    for name in ("y_true", "u_cmd"):
        assert (
            np.flatnonzero(getattr(perturbed, name) != getattr(baseline, name))[0]
            == onset + 1
        )


@pytest.mark.parametrize("delay", [0, 1, 3])
def test_t_mod_05_delay_timing(delay):
    k0 = 5
    r = np.repeat([1.0, 3.0], [k0, 10])
    trace = run_episode(episode(r, p=replace(F0, d=delay)), OpenLoop(), dt=1)
    assert not trace.sat.any()
    assert k0 > delay
    assert np.flatnonzero(trace.u_eff != 1.0)[0] == k0 + delay
    assert np.flatnonzero(trace.y_true != 1.0)[0] == k0 + delay + 1


def test_delay_longer_than_episode():
    p = replace(F0, d=2**63 - 1)
    trace = run_episode(episode([3, 4, 5], p=p, x0=1), OpenLoop(), dt=1)
    assert not trace.sat.any()
    np.testing.assert_array_equal(trace.u_eff, [1, 1, 1])
    np.testing.assert_array_equal(trace.y_true, [1, 1, 1])
    assert trace.x_final == 1


def test_t_mod_06_saturation_flag_and_bounds():
    p = replace(F0, u_min=-1, u_max=2)
    commands = [-5, -1, 0, 2, 8]
    trace = run_episode(episode(commands, p=p, x0=0), OpenLoop(), dt=1)
    np.testing.assert_array_equal(trace.u_cmd, commands)
    np.testing.assert_array_equal(trace.u_applied, [-1, -1, 0, 2, 2])
    np.testing.assert_array_equal(trace.sat, trace.u_applied != trace.u_cmd)


@pytest.mark.parametrize("command", [float("nan"), float("inf"), -float("inf")])
def test_runner_rejects_nonfinite_command_before_feedback(command):
    class InvalidCommand(OpenLoop):
        def act(self, k, r, y_meas):
            return command

        def observe_applied(self, k, u_cmd, u_applied):
            pytest.fail("invalid command reached saturation feedback")

    with pytest.raises(ConfigError, match="u_cmd must be finite"):
        run_episode(episode([0]), InvalidCommand(), dt=1)


def test_runner_rejects_mismatched_dt_before_controller_reset():
    class MustNotReset(OpenLoop):
        def reset(self, limits, u_init, r0, y0, dt):
            pytest.fail("controller was reset despite the time-step mismatch")

    with pytest.raises(ConfigError, match="runner dt must match"):
        run_episode(episode([0]), MustNotReset(), dt=0.5)


def test_tier1_surrogate_rejects_matching_nonunit_dt():
    inputs = replace(episode([0]), dt=0.5)
    plant = SurrogatePlant()
    with pytest.raises(ConfigError, match="Tier 1 surrogate requires dt = 1"):
        run_episode(inputs, OpenLoop(), dt=inputs.dt, plant=plant)
    state = plant.initial_state(inputs.plant_params, inputs.x0)
    with pytest.raises(ConfigError, match="Tier 1 surrogate requires dt = 1"):
        plant.step(state, 0, 0, inputs.plant_params, inputs.dt)


@pytest.mark.parametrize("gain", [0.5, 2])
def test_t_mod_07_plant_gain(gain):
    trace = run_episode(
        episode(np.full(140, 2.0), p=replace(F0, K=gain), x0=0), OpenLoop(), dt=1
    )
    assert not trace.sat.any()
    assert trace.y_true[-1] == pytest.approx(gain * 2, abs=1e-9, rel=0)


def test_t_mod_08_update_order_and_trace_convention():
    events = []

    class RecordingPlant(SurrogatePlant):
        def step(self, s, u_eff, w, p, dt):
            events.append(("step", s.x, u_eff, w))
            return super().step(s, u_eff, w, p, dt)

    class RecordingController(OpenLoop):
        def reset(self, limits, u_init, r0, y0, dt):
            events.append(("reset", limits, u_init, r0, y0, dt))

        def act(self, k, r, y_meas):
            events.append(("act", k, r, y_meas))
            return r

        def observe_applied(self, k, u_cmd, u_applied):
            events.append(("feedback", k, u_cmd, u_applied))

    inputs = episode(
        [2.0, 2.0], p=replace(F0, alpha=0.5), x0=0, v=[0.25, -0.5], w=[0.25, 0.0]
    )
    trace = run_episode(inputs, RecordingController(), dt=1, plant=RecordingPlant())
    assert events == [
        ("reset", (-100.0, 100.0), 0.0, 2.0, 0.25, 1.0),
        ("act", 0, 2.0, 0.25),
        ("feedback", 0, 2.0, 2.0),
        ("step", 0.0, 2.0, 0.25),
        ("act", 1, 2.0, 0.75),
        ("feedback", 1, 2.0, 2.0),
        ("step", 1.25, 2.0, 0.0),
    ]
    assert not trace.sat.any()
    np.testing.assert_array_equal(trace.k, [0, 1])
    np.testing.assert_array_equal(trace.t_k, [0, 1])
    np.testing.assert_array_equal(trace.y_true, [0, 1.25])
    np.testing.assert_array_equal(trace.y_meas, [0.25, 0.75])
    assert trace.x_final == 1.625


@pytest.mark.parametrize("delay", [1, 3])
def test_t_mod_09_delay_equilibrium_initialization(delay):
    p = replace(F0, K=2, d=delay)
    trace = run_episode(episode(np.full(20, 2.0), p=p), PID(FIXED_PID), dt=1)
    assert not trace.sat.any()
    np.testing.assert_array_equal(trace.u_eff[:delay], 1.0)
    np.testing.assert_array_equal(trace.y_true, 2.0)
    assert trace.x_final == 2.0


def test_t_mod_10_disturbance_entry_point():
    # Alpha = 0 is a test-only isolation of the recurrence, not a valid plant config.
    pulse = [0.0, 0.0, 0.25, 0.0, 0.0]
    state = [0.5]
    for disturbance in pulse:
        state.append(advance_state(state[-1], 7.0, disturbance, alpha=0.0, K=2.0))
    np.testing.assert_array_equal(np.diff(state), pulse)
    with pytest.raises(ConfigError, match="alpha"):
        replace(F0, alpha=0.0)
    trace = run_episode(episode(np.ones(5), w=pulse), OpenLoop(), dt=1)
    np.testing.assert_array_equal(trace.y_true[:4], [1, 1, 1, 1.25])


def test_t_ctl_01_legacy_law_uses_measurement():
    trace = run_episode(
        episode([1, 3, 1], v=[0.625, -0.5, 0.125]), LegacyFFP(0.75), dt=1
    )
    assert not trace.sat.any()
    np.testing.assert_array_equal(
        trace.u_cmd, trace.r + 0.75 * (trace.r - trace.y_meas)
    )


@pytest.mark.parametrize("initial", [0.0, 0.25])
def test_t_ctl_02_p_only_including_saturation(initial):
    p = replace(F0, u_min=-1, u_max=1)
    trace = run_episode(
        episode([0, 8, 8, -8, -8, 0], p=p, u_init=initial),
        PID(PIDConfig(Kp=0.75, Ki=0, Kd=0, N=10)),
        dt=1,
    )
    assert trace.sat.any()
    np.testing.assert_array_equal(
        trace.u_cmd, 0.75 * (trace.r - trace.y_meas) + initial
    )


def test_t_ctl_03_integral_action():
    kp, ki = STABLE_PI.Kp, STABLE_PI.Ki
    linearized = [[1 - F0.alpha * (1 + kp), F0.alpha], [-ki, 1]]
    assert max(abs(np.linalg.eigvals(linearized))) < 1
    trace = run_episode(
        episode(np.ones(500), w=np.full(500, 0.125)), PID(STABLE_PI), dt=1
    )
    assert not trace.sat.any()
    error = trace.r - trace.y_true
    assert np.max(np.abs(error[-50:])) < np.max(np.abs(error[:50]))
    assert abs(trace.r[-1] - trace.x_final) <= 1e-6


def test_t_ctl_04_anti_windup_step_updates_and_overshoot():
    class RecordingPID(PID):
        def reset(self, *args):
            super().reset(*args)
            self.integrals = []

        def observe_applied(self, k, u_cmd, u_applied):
            before = self.I
            super().observe_applied(k, u_cmd, u_applied)
            self.integrals.append(self.I - before)

    class NoTrackingPID(PID):
        def reset(self, *args):
            super().reset(*args)
            self.Tt_eff = float("inf")  # Comparison fixture only (TRD §3.6).

    config = PIDConfig(Kp=0.7, Ki=0.18, Kd=0, N=10, Tt=0.25)
    r = np.repeat([0.0, 3.0, 0.5], [1, 6, 48])
    inputs = episode(r, p=replace(F0, u_min=-0.2, u_max=1))
    controller = RecordingPID(config)
    trace = run_episode(inputs, controller, dt=1)
    control = run_episode(inputs, NoTrackingPID(config), dt=1)
    np.testing.assert_array_equal(np.flatnonzero(trace.sat), np.arange(1, 8))
    assert controller.Tt_eff == 1
    expected = config.Ki * (r - trace.y_meas) + (trace.u_applied - trace.u_cmd)
    np.testing.assert_allclose(controller.integrals, expected, atol=1e-14, rtol=0)
    with_tracking_end = np.flatnonzero(trace.sat)[-1] + 1
    no_tracking_end = np.flatnonzero(control.sat)[-1] + 1
    assert with_tracking_end < no_tracking_end < len(r)
    with_tracking_peak = max((trace.y_true - r)[with_tracking_end:])
    no_tracking_peak = max((control.y_true - r)[no_tracking_end:])
    assert 0 < with_tracking_peak < no_tracking_peak


def test_t_ctl_04_tracking_factor_below_one():
    config = PIDConfig(Kp=1, Ki=0.5, Kd=0, N=10, Tt=2)
    controller = PID(config)
    controller.reset((-1, 1), 0, 0, 0, dt=0.5)
    assert controller.act(0, 3, 0) == 3
    controller.observe_applied(0, 3, 1)
    assert controller.I == 0.5 * 0.5 * 3 + (0.5 / 2) * (1 - 3)


def test_t_ctl_05_reset_replays_saturation_and_derivative():
    controller = PID(FIXED_PID)
    inputs = episode(
        [0, 12, 12, 0, 0],
        p=replace(F0, u_min=-1, u_max=1),
        v=[0.0, -0.25, 0.125, 0.25, 0.0],
    )
    first = run_episode(inputs, controller, dt=1)
    assert first.sat.any() and controller.D != 0
    controller.reset((-1, 1), 0, 2, 1, dt=0.5)
    for k, (setpoint, measured) in enumerate([(2, 1), (0, 1.5), (5, 0.5)]):
        command = controller.act(k, setpoint, measured)
        controller.observe_applied(k, command, max(-1, min(1, command)))
    repeated = run_episode(inputs, controller, dt=1)
    for name in ("y_true", "u_cmd", "u_applied", "sat"):
        np.testing.assert_array_equal(getattr(first, name), getattr(repeated, name))
    assert first.x_final == repeated.x_final


def test_t_ctl_07_feedback_gets_clipped_command_before_delay():
    class FeedbackRecorder(OpenLoop):
        def observe_applied(self, k, u_cmd, u_applied):
            feedback.append((k, u_cmd, u_applied))

    feedback = []
    p = replace(F0, d=1, u_min=-1, u_max=1)
    trace = run_episode(episode([5, -4], p=p, x0=0), FeedbackRecorder(), dt=1)
    assert feedback == [(0, 5, 1), (1, -4, -1)]
    np.testing.assert_array_equal(trace.u_eff, [0, 1])


def test_t_ctl_08_bumpless_and_filtered_derivative_on_measurement():
    controller = PID(PIDConfig(Kp=0.5, Ki=0, Kd=1, N=10, Tf=0.5))
    dt = 1.0
    controller.reset((-100, 100), 2.0, 2.0, 2.0, dt)
    assert controller.act(0, 2.0, 2.0) == 2.0
    assert controller.D == 0
    assert controller.act(1, 3.0, 2.0) == 2.5
    assert controller.D == 0
    controller.act(2, 3.0, 2.25)
    expected = -(1 / (0.5 + dt)) * 0.25
    assert controller.D == pytest.approx(expected)
    controller.act(3, 4.0, 2.25)
    assert controller.D == pytest.approx(0.5 / (0.5 + dt) * expected)


def test_t_ctl_09_zero_integral_is_frozen_during_saturation():
    controller = PID(PIDConfig(Kp=1, Ki=0, Kd=0.5, N=10, Tt=0.5))
    controller.reset((-1, 1), 0.25, 0, 0, 1)
    for k, measurement in enumerate([0.0, 0.125, 0.5, 0.2]):
        u_cmd = controller.act(k, 8, measurement)
        assert u_cmd > 1
        controller.observe_applied(k, u_cmd, 1)
        assert controller.I == 0.25


@pytest.mark.parametrize("ki", [0, 0.5])
def test_pid_rejects_feedback_for_different_command(ki):
    controller = PID(PIDConfig(Kp=1, Ki=ki, Kd=0, N=10, Tt=2))
    controller.reset((-1, 1), 0.25, 0, 0, dt=1)
    command = controller.act(0, 3, 0)
    with pytest.raises(ConfigError, match="u_cmd must match"):
        controller.observe_applied(0, command + 1, 1)
    assert controller.I == 0.25
    controller.observe_applied(0, command, 1)
    expected = 0.25 if ki == 0 else 0.25 + ki * 3 + (1 - command) / 2
    assert controller.I == expected


@pytest.mark.parametrize(
    ("gains", "kwargs", "expected"),
    [
        ((2, 4, 8), {}, (np.sqrt(2), np.sqrt(2), 0.4)),
        ((2, 4, 0), {}, (0.5, 1, 0)),
        ((0, 4, 8), {"Tt": 0.25, "Tf": 0}, (0.25, 1, 0)),
        ((2, 4, 8), {"Tt": 3, "Tf": 0.125}, (3, 3, 0.125)),
    ],
)
def test_t_ctl_10_derived_constants(gains, kwargs, expected):
    controller = PID(PIDConfig(*gains, N=10, **kwargs))
    controller.reset((-1, 1), 0, 0, 0, 1)
    assert (controller.Tt, controller.Tt_eff, controller.Tf) == pytest.approx(expected)


@pytest.mark.parametrize(
    "overrides",
    [
        {"Kp": -1},
        {"Ki": -1},
        {"Kd": -1},
        {"N": 0},
        {"N": -1},
        {"N": 1.5},
        {"Kp": 0, "Kd": 0},
        {"Kp": 0, "Ki": 0},
        {"Tt": 0},
        {"Tt": -1},
        {"Tf": -1},
        {"Kp": float("nan")},
        {"Tt": float("inf")},
    ],
)
def test_t_ctl_10_invalid_pid_configs(overrides):
    values = {"Kp": 1, "Ki": 1, "Kd": 1, "N": 10} | overrides
    with pytest.raises(ConfigError):
        PIDConfig(**values)


@pytest.mark.parametrize(
    ("limits", "dt"),
    [((-1, 1), 0), ((-1, 1), -1), ((1, 1), 1), ((2, 1), 1), ((-1, 1), float("inf"))],
)
def test_t_ctl_10_invalid_runtime_constants(limits, dt):
    with pytest.raises(ConfigError):
        PID(FIXED_PID).reset(limits, 0, 0, 0, dt)
