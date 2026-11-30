"""M2 reproducibility, configuration and provenance contracts."""

import random
from dataclasses import fields, replace
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

from fusionmind.config import (
    ParameterConfig,
    canonical_json,
    canonical_sha256,
    load_config,
    load_tier1_config,
)
from fusionmind.controllers.legacy_ffp import LegacyFFP
from fusionmind.controllers.pid import PID, PIDConfig
from fusionmind.parameters import ConfigError, EvidenceTag
from fusionmind.plants.base import PlantParams
from fusionmind.scenarios.base import ProfileScenario, sample_episode
from fusionmind.sim.inputs import (
    DEV_SPLIT_ID,
    TEST_SPLIT_ID,
    TUNE_SPLIT_ID,
    EpisodeInputs,
    EpisodeKey,
    Streams,
)
from fusionmind.sim.runner import run_episode

CONFIG = Path(__file__).resolve().parents[1] / "configs" / "parameters" / "tier1.toml"
KEY = EpisodeKey("fixture", DEV_SPLIT_ID, scenario_index=7, sample_index=3)
SUITE_SEED = 291


@pytest.fixture
def scenario():
    return ProfileScenario("fixture", load_tier1_config(CONFIG), u_init=2.0)


def test_tier1_defaults_to_equilibrium_using_each_sampled_gain(scenario):
    default = ProfileScenario(scenario.id, scenario.parameters)
    explicit = replace(default, u_init_rule="equilibrium")
    assert default.u_init_rule == "equilibrium"
    commands = set()
    for index in range(4):
        key = replace(KEY, sample_index=index)
        inputs = sample_episode(default, key, suite_seed=SUITE_SEED)
        assert inputs.u_init == inputs.x0 / inputs.plant_params.K
        assert (
            inputs.sha256 == sample_episode(explicit, key, suite_seed=SUITE_SEED).sha256
        )
        commands.add(inputs.u_init)
    assert len(commands) == 4


@pytest.mark.parametrize(("x0", "expected"), [(-100, 0), (100, 8)])
def test_tier1_equilibrium_clips_to_actuator_limits(scenario, x0, expected):
    equilibrium = replace(scenario, u_init=None, u_init_rule="equilibrium")
    inputs = sample_episode(
        with_value(equilibrium, "x0", x0), KEY, suite_seed=SUITE_SEED
    )
    assert inputs.u_init == expected


def test_tier1_fixed_initialization_and_invalid_rules(scenario):
    assert scenario.u_init_rule == "fixed"
    explicit = ProfileScenario(
        scenario.id, scenario.parameters, u_init=3.0, u_init_rule="fixed"
    )
    assert sample_episode(scenario, KEY, suite_seed=SUITE_SEED).u_init == 2.0
    assert sample_episode(explicit, KEY, suite_seed=SUITE_SEED).u_init == 3.0
    for options in (
        {"u_init_rule": "unknown"},
        {"u_init_rule": "equilibrium", "u_init": 2},
        {"u_init_rule": "fixed"},
        {"u_init_rule": "fixed", "u_init": 9},
    ):
        with pytest.raises(ConfigError):
            ProfileScenario(scenario.id, scenario.parameters, **options)


def pid_for(scenario):
    return PID(PIDConfig(Kp=0.6, Ki=0.07, Kd=0.15, N=scenario.parameters["N"].value))


def assert_same_trace(first, second):
    for column in fields(first):
        lhs, rhs = (getattr(trace, column.name) for trace in (first, second))
        if isinstance(lhs, np.ndarray):
            assert lhs.dtype == rhs.dtype
            assert lhs.tobytes() == rhs.tobytes(), column.name
        else:
            assert lhs == rhs


def test_t_rep_01_repeat_identical_inputs_and_controller(scenario):
    inputs = sample_episode(scenario, KEY, suite_seed=SUITE_SEED)
    controller = pid_for(scenario)
    assert_same_trace(
        run_episode(inputs, controller, dt=scenario.dt),
        run_episode(inputs, controller, dt=scenario.dt),
    )


def test_t_rep_06_global_random_state_irrelevant(scenario):
    py_state, np_state = random.getstate(), np.random.get_state()
    controller = pid_for(scenario)
    try:
        first = sample_episode(scenario, KEY, suite_seed=SUITE_SEED)
        baseline = run_episode(first, controller, dt=scenario.dt)
        random.random()
        np.random.random(257)
        second = sample_episode(scenario, KEY, suite_seed=SUITE_SEED)
        assert first.sha256 == second.sha256
        assert_same_trace(baseline, run_episode(second, controller, dt=scenario.dt))
    finally:
        random.setstate(py_state)
        np.random.set_state(np_state)


@pytest.mark.parametrize("sample_index", range(4))
@pytest.mark.parametrize("scenario_index", [7, 21])
def test_t_rep_07_paired_exogenous_inputs(scenario, scenario_index, sample_index):
    key = replace(KEY, scenario_index=scenario_index, sample_index=sample_index)
    hashes = set()
    for controller in (LegacyFFP(0.4), pid_for(scenario)):
        inputs = sample_episode(scenario, key, suite_seed=SUITE_SEED)
        trace = run_episode(inputs, controller, dt=scenario.dt)
        hashes.add(trace.episode_inputs_sha256)
        assert trace.episode_inputs_sha256 == inputs.sha256
        np.testing.assert_array_equal(trace.w, inputs.disturbance)
        np.testing.assert_array_equal(trace.v, inputs.meas_noise)
    assert len(hashes) == 1


def with_value(scenario, name, value):
    updated = tuple(
        replace(param, value=value) if param.name == name else param
        for param in scenario.parameters.parameters
    )
    return replace(scenario, parameters=ParameterConfig(updated))


def test_t_rep_08_independent_streams(scenario):
    def sample(scenario):
        return sample_episode(scenario, KEY, suite_seed=SUITE_SEED)

    scenario = with_value(scenario, "disturbance_std", 0.04)
    original = sample(scenario)
    noisy = sample(with_value(scenario, "noise_std", 0.07))
    different_pulse = sample(
        with_value(
            with_value(scenario, "disturbance_level", 0.0), "disturbance_std", 0.0
        )
    )
    assert original.plant_params == noisy.plant_params == different_pulse.plant_params
    assert original.disturbance.tobytes() == noisy.disturbance.tobytes()
    assert original.meas_noise.tobytes() == different_pulse.meas_noise.tobytes()
    assert original.disturbance.tobytes() != different_pulse.disturbance.tobytes()
    assert original.meas_noise.tobytes() != noisy.meas_noise.tobytes()


def test_t_rep_09_controller_draw_counts(scenario):
    class MeteredStream:
        def __init__(self, rng):
            self.rng = rng
            self.calls = []

        def __getattr__(self, name):
            method = getattr(self.rng, name)

            def record(*args, **kwargs):
                result = method(*args, **kwargs)
                self.calls.append((name, np.size(result)))
                return result

            return record

        def snapshot(self):
            return tuple(self.calls), canonical_json(self.rng.bit_generator.state)

    scenario = with_value(scenario, "disturbance_std", 0.04)
    expected_calls = (
        (("uniform", 1), ("uniform", 1), ("integers", 1)),
        (("normal", scenario.horizon_steps),),
        (("normal", scenario.horizon_steps),),
    )
    snapshots = []
    for controller in (LegacyFFP(0.4), pid_for(scenario)):
        original = Streams.from_key(SUITE_SEED, KEY)
        streams = tuple(
            MeteredStream(rng)
            for rng in (original.params, original.disturbance, original.noise)
        )
        inputs = scenario.build_inputs(KEY, Streams(*streams))
        assert tuple(tuple(stream.calls) for stream in streams) == expected_calls
        before = tuple(stream.snapshot() for stream in streams)
        run_episode(inputs, controller, dt=scenario.dt)
        assert tuple(stream.snapshot() for stream in streams) == before
        snapshots.append(before)
    assert snapshots[0] == snapshots[1]


def test_t_rep_10_immutable_inputs_and_trace():
    arrays = [np.arange(10, dtype=np.float32)[::2] for _ in range(3)]
    originals = [array.copy() for array in arrays]
    inputs = EpisodeInputs(KEY, PlantParams(0.2, 1, 0, -10, 10), *arrays, 0, 0, dt=1)
    digest = inputs.sha256
    trace = run_episode(inputs, LegacyFFP(0.4), dt=1)
    for source, expected, target in zip(
        arrays,
        originals,
        (inputs.setpoint, inputs.disturbance, inputs.meas_noise),
        strict=True,
    ):
        source[0] = 100
        np.testing.assert_array_equal(target, expected)
        assert target.dtype == np.float64 and target.flags.c_contiguous
        with pytest.raises(ValueError):
            target[0] = 100
        with pytest.raises(ValueError):
            target.flags.writeable = True
        with pytest.raises(ValueError):
            target.shape = (1, target.size)
        with pytest.raises(ValueError):
            target.dtype = np.int64
        with pytest.raises(ValueError):
            target.resize(1, target.size)
        working_copy = target.copy()
        working_copy[0] = 200
        assert target[0] == expected[0]
    for column in fields(trace):
        values = getattr(trace, column.name)
        if isinstance(values, np.ndarray):
            with pytest.raises(ValueError):
                values[0] = 0
            with pytest.raises(ValueError):
                values.flags.writeable = True
    assert inputs.compute_sha256() == digest


def test_t_rep_11_canonical_json_and_known_episode_hash():
    first_key = EpisodeKey("fixture-β", 0, 7, 3)
    second_key = EpisodeKey(
        sample_index=3, scenario_index=7, split_id=0, suite_version="fixture-β"
    )
    first_p = PlantParams(0.25, 1.5, 2, -2, 4)
    second_p = PlantParams(u_max=4.0, u_min=-2.0, d=2, K=1.5, alpha=0.25)
    first = {"key": first_key, "plant_params": first_p}
    second = {"plant_params": second_p, "key": second_key}
    expected = (
        '{"key":{"sample_index":3,"scenario_index":7,"split_id":0,"suite_version":"fixture-β"},'
        '"plant_params":{"K":1.5,"alpha":0.25,"d":2,"state_bounds":null,"u_max":4.0,"u_min":-2.0}}'
    ).encode()
    assert canonical_json(first) == canonical_json(second) == expected
    assert (
        canonical_sha256(first)
        == canonical_sha256(second)
        == sha256(expected).hexdigest()
    )
    expected_digest = "331f73cb871aa89957071cfed2dbf43dd9246f7a79f241984cebc39d246543c9"
    for key, plant in ((first_key, first_p), (second_key, second_p)):
        inputs = EpisodeInputs(
            key,
            plant,
            np.array([1, 2], dtype=">f8"),
            [0, -0.25],
            [0.125, 0],
            0.75,
            0.5,
            dt=1,
        )
        assert inputs.sha256 == expected_digest


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_t_rep_11_nonfinite_values_refused(value):
    with pytest.raises(ValueError):
        canonical_json({"bad": value})
    with pytest.raises(ConfigError):
        PlantParams(value, 1, 0, -10, 10)
    with pytest.raises(ConfigError):
        EpisodeInputs(
            KEY, PlantParams(0.2, 1, 0, -10, 10), [value], [0], [0], 0, 0, dt=1
        )


def test_episode_dt_is_hashed_and_must_be_positive_finite(scenario):
    inputs = sample_episode(scenario, KEY, suite_seed=SUITE_SEED)
    assert inputs.dt == scenario.dt == 1.0
    assert replace(inputs, dt=1.0).sha256 == inputs.sha256
    assert replace(inputs, dt=0.5).sha256 != inputs.sha256
    for invalid in (0, -1, True, float("nan"), float("inf"), -float("inf")):
        with pytest.raises(ConfigError, match="dt"):
            replace(inputs, dt=invalid)


def test_sampling_rejects_scenario_time_step_mismatch(scenario):
    class InvalidScenario:
        horizon_steps = scenario.horizon_steps
        dt = 1.0

        def build_inputs(self, key, streams):
            return replace(scenario.build_inputs(key, streams), dt=0.5)

    with pytest.raises(ConfigError, match="dt must match scenario"):
        sample_episode(InvalidScenario(), KEY, suite_seed=SUITE_SEED)


def test_episode_rejects_incorrect_key_and_parameter_types(scenario):
    inputs = sample_episode(scenario, KEY, suite_seed=SUITE_SEED)
    with pytest.raises(ConfigError, match="key must be an EpisodeKey"):
        replace(inputs, key=("fixture", 0, 7, 3))
    with pytest.raises(ConfigError, match="plant_params must be PlantParams"):
        replace(inputs, plant_params={"K": 1})


def test_suite_version_changes_identity_without_reseeding(scenario):
    original = sample_episode(scenario, KEY, suite_seed=SUITE_SEED)
    revised = sample_episode(
        scenario, replace(KEY, suite_version="renamed"), suite_seed=SUITE_SEED
    )
    assert original.sha256 != revised.sha256
    assert original.plant_params == revised.plant_params
    for column in ("setpoint", "disturbance", "meas_noise"):
        assert getattr(original, column).tobytes() == getattr(revised, column).tobytes()


def test_t_rep_11_split_ids_and_explicit_spawn_key():
    assert (DEV_SPLIT_ID, TUNE_SPLIT_ID, TEST_SPLIT_ID) == (0, 1, 2)
    for split_id in (DEV_SPLIT_ID, TUNE_SPLIT_ID, TEST_SPLIT_ID, 4):
        key = replace(KEY, split_id=split_id)
        streams = Streams.from_key(SUITE_SEED, key)
        expected = np.random.SeedSequence(SUITE_SEED, spawn_key=(split_id, 7, 3)).spawn(
            3
        )
        for stream, child in zip(
            (streams.params, streams.disturbance, streams.noise), expected, strict=True
        ):
            np.testing.assert_array_equal(
                stream.integers(1000, size=10),
                np.random.default_rng(child).integers(1000, size=10),
            )
    for name in ("split_id", "scenario_index", "sample_index"):
        with pytest.raises(ConfigError):
            replace(KEY, **{name: -1})
        with pytest.raises(ConfigError):
            replace(KEY, **{name: True})


def test_t_prv_03_tier1_metadata_and_constraints():
    config = load_tier1_config(CONFIG)
    for parameter in config.parameters:
        assert parameter.dtype in {"float", "int"}
        assert parameter.unit and parameter.note and parameter.tag == EvidenceTag.S
        if parameter.dtype == "int":
            assert parameter.distribution in {"fixed", "int_uniform"}
            assert all(type(endpoint) is int for endpoint in parameter.endpoints)
    assert config["d"].distribution == "int_uniform"
    assert config["N"].value == 10
    for name, value in [
        ("alpha", (0, 0.4)),
        ("alpha", (0.1, 1.1)),
        ("K", (0, 1)),
        ("d", (-1, 3)),
        ("d", (0.0, 3)),
    ]:
        with pytest.raises(ConfigError):
            replace(config[name], range=value)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("range = [0.15, 0.25]", "range = [0.0, 0.25]"),
        ("range = [0.8, 1.2]", "range = [-0.2, 1.2]"),
        ("range = [0, 3]", "range = [0, 1.5]"),
        ("value = 10", "value = 0"),
        ("value = 1.0", "value = 0.5"),
        ("value = 8.0", "value = -1.0"),
        ("value = 0.03", "value = -0.03"),
    ],
)
def test_t_prv_03_refuses_invalid_toml_on_load(tmp_path, old, new):
    path = tmp_path / "tier1.toml"
    path.write_text(CONFIG.read_text().replace(old, new))
    with pytest.raises(ConfigError):
        load_tier1_config(path)


def write_parameter_file(path, tables):
    """Emit fixed, synthetic parameter tables in the given construction order."""
    text = "\n".join(
        f"[parameters.{name}]\n"
        f'dtype = "{dtype}"\nvalue = {value}\ndistribution = "fixed"\n'
        f'unit = "dimensionless"\ntag = "{tag}"\nnote = "Synthetic test fixture"\n'
        for name, dtype, value, tag in tables
    )
    path.write_text(text)
    return text


def test_t_prv_03_evidence_source_validation(tmp_path):
    path = tmp_path / "evidence.toml"
    text = write_parameter_file(path, [("coefficient", "float", 1, "E")])
    with pytest.raises(ConfigError, match="source_id"):
        load_config(path)
    path.write_text(text + 'source_id = "fixture-verified"\n')
    with pytest.raises(ConfigError, match="verified source_id"):
        load_config(path)
    assert (
        load_config(path, verified_source_ids={"fixture-verified"})["coefficient"].tag
        == "E"
    )


def test_t_prv_03_pid_toml_validates_tagged_overrides_and_order(tmp_path):
    path = tmp_path / "pid.toml"
    tables = [
        ("Kp", "float", 1, "S"),
        ("Ki", "float", 0.25, "S"),
        ("Kd", "float", 0.5, "S"),
        ("N", "int", 10, "S"),
        ("Tt", "float", 2, "S"),
        ("Tf", "float", 0, "S"),
    ]
    write_parameter_file(path, tables)
    first = load_config(path)
    text = write_parameter_file(path, reversed(tables))
    second = load_config(path)
    assert first == second and first.sha256 == second.sha256
    assert PIDConfig.from_parameters(second) == PIDConfig(1, 0.25, 0.5, 10, Tt=2, Tf=0)
    path.write_text(text.replace('tag = "S"', 'tag = "F"', 1))
    with pytest.raises(ConfigError, match="Tf"):
        PIDConfig.from_parameters(load_config(path))


def test_t_prv_03_distribution_semantics(scenario):
    config = scenario.parameters
    delay = replace(config["d"], range=(2, 3))
    rng = np.random.default_rng(35)
    draws = [delay.sample(rng) for _ in range(80)]
    assert set(draws) == {2, 3}
    assert all(type(draw) is int for draw in draws)
    log_gain = replace(config["K"], distribution="loguniform", range=(0.25, 4))
    rng = np.random.default_rng(36)
    expected_rng = np.random.default_rng(36)
    draws = [log_gain.sample(rng) for _ in range(20)]
    expected = np.exp(expected_rng.uniform(np.log(0.25), np.log(4), size=20))
    np.testing.assert_allclose(draws, expected, atol=1e-15, rtol=1e-15)
    with pytest.raises(ConfigError, match="positive"):
        replace(
            log_gain,
            constraints=replace(log_gain.constraints, minimum=None),
            range=(0, 1),
        )


def test_int_uniform_supports_int64_edges_and_rejects_out_of_range_bounds(scenario):
    delay = scenario.parameters["d"]
    parameter = replace(delay, constraints=replace(delay.constraints, minimum=None))
    rng = np.random.default_rng(35)
    lower, upper = -(2**63), 2**63 - 1
    assert replace(parameter, range=(lower, lower)).sample(rng) == lower
    assert replace(parameter, range=(upper, upper)).sample(rng) == upper
    assert lower <= replace(parameter, range=(lower, upper)).sample(rng) <= upper
    for bounds in ((lower - 1, 0), (0, upper + 1), (0, 10**500)):
        with pytest.raises(ConfigError, match="must fit in int64"):
            replace(parameter, range=bounds)
