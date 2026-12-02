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
    for name, value in environment["python_libraries"].items():
        assert runtime.is_python_library(Path("/lib") / name) and len(value) == 64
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
