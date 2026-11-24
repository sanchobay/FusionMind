"""Git-backed protocol guards and append-only held-out attempt records."""

import json
import os
import re
import subprocess
import tomllib
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

from .config import canonical_json
from .parameters import ConfigError, nonnegative_int
from .scenarios.suite import Suite, identifier, load_suite


class ProtocolError(ConfigError):
    """The requested operation is outside the recorded protocol."""


def git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, check=False
    )
    if result.returncode:
        raise ProtocolError(
            f"git {' '.join(args)} failed: {result.stderr.decode(errors='replace').strip()}"
        )
    return result.stdout


def require_ancestor(root, older, newer):
    git(root, "merge-base", "--is-ancestor", older, newer)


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


@dataclass(frozen=True)
class Authorization:
    protocol_lock: str | None = None
    protocol_hash: str | None = None
    gains_lock: str | None = None
    gains_hash: str | None = None
    gains: dict | None = None
    budget_used: dict[str, int] | None = None


def config_paths(version):
    return {
        "suite": f"configs/suites/{version}.toml",
        "parameters": "configs/parameters/tier1.toml",
        "controllers": "configs/controllers/tier1.toml",
        "experiments": f"configs/experiments/{version}.toml",
    }


def _verify_prereg(root, suite, config_names, head):
    prereg_tag = f"{suite.version}-prereg"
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
    for name, expected in frozen.items():
        if digest(_matches_commit(root, name, head)) != expected:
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
            "src/fusionmind",
            "pyproject.toml",
            "requirements-lock.txt",
        ):
            raise ProtocolError(
                "frozen evaluation code or dependency configuration has changed"
            )
    return prereg, prereg_hash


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


def authorize(root: Path, suite: Suite, split: str, config_paths) -> Authorization:
    if split == "dev":
        return Authorization()
    if split not in ("tune", "test"):
        raise ProtocolError("unknown split")
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ProtocolError(f"{split} requires a clean working tree")
    if git(root, "branch", "--show-current").strip() != b"main":
        raise ProtocolError(f"{split} requires main")
    head = git(root, "rev-parse", "HEAD").decode().strip()
    prereg, prereg_hash = _verify_prereg(root, suite, config_paths, head)
    prereg_tag = f"{suite.version}-prereg"

    if split == "tune":
        if git(root, "tag", "--list", f"{suite.version}-gains").strip():
            raise ProtocolError(f"tune is closed after {suite.version}-gains")
        return Authorization(prereg, prereg_hash)

    _check_test_split_reuse(root, suite, prereg)

    gains_tag = f"{suite.version}-gains"
    require_ancestor(root, prereg_tag, gains_tag)
    gains_path, gains_hash, gains_lock = _read_tagged_lock(
        root, suite, "gains", gains_tag, head
    )
    if gains_lock.get("protocol_hash") != prereg_hash:
        raise ProtocolError("gains lock refers to a different prereg hash")
    budget = verify_tuning_ancestry(
        root, suite.version, prereg_hash, gains_tag, gains_lock, head
    )
    return Authorization(
        prereg, prereg_hash, gains_path, gains_hash, gains_lock["gains"], budget
    )


def verify_tuning_ancestry(
    root, suite_version, prereg_hash, gains_tag, gains_lock, end_ref
):
    prereg_tag = f"{suite_version}-prereg"
    manifests = gains_lock.get("tuning_manifests", {})
    if not manifests or not gains_lock.get("gains"):
        raise ProtocolError("gains lock requires gains and tuning manifest hashes")
    budget = dict.fromkeys(("B2", "C", "C_nom"), 0)
    for name, expected in manifests.items():
        if not name.startswith(f"results/{suite_version}/tune/") or not name.endswith(
            "/manifest.json"
        ):
            raise ProtocolError("invalid tuning manifest path")
        _relative_file(root, name)
        payload = git(root, "show", f"{gains_tag}:{name}")
        if (
            payload != git(root, "show", f"{end_ref}:{name}")
            or digest(payload) != expected
        ):
            raise ProtocolError("tuning manifest does not match gains lock")
        manifest = json.loads(payload)
        if (
            manifest.get("protocol_hash") != prereg_hash
            or manifest.get("split") != "tune"
            or manifest.get("suite_version") != suite_version
            or manifest.get("gains_hash") is not None
            or manifest.get("code_dirty") is not False
        ):
            raise ProtocolError("invalid tuning manifest provenance")
        code_commit = manifest.get("code_commit", "")
        if not re.fullmatch(r"[0-9a-f]{40}", code_commit):
            raise ProtocolError("tuning manifest requires a full code commit SHA")
        require_ancestor(root, prereg_tag, code_commit)
        tuning_commit = (
            git(root, "log", "-1", "--format=%H", gains_tag, "--", name)
            .decode()
            .strip()
        )
        require_ancestor(root, manifest["code_commit"], tuning_commit)
        require_ancestor(root, tuning_commit, gains_tag)
        for controller, used in manifest.get("budget_used", {}).items():
            if controller not in budget:
                raise ProtocolError("unknown controller in tuning budget")
            budget[controller] += nonnegative_int(used, "tuning budget used")
    return budget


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

    def verify_inputs(self, inputs_hash):
        if self.previous_hashes and self.previous_hashes != {inputs_hash}:
            raise ProtocolError(
                "rerun inputs do not match the previously recorded hash"
            )

    def complete(self, run_id, inputs_hash, payload_hashes):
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
    if authorization.gains_hash is None or authorization.protocol_hash is None:
        raise ProtocolError("held-out attempt requires both authorized locks")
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
    return Attempt(
        path,
        attempt_id,
        frozenset(
            row["episode_inputs_sha256"]
            for row in previous
            if row.get("episode_inputs_sha256")
        ),
    )
