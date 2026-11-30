"""Git-backed protocol guards and append-only held-out attempt records."""

import json
import os
import re
import subprocess
import tomllib
from dataclasses import dataclass, field
from datetime import UTC, datetime
from hashlib import sha1, sha256
from pathlib import Path
from typing import TYPE_CHECKING
from weakref import WeakKeyDictionary, WeakSet

from .config import canonical_json, canonical_sha256, parse_tier1_config
from .parameters import ConfigError
from .runtime import verification_environment
from .scenarios.suite import Family, Suite, identifier, load_suite, parse_suite
from .sim.inputs import TUNE_SPLIT_ID, EpisodeKey

if TYPE_CHECKING:
    from .tuning.nominal import NominalResult
    from .tuning.workflow import TuningSettings

FROZEN_CODE = ("src/fusionmind", "pyproject.toml", "requirements-lock.txt")


class ProtocolError(ConfigError):
    """The requested operation is outside the recorded protocol."""


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        check=False,
        env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_OPTIONAL_LOCKS": "0"},
    )
    if result.returncode:
        raise ProtocolError(
            f"git {' '.join(args)} failed: {result.stderr.decode(errors='replace').strip()}"
        )
    return result.stdout


def require_ancestor(root, older, newer):
    git(root, "merge-base", "--is-ancestor", older, newer)


def _commit_id(root, ref):
    return git(root, "rev-parse", "--verify", f"{ref}^{{commit}}").decode().strip()


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def utc_now():
    return datetime.now(UTC).isoformat()


def _relative_file(root, name):
    path = root / name
    if (
        not isinstance(name, str)
        or Path(name).as_posix() != name
        or Path(name).is_absolute()
        or ".." in Path(name).parts
        or path.resolve() != root.resolve() / name
    ):
        raise ProtocolError(f"unsafe repository path: {name!r}")
    return path


def _matches_commit(root, name, ref):
    path = _relative_file(root, name)
    try:
        payload = path.read_bytes()
    except OSError as exc:
        raise ProtocolError(f"missing committed artifact: {name}") from exc
    if payload != git(root, "show", f"{ref}:{name}"):
        raise ProtocolError(f"{name} does not match {ref}")
    return payload


def _read_tagged_lock(root, suite, suffix, tag, head):
    name = f"protocol/{suite.version}.{suffix}.toml"
    require_ancestor(root, tag, head)
    current = _matches_commit(root, name, head)
    if current != git(root, "show", f"{tag}:{name}"):
        raise ProtocolError(f"{name} does not match {tag}")
    return name, digest(current), tomllib.loads(current.decode())


@dataclass(frozen=True, eq=False)
class Authorization:
    protocol_lock: str | None = None
    protocol_hash: str | None = None
    gains_lock: str | None = None
    gains_hash: str | None = None
    gains: dict | None = None
    budget_used: dict[str, int] | None = None
    code_commit: str | None = None
    tune_access: "TuneAccess | None" = field(default=None, repr=False)


@dataclass(frozen=True)
class FrozenScope:
    root: Path
    head: str
    prereg_commit: str
    prereg_hash: str
    environment_sha256: str


@dataclass(frozen=True, eq=False)
class TuneAccess:
    """Process-local capability for one registered batch and purpose."""

    suite: Suite
    batch: tuple[tuple[Family, EpisodeKey], ...]
    ratio: int
    settings: "TuningSettings"
    b1: "NominalResult"
    controller_sha256: str
    config_hashes: tuple[tuple[str, str], ...]
    frozen_files: tuple[tuple[str, str], ...]
    scope: FrozenScope
    purpose: str


_issued_tune_access: WeakSet[TuneAccess] = WeakSet()


def require_tune_access(access: TuneAccess | None, *, purpose=None) -> TuneAccess:
    if (
        type(access) is not TuneAccess
        or access not in _issued_tune_access
        or (purpose is not None and access.purpose != purpose)
    ):
        raise ProtocolError(
            "protected tune batch requires a verified tuning capability"
        )
    return access


def _issue_tune_access(scope, suite_version, purpose):
    from .evaluator import _tuning_batch, load_blocks
    from .tuning.nominal import nominal_gains
    from .tuning.workflow import CONTROLLERS, TuningSettings

    files = _frozen_tuning_files(scope.root, scope.prereg_commit, suite_version)
    suite, params, controllers, experiment = _parse_tuning_files(files)
    (block,) = load_blocks(experiment, suite, "tune")
    if set(block.controllers) != set(CONTROLLERS):
        raise ConfigError("T-tune must include exactly B2, C, C_nom and B1")
    settings = TuningSettings.read(controllers.get("tuning", {}))
    access = TuneAccess(
        suite,
        tuple(_tuning_batch(suite, block, controllers["tuning"])),
        params["N"].value,
        settings,
        nominal_gains(settings.nominal, dt=params["dt"].value),
        canonical_sha256(controllers),
        (
            ("parameters", params.sha256),
            ("controllers", canonical_sha256(controllers)),
            ("experiments", canonical_sha256(experiment)),
        ),
        tuple(
            (path, digest(files[label]))
            for label, path in config_paths(suite_version).items()
        ),
        scope,
        purpose,
    )
    _issued_tune_access.add(access)
    return access


@dataclass(frozen=True, eq=False)
class TestAccess:
    """Access to the registered test keys during one recorded attempt."""

    suite: Suite
    families: tuple[Family, ...]


@dataclass(frozen=True)
class _TestRegistration:
    scope: FrozenScope
    gains_commit: str
    gains_hash: str
    access: TestAccess


_test_registrations: WeakKeyDictionary[Authorization, _TestRegistration] = (
    WeakKeyDictionary()
)
_active_test_access: WeakSet[TestAccess] = WeakSet()


def require_test_sample(access, scenario, key, suite_seed):
    if type(access) is not TestAccess or access not in _active_test_access:
        raise ProtocolError("held-out sampling requires an active registered attempt")
    suite = access.suite
    if (
        (key.suite_version, key.split_id, suite_seed)
        != (suite.version, suite.test_split_id, suite.suite_seed)
        or key.sample_index >= dict(suite.samples)["test"]
        or not any(
            family.scenario is scenario and key.scenario_index == family.index
            for family in access.families
        )
    ):
        raise ProtocolError(
            "sample does not match the registered test split and schedule"
        )


def config_paths(version):
    return {
        "suite": f"configs/suites/{version}.toml",
        "parameters": "configs/parameters/tier1.toml",
        "controllers": "configs/controllers/tier1.toml",
        "experiments": f"configs/experiments/{version}.toml",
    }


def _frozen_tuning_files(root, ref, version):
    return {
        label: git(root, "show", f"{ref}:{path}")
        for label, path in config_paths(version).items()
    }


def _parse_tuning_files(files):
    params = parse_tier1_config(files["parameters"])
    return (
        parse_suite(files["suite"], params),
        params,
        tomllib.loads(files["controllers"].decode()),
        tomllib.loads(files["experiments"].decode()),
    )


def _verify_prereg(root, suite, config_names, head, prereg_commit=None):
    prereg_tag = prereg_commit or f"refs/tags/{suite.version}-prereg"
    prereg, prereg_hash, lock = _read_tagged_lock(
        root, suite, "prereg", prereg_tag, head
    )
    if (
        lock.get("suite_version"),
        lock.get("suite_seed"),
        lock.get("test_split_id"),
    ) != (suite.version, suite.suite_seed, suite.test_split_id):
        raise ProtocolError("preregistered suite and split identity mismatch")
    frozen = lock.get("files", {})
    if not set(config_names) <= frozen.keys():
        raise ProtocolError("prereg lock does not cover every required configuration")
    _environment_pin(lock)
    for name, expected in frozen.items():
        if (
            digest(_matches_commit(root, name, head)) != expected
            or digest(git(root, "show", f"{prereg_tag}:{name}")) != expected
        ):
            raise ProtocolError(f"prereg hash mismatch: {name}")
    code = lock.get("code_commit", "")
    if not re.fullmatch(r"[0-9a-f]{40}", code):
        raise ProtocolError("prereg lock requires a full code commit SHA")
    require_ancestor(root, code, prereg_tag)
    for ref in (prereg_tag, head):
        if git(
            root,
            "diff",
            "--name-only",
            code,
            ref,
            "--",
            *FROZEN_CODE,
        ):
            raise ProtocolError(
                "frozen evaluation code or dependency configuration has changed"
            )
    return prereg, prereg_hash, lock


def _environment_pin(lock):
    expected = lock.get("verification_environment_sha256")
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ProtocolError("prereg lock requires verification_environment_sha256")
    return expected


def verify_frozen(root):
    """Validate the active preregistration in CI, where HEAD can be detached."""
    if not git(root, "tag", "--merged", "HEAD", "--list", "*-prereg").strip():
        return
    tag = (
        git(root, "describe", "--tags", "--match", "*-prereg", "--abbrev=0", "HEAD")
        .decode()
        .strip()
    )
    version = identifier(tag.removesuffix("-prereg"))
    paths = config_paths(version)
    suite = load_suite(root / paths["suite"], root / paths["parameters"])
    if suite.version != version:
        raise ProtocolError("suite version must match the preregistration tag")
    _verify_prereg(root, suite, paths.values(), "HEAD")


def _check_test_split_reuse(root: Path, suite: Suite, prereg: str) -> None:
    for path in sorted((root / "protocol").glob("*.prereg.toml")):
        if path == root / prereg:
            continue
        other = tomllib.loads(path.read_text(encoding="utf-8"))
        if (
            type(other.get("test_split_id")) is int
            and other["test_split_id"] == suite.test_split_id
        ):
            raise ProtocolError("test split_id already appears in another prereg lock")

    lineage = re.fullmatch(r"(.+)-v[1-9][0-9]*", suite.version)
    if lineage is None:
        return
    prefix = f"{lineage[1]}-v"
    for tag in git(root, "tag", "--list", f"{prefix}*-prereg").decode().splitlines():
        version = tag.removesuffix("-prereg")
        if version == suite.version or not re.fullmatch(
            rf"{re.escape(prefix)}[1-9][0-9]*", version
        ):
            continue
        try:
            payload = git(
                root,
                "show",
                f"refs/tags/{tag}^{{commit}}:protocol/{version}.prereg.toml",
            )
            historical = tomllib.loads(payload.decode())
        except (ProtocolError, UnicodeDecodeError, tomllib.TOMLDecodeError):
            continue
        if (
            historical.get("suite_version") == version
            and type(historical.get("test_split_id")) is int
            and historical["test_split_id"] == suite.test_split_id
        ):
            raise ProtocolError(
                f"test split_id already appears in historical prereg lock at {tag}"
            )


def _protected_head(root, split, *, staging=None):
    scope = (
        ()
        if staging is None
        else ("--", ".", f":(exclude,literal){staging.relative_to(root).as_posix()}")
    )
    if git(root, "status", "--porcelain", "--untracked-files=all", *scope):
        raise ProtocolError(f"{split} requires a clean working tree")
    if git(root, "branch", "--show-current").strip() != b"main":
        raise ProtocolError(f"{split} requires main")
    return _commit_id(root, "HEAD")


def _registered_scope(root, suite, split, config_names, *, staging=None):
    head = _protected_head(root, split, staging=staging)
    prereg_commit = _commit_id(root, f"refs/tags/{suite.version}-prereg")
    required_configs = set(config_paths(suite.version).values()).union(config_names)
    prereg, prereg_hash, lock = _verify_prereg(
        root, suite, required_configs, head, prereg_commit
    )
    scope = FrozenScope(root, head, prereg_commit, prereg_hash, _environment_pin(lock))
    _check_verification_environment(scope.environment_sha256)
    return scope, prereg


def _tune_is_open(root, version):
    if git(root, "tag", "--list", f"{version}-gains").strip():
        raise ProtocolError(f"tune is closed after {version}-gains")


def authorize(root: Path, suite: Suite, split: str, config_names) -> Authorization:
    if split == "dev":
        return Authorization()
    if split not in ("tune", "test"):
        raise ProtocolError("unknown split")
    root = root.resolve()
    config_names = tuple(config_names)
    scope, prereg = _registered_scope(root, suite, split, config_names)
    if split == "tune":
        _tune_is_open(root, suite.version)
        _verify_tuning_runtime(root, scope.head)
        access = _issue_tune_access(scope, suite.version, "evaluate")
        if access.suite != suite:
            raise ProtocolError(
                "tuning suite differs from the authorized configuration"
            )
        return Authorization(
            prereg, scope.prereg_hash, code_commit=scope.head, tune_access=access
        )

    from .evaluator import load_blocks

    frozen_suite, _, _, experiment = _parse_tuning_files(
        _frozen_tuning_files(root, scope.prereg_commit, suite.version)
    )
    if suite != frozen_suite:
        raise ProtocolError("test suite differs from the authorized configuration")
    if "test" not in dict(suite.samples):
        raise ConfigError("test sample count is pending")
    family_names = {
        name
        for block in load_blocks(experiment, suite, "test")
        for name in block.families
    }
    families = tuple(
        family for family in suite.families if family.scenario.id in family_names
    )
    _check_test_split_reuse(root, suite, prereg)
    gains_tag = f"refs/tags/{suite.version}-gains"
    gains_commit = _commit_id(root, gains_tag)
    require_ancestor(root, scope.prereg_commit, gains_commit)
    gains_path, gains_hash, gains_lock = _read_tagged_lock(
        root, suite, "gains", gains_commit, scope.head
    )
    if gains_lock.get("protocol_hash") != scope.prereg_hash:
        raise ProtocolError("gains lock refers to a different prereg hash")
    budget = verify_tuning_ancestry(
        root, suite.version, scope.prereg_hash, gains_commit, gains_lock, scope.head
    )
    if (
        _registered_scope(root, suite, "test", config_names)[0] != scope
        or _commit_id(root, gains_tag) != gains_commit
    ):
        raise ProtocolError("test authorization changed during tuning replay")
    authorization = Authorization(
        prereg,
        scope.prereg_hash,
        gains_path,
        gains_hash,
        gains_lock["gains"],
        budget,
        scope.head,
    )
    _test_registrations[authorization] = _TestRegistration(
        scope, gains_commit, gains_hash, TestAccess(suite, families)
    )
    return authorization


def _check_verification_environment(expected, recorded=None):
    current = verification_environment()
    if canonical_sha256(current) != expected or (
        recorded is not None and current != recorded
    ):
        raise ProtocolError(
            "execution environment differs from the canonical verification environment"
        )
    return current


def verify_tuning_publication(root, access, manifest, staging):
    access = require_tune_access(access, purpose="evaluate")
    suite = access.suite
    scope, prereg = _registered_scope(root, suite, "tune", (), staging=staging)
    _tune_is_open(root, suite.version)
    _verify_tuning_runtime(root, scope.head)
    current = _issue_tune_access(scope, suite.version, "evaluate")
    if vars(access) != vars(current):
        raise ProtocolError(
            "tuning capability differs from the frozen publication scope"
        )
    if (
        manifest["code_commit"] != scope.head
        or manifest["protocol_lock"] != prereg
        or manifest["protocol_hash"] != scope.prereg_hash
        or manifest["suite_version"] != suite.version
        or manifest["config_hashes"] != dict(access.config_hashes)
        or manifest["suite_hash"] != suite.sha256
        or manifest["suite_seed"] != suite.suite_seed
        or manifest["split_id"] != TUNE_SPLIT_ID
        or manifest["frozen_config_sha256"] != dict(access.frozen_files)
        or canonical_sha256(manifest["verification_environment"])
        != scope.environment_sha256
    ):
        raise ProtocolError("tuning manifest differs from the frozen publication scope")


def verify_tuning_ancestry(
    root, suite_version, prereg_hash, gains_tag, gains_lock, end_ref
):
    from .tuning.workflow import CONTROLLERS, TUNERS

    if gains_lock.get("protocol_hash") != prereg_hash:
        raise ProtocolError("gains lock refers to a different prereg hash")
    manifests = gains_lock.get("tuning_manifests", {})
    if len(manifests) != 1 or set(gains_lock.get("gains", {})) != set(CONTROLLERS):
        raise ProtocolError(
            "gains lock requires one joint tuning manifest and all four selected gains"
        )
    name, expected = next(iter(manifests.items()))
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ProtocolError("gains lock requires a tuning manifest SHA-256")
    _, summary = _verify_committed_tuning(
        root,
        suite_version,
        name,
        gains_tag,
        end_ref,
        prereg_hash=prereg_hash,
        manifest_hash=expected,
        gains=gains_lock["gains"],
    )
    return {tuner: summary[tuner]["budget_used"] for tuner in TUNERS}


def _verify_tuning_runtime(root, code_commit):
    """Bind the trusted local interpreter's package sources to the frozen tree."""
    from .provenance import runtime_identity

    runtime = runtime_identity()
    lock = git(root, "show", f"{code_commit}:requirements-lock.txt").decode()
    for package in ("numpy", "pandas"):
        pins = re.findall(rf"(?m)^{package}==([^\s;]+)$", lock)
        if pins != [runtime["packages"][package]]:
            raise ProtocolError(f"tuning requires the frozen {package} version")
    project = tomllib.loads(git(root, "show", f"{code_commit}:pyproject.toml").decode())
    if runtime["packages"]["fusionmind"] != project["project"][
        "version"
    ] or not runtime["python"].startswith("3.11."):
        raise ProtocolError("tuning requires the frozen package and Python 3.11")
    entries = git(root, "ls-tree", "-r", "-z", code_commit, "--", FROZEN_CODE[0])
    recorded = {}
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        metadata, name = entry.decode().split("\t", 1)
        mode, kind, blob_id = metadata.split()
        relative = Path(name).relative_to(FROZEN_CODE[0])
        if relative.suffix == ".py":
            if mode not in ("100644", "100755") or kind != "blob":
                raise ProtocolError(
                    "frozen simulator requires regular Python source files"
                )
            recorded[relative] = blob_id
    source = Path(__file__).resolve().parent
    actual = {}
    for path in source.rglob("*.py"):
        relative = path.relative_to(source)
        if path.resolve() != source / relative:
            raise ProtocolError("active simulator contains a linked Python source file")
        # Git normalizes LF text. CPython also reads CRLF source with universal newlines.
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        actual[relative] = sha1(
            f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False
        ).hexdigest()
    if not recorded or actual != recorded:
        raise ProtocolError(
            "active simulator sources do not match the frozen code commit"
        )
    return runtime


def _verify_committed_tuning(
    root,
    suite_version,
    name,
    evidence_ref,
    end_ref,
    *,
    prereg_hash=None,
    manifest_hash=None,
    gains=None,
):
    from .evaluator import _replay_tuning
    from .provenance import validate_manifest
    from .tuning.workflow import (
        CITATION_REGISTER,
        TUNERS,
        verified_method_sources,
        verify_tuning_payload,
    )

    identifier(suite_version)
    prereg_tag = f"refs/tags/{suite_version}-prereg"
    prereg_ref = _commit_id(root, prereg_tag)
    evidence_ref = _commit_id(root, evidence_ref)
    end_ref = _commit_id(root, end_ref)
    require_ancestor(root, prereg_ref, evidence_ref)
    require_ancestor(root, evidence_ref, end_ref)
    parts = name.split("/")
    if (
        len(parts) != 5
        or parts[:3] != ["results", suite_version, "tune"]
        or parts[-1] != "manifest.json"
    ):
        raise ProtocolError("invalid tuning manifest path")
    _relative_file(root, name)
    payload = git(root, "show", f"{evidence_ref}:{name}")
    if payload != git(root, "show", f"{end_ref}:{name}") or (
        manifest_hash is not None and digest(payload) != manifest_hash
    ):
        raise ProtocolError(
            "tuning manifest does not match committed evidence or gains lock"
        )
    manifest = json.loads(payload)
    validate_manifest(manifest)
    if name != f"results/{suite_version}/tune/{manifest['run_id']}/manifest.json":
        raise ProtocolError("tuning manifest path does not match its run ID")

    prereg_path = f"protocol/{suite_version}.prereg.toml"
    registered = git(root, "show", f"{prereg_ref}:{prereg_path}")
    registered_hash = digest(registered)
    if (prereg_hash is not None and registered_hash != prereg_hash) or (
        git(root, "show", f"{end_ref}:{prereg_path}") != registered
    ):
        raise ProtocolError("tuning preregistration hash mismatch")
    lock = tomllib.loads(registered.decode())
    paths = config_paths(suite_version)
    files = _frozen_tuning_files(root, prereg_ref, suite_version)
    frozen_hashes = {path: digest(files[label]) for label, path in paths.items()}
    if not frozen_hashes.keys() <= lock["files"].keys():
        raise ProtocolError("prereg tag files do not match their frozen hashes")
    for path, sha in lock["files"].items():
        _relative_file(root, path)
        if any(
            digest(git(root, "show", f"{ref}:{path}")) != sha
            for ref in (prereg_ref, end_ref)
        ):
            raise ProtocolError(
                f"prereg tag files do not match their frozen hashes: {path}"
            )
    suite, params, controllers, experiment = _parse_tuning_files(files)
    if (suite.version, suite.suite_seed, suite.test_split_id) != (
        suite_version,
        lock["suite_seed"],
        lock["test_split_id"],
    ) or lock["suite_version"] != suite_version:
        raise ProtocolError("frozen suite and preregistered split identities disagree")
    if (
        manifest["protocol_hash"] != registered_hash
        or manifest["split"] != "tune"
        or manifest["suite_version"] != suite_version
        or manifest["protocol_lock"] != prereg_path
        or manifest["code_dirty"] is not False
        or manifest["split_id"] != TUNE_SPLIT_ID
        or manifest["suite_seed"] != lock["suite_seed"]
        or manifest["test_split_identity"]
        != {"suite_seed": lock["suite_seed"], "split_id": lock["test_split_id"]}
        or manifest["suite_hash"] != suite.sha256
        or manifest["config_hashes"]
        != {
            "parameters": params.sha256,
            "controllers": canonical_sha256(controllers),
            "experiments": canonical_sha256(experiment),
        }
        or manifest["u_init_rules"]
        != {
            family.scenario.id: family.scenario.u_init_rule for family in suite.families
        }
        or manifest["blocks"] != ["T-tune"]
        or manifest.get("evidence_status") != "tune split · diagnostic · not evidence"
        or manifest["frozen_config_sha256"] != frozen_hashes
    ):
        raise ProtocolError("invalid tuning manifest provenance")
    code_commit = manifest.get("code_commit", "")
    frozen_code = lock.get("code_commit", "")
    if any(
        not re.fullmatch(r"[0-9a-f]{40}", ref) for ref in (code_commit, frozen_code)
    ):
        raise ProtocolError("tuning and preregistration require full code commit SHAs")
    require_ancestor(root, frozen_code, prereg_ref)
    require_ancestor(root, prereg_ref, code_commit)
    registry = git(root, "show", f"{code_commit}:{CITATION_REGISTER}")
    expected_sources = verified_method_sources(
        controllers["sources"], tomllib.loads(registry.decode())
    )
    if (
        manifest["citation_register_sha256"] != digest(registry)
        or manifest["sources"] != expected_sources
    ):
        raise ProtocolError("tuning source provenance does not match the run commit")
    if any(
        digest(git(root, "show", f"{code_commit}:{path}")) != sha
        for path, sha in lock["files"].items()
    ):
        raise ProtocolError("tuning commit does not match the frozen settings")
    if any(
        git(root, "diff", "--name-only", frozen_code, ref, "--", *FROZEN_CODE)
        for ref in (prereg_ref, code_commit, end_ref)
    ):
        raise ProtocolError("tuning commit does not match frozen evaluation code")
    introductions = (
        git(
            root,
            "log",
            "--full-history",
            "--no-renames",
            "--diff-filter=A",
            "--format=%H",
            evidence_ref,
            "--",
            name,
        )
        .decode()
        .splitlines()
    )
    if len(introductions) != 1:
        raise ProtocolError("tuning evidence requires one original publication commit")
    (tuning_commit,) = introductions
    require_ancestor(root, code_commit, tuning_commit)
    require_ancestor(root, tuning_commit, evidence_ref)
    if git(root, "show", f"{tuning_commit}:{name}") != payload:
        raise ProtocolError("tuning manifest differs from its original publication")
    artifacts = {}
    for filename, sha in manifest["payload_sha256"].items():
        path = Path(name).with_name(filename).as_posix()
        blob = git(root, "show", f"{tuning_commit}:{path}")
        if (
            digest(blob) != sha
            or git(root, "show", f"{evidence_ref}:{path}") != blob
            or git(root, "show", f"{end_ref}:{path}") != blob
        ):
            raise ProtocolError(f"tuning payload hash or history mismatch: {filename}")
        artifacts[filename] = blob
    try:
        summary = verify_tuning_payload(
            manifest,
            artifacts["candidates.csv"],
            artifacts["summary.json"],
            source_settings=controllers["tuning"],
        )
    except (ValueError, TypeError, KeyError) as exc:
        raise ProtocolError(str(exc)) from exc
    if gains is not None:
        if any(not summary[tuner]["selection_is_finite"] for tuner in TUNERS):
            raise ProtocolError("gains freeze requires finite selected objectives")
        if canonical_json(gains) != canonical_json(manifest["gains"]):
            raise ProtocolError("gains lock does not match the logged selected gains")
    runtime = _verify_tuning_runtime(root, code_commit)
    if manifest["packages"] != runtime["packages"]:
        raise ProtocolError("tuning manifest packages differ from the frozen runtime")
    expected_environment = _environment_pin(lock)
    _check_verification_environment(
        expected_environment, manifest["verification_environment"]
    )
    scope = FrozenScope(
        root.resolve(), code_commit, prereg_ref, registered_hash, expected_environment
    )
    access = _issue_tune_access(scope, suite_version, "replay")
    _replay_tuning(access, manifest, artifacts)
    return manifest, summary


def verify_gains_candidate(root: Path, path: Path) -> None:
    """Check a proposed gains lock against committed tuning evidence without writing it."""
    lock = tomllib.loads(path.read_text(encoding="utf-8"))
    names = list(lock.get("tuning_manifests", {}))
    parts = names[0].split("/") if len(names) == 1 else []
    if len(parts) != 5 or (parts[0], parts[2], parts[-1]) != (
        "results",
        "tune",
        "manifest.json",
    ):
        raise ProtocolError("gains preview requires one joint tuning manifest")
    version = identifier(parts[1])
    head = _commit_id(root, "HEAD")
    tag = f"refs/tags/{version}-prereg"
    prereg = git(root, "show", f"{tag}:protocol/{version}.prereg.toml")
    published = _published_gains(root, version, head)
    ref = head
    if published is not None:
        ref, registered = published
        if lock != registered:
            raise ProtocolError("gains draft differs from the existing gains tag")
    verify_tuning_ancestry(root, version, digest(prereg), ref, lock, head)


def _published_gains(root, suite_version, head):
    tag = f"{suite_version}-gains"
    if not git(root, "tag", "--list", tag).strip():
        return None
    ref = _commit_id(root, f"refs/tags/{tag}")
    lock_path = f"protocol/{suite_version}.gains.toml"
    lock = git(root, "show", f"{ref}:{lock_path}")
    if lock != git(root, "show", f"{head}:{lock_path}"):
        raise ProtocolError("gains lock differs from its tag")
    return ref, tomllib.loads(lock.decode())


def verify_replay_tuning(root: Path, run: Path) -> str:
    """Verify a committed tuning run without publishing data or registering an attempt."""
    root = root.resolve()
    manifest_path = run.absolute() / "manifest.json"
    if not manifest_path.is_relative_to(root):
        raise ProtocolError("replay requires a committed tune run in this repository")
    name = manifest_path.relative_to(root).as_posix()
    parts = name.split("/")
    if len(parts) != 5 or parts[0] != "results" or parts[2] != "tune":
        raise ProtocolError("replay requires a committed tune run in this repository")
    suite_version = identifier(parts[1])
    head = _commit_id(root, "HEAD")
    manifest = json.loads(_matches_commit(root, name, head))
    for filename in ("candidates.csv", "summary.json"):
        _matches_commit(root, Path(name).with_name(filename).as_posix(), head)
    published = _published_gains(root, suite_version, head)
    if published is not None:
        ref, gains_lock = published
        if set(gains_lock.get("tuning_manifests", {})) != {name}:
            raise ProtocolError(
                "run is not the tuning evidence registered at the gains tag"
            )
        verify_tuning_ancestry(
            root, suite_version, manifest["protocol_hash"], ref, gains_lock, head
        )
    else:
        _verify_committed_tuning(root, suite_version, name, head, head)
    return manifest["run_id"]


def _append_attempt(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as stream:
        stream.write(canonical_json(record) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())


@dataclass(frozen=True)
class Attempt:
    path: Path
    id: str
    previous_hashes: frozenset[str]
    test_access: TestAccess

    def close_sampling(self):
        _active_test_access.discard(self.test_access)

    def verify_inputs(self, inputs_hash):
        if self.previous_hashes and self.previous_hashes != {inputs_hash}:
            raise ProtocolError(
                "rerun inputs do not match the previously recorded hash"
            )

    def complete(self, run_id, inputs_hash, payload_hashes):
        self.close_sampling()
        self.verify_inputs(inputs_hash)
        _append_attempt(
            self.path,
            {
                "attempt_id": self.id,
                "status": "completed",
                "created_utc": utc_now(),
                "run_id": run_id,
                "episode_inputs_sha256": inputs_hash,
                "payload_sha256": payload_hashes,
            },
        )


def start_attempt(root, suite, authorization, *, rerun, deviation):
    registration = (
        _test_registrations.get(authorization)
        if type(authorization) is Authorization
        else None
    )
    if registration is None or registration.access.suite is not suite:
        raise ProtocolError("held-out attempt requires registered test authorization")
    root = root.resolve()
    scope, prereg = _registered_scope(root, suite, "test", ())
    gains_commit = _commit_id(root, f"refs/tags/{suite.version}-gains")
    _, gains_hash, gains_lock = _read_tagged_lock(
        root, suite, "gains", gains_commit, scope.head
    )
    if (scope, gains_commit, gains_hash) != (
        registration.scope,
        registration.gains_commit,
        registration.gains_hash,
    ) or canonical_json(authorization.gains) != canonical_json(gains_lock["gains"]):
        raise ProtocolError("test authorization changed before attempt registration")
    _check_test_split_reuse(root, suite, prereg)
    name = f"results/{suite.version}/test/ATTEMPTS.jsonl"
    path = _relative_file(root, name)
    previous = (
        [json.loads(line) for line in path.read_bytes().splitlines()]
        if path.exists()
        else []
    )
    starts = [row for row in previous if row.get("status") == "started"]
    if previous and not rerun:
        raise ProtocolError("earlier attempt exists; rerun requires a logged deviation")
    if rerun:
        if not previous or not deviation:
            raise ProtocolError(
                "rerun requires an earlier attempt and a logged deviation"
            )
        identifier(deviation)
        log = (root / "docs/RESEARCH_LOG.md").read_text(encoding="utf-8")
        if not re.search(
            rf"^#{{2,6}}[^\S\n]+[^\n]*\bDeviation[^\S\n]+`?{re.escape(deviation)}`?(?:\s|$|[:—])",
            log,
            re.MULTILINE | re.IGNORECASE,
        ):
            raise ProtocolError("deviation ID must name a RESEARCH_LOG deviation entry")
    elif deviation is not None:
        raise ProtocolError("--deviation requires --rerun")
    for row in starts:
        if (row.get("protocol_hash"), row.get("gains_hash")) != (
            authorization.protocol_hash,
            authorization.gains_hash,
        ):
            raise ProtocolError("rerun must use the original locks")
    attempt_id = f"{suite.version}/test/attempt-{len(starts) + 1}"
    _append_attempt(
        path,
        {
            "attempt_id": attempt_id,
            "status": "started",
            "created_utc": utc_now(),
            "suite_seed": suite.suite_seed,
            "split_id": suite.test_split_id,
            "protocol_hash": authorization.protocol_hash,
            "gains_hash": authorization.gains_hash,
            "deviation": deviation,
        },
    )
    attempt = Attempt(
        path,
        attempt_id,
        frozenset(
            row["episode_inputs_sha256"]
            for row in previous
            if row.get("episode_inputs_sha256")
        ),
        registration.access,
    )
    del _test_registrations[authorization]
    _active_test_access.add(attempt.test_access)
    return attempt
