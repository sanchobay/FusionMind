"""Write and verify an evaluation run and its schema-v3 manifest."""

import json
import platform
import shutil
import tempfile
import tomllib
from importlib.metadata import version
from pathlib import Path

from .config import canonical_json, canonical_sha256
from .protocol import (
    ProtocolError,
    digest,
    git,
    require_ancestor,
    utc_now,
    verify_tuning_ancestry,
)


def validate_manifest(manifest):
    required = {
        "schema_version",
        "run_id",
        "suite_version",
        "suite_hash",
        "split",
        "split_id",
        "test_split_identity",
        "config_hashes",
        "code_commit",
        "code_dirty",
        "blocks",
        "budget_used",
        "python",
        "platform",
        "packages",
        "created_utc",
        "suite_seed",
        "episode_inputs_sha256",
        "payload_sha256",
        "u_init_rules",
        "gains",
        "summary_settings",
        "protocol_lock",
        "protocol_hash",
        "gains_lock",
        "gains_hash",
        "attempt_id",
    }
    if not required <= manifest.keys() or manifest["schema_version"] != "3":
        raise ProtocolError("invalid schema-v3 manifest")
    flags = tuple(
        manifest[key] is not None
        for key in (
            "protocol_lock",
            "protocol_hash",
            "gains_lock",
            "gains_hash",
            "attempt_id",
        )
    )
    if flags != {
        "dev": (False,) * 5,
        "tune": (True, True, False, False, False),
        "test": (True,) * 5,
    }.get(manifest["split"]):
        raise ProtocolError("manifest lock fields do not match its split")
    if set(manifest["payload_sha256"]) != {"episodes.csv", "summary.json"}:
        raise ProtocolError("manifest must hash episodes.csv and summary.json")


def write_run(root, metadata, episodes, summary):
    created = utc_now()
    run_id = f"{metadata['suite_version']}__{metadata['split']}__{canonical_sha256((created, metadata))[:16]}"
    payloads = {
        "episodes.csv": episodes,
        "summary.json": canonical_json(summary) + b"\n",
    }
    manifest = {
        **metadata,
        "schema_version": "3",
        "run_id": run_id,
        "code_commit": git(root, "rev-parse", "HEAD").decode().strip(),
        "code_dirty": metadata["split"] == "dev"
        and bool(git(root, "status", "--porcelain", "--untracked-files=all")),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "created_utc": created,
        "packages": {name: version(name) for name in ("fusionmind", "numpy", "pandas")},
        "payload_sha256": {name: digest(payload) for name, payload in payloads.items()},
    }
    validate_manifest(manifest)
    parent = root / "results" / metadata["suite_version"] / metadata["split"]
    output = parent / run_id
    # Stage the whole missing subtree beside its destination for one atomic rename.
    anchor = parent
    while not anchor.exists():
        anchor = anchor.parent
    relative = output.relative_to(anchor)
    publish_name = relative.parts[0]
    staging = Path(tempfile.mkdtemp(prefix=".run-", dir=anchor))
    try:
        staged_run = staging / relative
        staged_run.mkdir(parents=True)
        for name, payload in payloads.items():
            (staged_run / name).write_bytes(payload)
        (staged_run / "manifest.json").write_bytes(canonical_json(manifest) + b"\n")
        if (anchor / publish_name).exists():
            raise ProtocolError(
                f"publication path already exists: {anchor / publish_name}"
            )
        (staging / publish_name).rename(anchor / publish_name)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return output, manifest


def verify_payloads(run):
    manifest = json.loads((run / "manifest.json").read_bytes())
    validate_manifest(manifest)
    for name, expected in manifest["payload_sha256"].items():
        if digest((run / name).read_bytes()) != expected:
            raise ProtocolError(f"payload hash mismatch: {name}")
    return manifest


def verify_ancestry(root, run):
    manifest = verify_payloads(run)
    if manifest["split"] != "test" or manifest["code_dirty"]:
        raise ProtocolError("ancestry verification requires a clean test-run manifest")
    suite = manifest["suite_version"]
    prereg, gains, results = (
        f"{suite}-{suffix}" for suffix in ("prereg", "gains", "results")
    )
    require_ancestor(root, prereg, gains)
    require_ancestor(root, gains, manifest["code_commit"])
    require_ancestor(root, manifest["code_commit"], results)
    for tag, prefix in ((prereg, "protocol"), (gains, "gains")):
        if (
            digest(git(root, "show", f"{tag}:{manifest[f'{prefix}_lock']}"))
            != manifest[f"{prefix}_hash"]
        ):
            raise ProtocolError(f"{prefix} lock hash does not match its tag")
    gains_lock = tomllib.loads(
        git(root, "show", f"{gains}:{manifest['gains_lock']}").decode()
    )
    if gains_lock.get("protocol_hash") != manifest["protocol_hash"]:
        raise ProtocolError("gains lock refers to a different prereg hash")
    verify_tuning_ancestry(
        root, suite, manifest["protocol_hash"], gains, gains_lock, results
    )
    path = run.resolve().relative_to(root.resolve())
    for name in (*manifest["payload_sha256"], "manifest.json"):
        if (
            git(root, "show", f"{results}:{(path / name).as_posix()}")
            != (run / name).read_bytes()
        ):
            raise ProtocolError(f"{name} differs from the results tag")
    journal = git(
        root, "show", f"{results}:{(path.parent / 'ATTEMPTS.jsonl').as_posix()}"
    )
    matching = [
        row
        for line in journal.splitlines()
        if (row := json.loads(line)).get("attempt_id") == manifest["attempt_id"]
    ]
    if [row.get("status") for row in matching] != ["started", "completed"] or any(
        matching[1].get(key) != manifest[key]
        for key in ("run_id", "episode_inputs_sha256", "payload_sha256")
    ):
        raise ProtocolError("results do not match a completed held-out attempt")
    if any(
        matching[0].get(key) != manifest[key]
        for key in ("suite_seed", "split_id", "protocol_hash", "gains_hash")
    ):
        raise ProtocolError(
            "attempt start does not match the manifest's locks and split"
        )
