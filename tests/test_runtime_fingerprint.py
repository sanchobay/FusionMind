"""Verification-environment policy v2 (interpreter build identity). Synthetic fixtures only."""

import os
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import pytest
import test_evaluation_workflow as fixtures

from fusionmind import evaluator, runtime
from fusionmind.config import canonical_sha256
from fusionmind.protocol import ProtocolError
from fusionmind.provenance import validate_manifest, verify_payloads

repo = fixtures.repo
SUITE = fixtures.SUITE


def running_interpreter():
    return Path(getattr(sys, "_base_executable", None) or sys.executable).resolve()


def test_policy_v2_records_the_running_interpreter_build():
    environment = runtime.verification_environment()
    assert environment["policy"] == runtime.POLICY == "fusionmind-verification-v2"
    assert environment["python_sys_version"] == sys.version
    assert environment["python_compiler"]
    assert len(environment["python_build"]) == 2
    assert environment["python_executable"] == {
        "name": running_interpreter().name,
        "sha256": sha256(running_interpreter().read_bytes()).hexdigest(),
    }
    process_executable = runtime._process_executable_path()
    assert environment["python_libraries"] == {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in runtime._loaded_python_libraries(process_executable)
    }
    assert runtime.verification_environment() == environment


def test_policy_v2_pin_is_identical_in_fresh_processes():
    launch = (
        "from fusionmind.config import canonical_sha256;"
        "from fusionmind.runtime import verification_environment;"
        "print(canonical_sha256(verification_environment()))"
    )
    pins = {
        subprocess.run(
            [sys.executable, "-c", launch],
            check=True,
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONHASHSEED": seed},
        ).stdout.strip()
        for seed in ("0", "1", "random")
    }
    assert pins == {canonical_sha256(runtime.verification_environment())}


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/usr/lib/x86_64-linux-gnu/libpython3.11.so.1.0", True),
        ("/opt/python/lib/libpython3.11.so", True),
        ("/opt/python/lib/libpython3.11d.dylib", True),
        ("/Library/Frameworks/Python.framework/Versions/3.11/Python", True),
        ("C:/Program Files/Python311/python311.dll", True),
        ("C:/Program Files/Python311/python3.dll", True),
        ("/opt/python/bin/python3.11", False),
        ("/opt/python/lib/libpython3.11.a", False),
        ("/tmp/Python", False),
        ("/site-packages/numpy/_core/_multiarray_umath.cpython-311-darwin.so", False),
        ("/usr/lib/libpythonic.so", False),
    ],
)
def test_python_library_detection_covers_platform_layouts(path, expected):
    assert runtime.is_python_library(path) is expected


def test_interpreter_identity_is_independent_of_install_location(tmp_path):
    binary = tmp_path / "original" / "python3.11"
    binary.parent.mkdir()
    binary.write_bytes(b"synthetic interpreter bytes")
    restored = tmp_path / "restored" / "elsewhere" / "python3.11"
    restored.parent.mkdir(parents=True)
    shutil.copyfile(binary, restored)
    identities = [runtime._file_identity(binary), runtime._file_identity(restored)]
    if os.name != "nt":  # symlinks need extra privileges on Windows
        link = tmp_path / "python"
        link.symlink_to(restored)
        identities.append(runtime._file_identity(link))
    assert all(identity == identities[0] for identity in identities)
    restored.write_bytes(b"synthetic interpreter bytes, rebuilt")
    assert runtime._file_identity(binary) != runtime._file_identity(restored)


def refuse_sampling(monkeypatch):
    monkeypatch.setattr(
        evaluator,
        "_sample_episode",
        lambda *_a, **_kw: pytest.fail("sampling began in an unverified runtime"),
    )


@pytest.fixture
def framework_runtime(monkeypatch):
    def use_framework(root):
        version = root / "Python.framework" / "Versions" / "3.11"
        launcher = version / "bin" / "python3.11"
        app = version / "Resources" / "Python.app" / "Contents" / "MacOS" / "Python"
        library = version / "Python"
        for path, content in (
            (launcher, b"base launcher"),
            (app, b"process executable"),
            (library, b"framework shared library"),
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        images = [str(app), str(library)]
        if os.name != "nt":  # symlinks need extra privileges on Windows
            current = version.parent / "Current"
            current.symlink_to(version, target_is_directory=True)
            images.append(str(current / "Python"))
            app_alias = root / "python-app"
            app_alias.symlink_to(app)
            images.append(str(app_alias))
        monkeypatch.setattr(runtime, "_python_executable_path", lambda: launcher)
        monkeypatch.setattr(runtime, "_process_executable_path", lambda: app)
        monkeypatch.setattr(runtime, "_loaded_images", lambda: images)
        return launcher, app, library, images

    return use_framework


def test_t_tun_10_framework_app_and_library_have_separate_identities(
    framework_runtime, tmp_path
):
    launcher, app, library, _ = framework_runtime(tmp_path / "original")
    environment = runtime.verification_environment()
    for field, path in (
        ("python_executable", launcher),
        ("python_process_executable", app),
    ):
        assert environment[field] == {
            "name": path.name,
            "sha256": sha256(path.read_bytes()).hexdigest(),
        }
    assert environment["python_libraries"] == {
        "Python": sha256(library.read_bytes()).hexdigest()
    }

    framework_runtime(tmp_path / "restored" / "elsewhere")
    assert runtime.verification_environment() == environment


def test_t_tun_10_framework_still_rejects_conflicting_libraries(
    framework_runtime, tmp_path
):
    _, _, other_library, _ = framework_runtime(tmp_path / "other")
    _, _, _, images = framework_runtime(tmp_path / "original")
    other_library.write_bytes(b"conflicting framework shared library")
    images.append(str(other_library))
    with pytest.raises(ValueError, match="two different Python runtimes"):
        runtime.interpreter_identity()


def test_t_tun_10_missing_framework_process_executable_is_refused(
    framework_runtime, tmp_path
):
    _, app, _, _ = framework_runtime(tmp_path)
    app.unlink()
    with pytest.raises(ValueError, match="cannot identify"):
        runtime.interpreter_identity()


@pytest.mark.parametrize("binary", [0, 1, 2], ids=["launcher", "app", "library"])
def test_t_tun_10_framework_binary_changes_block_authorization(
    repo, monkeypatch, tmp_path_factory, framework_runtime, binary
):
    binaries = framework_runtime(tmp_path_factory.mktemp("framework"))[:3]
    fixtures.prepare_prereg(repo)
    path = binaries[binary]
    path.write_bytes(path.read_bytes() + b" modified")
    refuse_sampling(monkeypatch)
    for split in ("tune", "test"):
        with pytest.raises(ProtocolError, match="canonical verification environment"):
            evaluator.evaluate(repo, SUITE, split)
    assert not (repo / "results").exists()


def test_t_tun_10_distinct_darwin_executable_changes_the_pin(tmp_path, monkeypatch):
    launcher = tmp_path / "bin" / "python3.11"
    launcher.parent.mkdir()
    launcher.write_bytes(b"launcher")
    process = tmp_path / "python3.11"
    shutil.copyfile(launcher, process)
    monkeypatch.setattr(runtime, "_python_executable_path", lambda: launcher)
    monkeypatch.setattr(runtime, "_process_executable_path", lambda: process)
    monkeypatch.setattr(runtime, "_loaded_images", lambda: [str(process)])

    original = runtime.verification_environment()
    assert "python_process_executable" not in original
    process.write_bytes(b"running executable")
    updated = runtime.verification_environment()
    assert canonical_sha256(updated) != canonical_sha256(original)
    assert updated["python_process_executable"] == {
        "name": process.name,
        "sha256": sha256(process.read_bytes()).hexdigest(),
    }
    assert updated["python_executable"] == original["python_executable"]
    assert updated["python_libraries"] == original["python_libraries"] == {}

    process.write_bytes(b"patched running executable")
    assert canonical_sha256(runtime.verification_environment()) != canonical_sha256(
        updated
    )


@pytest.mark.parametrize(
    ("process_image", "library"),
    [("python3.11", None), (None, "python311.dll"), (None, "libpython3.11.so.1.0")],
    ids=["darwin-static", "windows-dll", "linux-shared"],
)
def test_t_tun_10_unaffected_layouts_keep_the_previous_identity(
    tmp_path, monkeypatch, process_image, library
):
    launcher = tmp_path / "python3.11"
    launcher.write_bytes(b"launcher")
    main = tmp_path / process_image if process_image else None
    images = [str(main)] if main else []
    expected_libraries = {}
    if library:
        path = tmp_path / library
        path.write_bytes(b"shared runtime")
        images.append(str(path))
        expected_libraries[library] = sha256(path.read_bytes()).hexdigest()
    monkeypatch.setattr(runtime, "_python_executable_path", lambda: launcher)
    monkeypatch.setattr(runtime, "_process_executable_path", lambda: main)
    monkeypatch.setattr(runtime, "_loaded_images", lambda: images)

    identity = runtime.interpreter_identity()
    assert "python_process_executable" not in identity
    assert identity["python_executable"] == {
        "name": launcher.name,
        "sha256": sha256(launcher.read_bytes()).hexdigest(),
    }
    assert identity["python_libraries"] == expected_libraries


def test_rebuilt_interpreter_blocks_protected_authorization(
    repo, monkeypatch, tmp_path_factory
):
    fixtures.prepare_prereg(repo)
    # Outside the fixture repository, which must stay clean.
    rebuilt = tmp_path_factory.mktemp("rebuilt") / running_interpreter().name
    shutil.copyfile(running_interpreter(), rebuilt)
    with rebuilt.open("ab") as stream:
        stream.write(b"\0")  # same version string, different interpreter bytes
    monkeypatch.setattr(runtime, "_python_executable_path", lambda: rebuilt)
    refuse_sampling(monkeypatch)
    for split in ("tune", "test"):
        with pytest.raises(ProtocolError, match="canonical verification environment"):
            evaluator.evaluate(repo, SUITE, split)
    assert not (repo / "results").exists()


def test_loaded_shared_libpython_is_pinned(repo, monkeypatch, tmp_path_factory):
    library = tmp_path_factory.mktemp("lib") / "libpython3.11.so.1.0"
    library.write_bytes(b"synthetic shared runtime")
    images = runtime._loaded_images()
    monkeypatch.setattr(runtime, "_loaded_images", lambda: [*images, str(library)])
    environment = runtime.verification_environment()
    assert (
        environment["python_libraries"]["libpython3.11.so.1.0"]
        == sha256(library.read_bytes()).hexdigest()
    )
    fixtures.prepare_prereg(repo)  # the pin includes the shared runtime
    library.write_bytes(b"synthetic shared runtime, patched")
    refuse_sampling(monkeypatch)
    with pytest.raises(ProtocolError, match="canonical verification environment"):
        evaluator.evaluate(repo, SUITE, "tune")
    assert not (repo / "results").exists()


@pytest.mark.parametrize("fault", ["loader-query", "missing-library", "missing-binary"])
def test_unidentifiable_interpreter_fails_closed(repo, monkeypatch, tmp_path, fault):
    fixtures.prepare_prereg(repo)
    if fault == "loader-query":

        def unavailable():
            raise ValueError("cannot identify the loaded Python DLL")

        monkeypatch.setattr(runtime, "_loaded_images", unavailable)
    elif fault == "missing-library":
        missing = tmp_path / "gone" / "libpython3.11.so.1.0"
        monkeypatch.setattr(runtime, "_loaded_images", lambda: [str(missing)])
    else:
        missing = tmp_path / "python3.11"
        monkeypatch.setattr(runtime, "_python_executable_path", lambda: missing)
    refuse_sampling(monkeypatch)
    with pytest.raises(ValueError, match="cannot identify"):
        evaluator.evaluate(repo, SUITE, "tune")
    assert not (repo / "results").exists()


def test_policy_v1_manifests_are_refused(repo):
    fixtures.prepare_prereg(repo)
    manifest = verify_payloads(evaluator.evaluate(repo, SUITE, "tune"))
    current = manifest["verification_environment"]
    legacy = {
        key: value
        for key, value in current.items()
        if key in ("python_implementation", "python_version")
        or not key.startswith("python_")
    }
    for environment in (
        {**legacy, "policy": "fusionmind-verification-v1"},
        {**current, "policy": "fusionmind-verification-v1"},
    ):
        with pytest.raises(ProtocolError, match="verification environment provenance"):
            validate_manifest({**manifest, "verification_environment": environment})
