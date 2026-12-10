"""Write the G2b gains-lock draft from a committed tuning manifest. For the human operator only.

Run on `main` after the tuning results commit, with a clean tree. The output has the same layout as
the fixture in tests/test_evaluation_workflow.py (freeze_tuning_fixture). Then check it with
`python -m fusionmind.cli verify --gains-lock <draft>` (a protected, human-only command). This script
reads the manifest and writes one file; it runs nothing protected and does not commit or tag.

Usage (repository root, project venv):
    python wispo/g2-prep/tools/make_gains_draft.py results/tier1-v1/tune/<run_id>/manifest.json
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from fusionmind.protocol import digest


def git(*args: str) -> bytes:
    return subprocess.run(("git", *args), check=True, capture_output=True).stdout


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument(
        "--out", type=Path, default=Path("protocol/tier1-v1.gains.toml")
    )
    args = parser.parse_args(argv)
    relative = args.manifest.as_posix()
    payload = args.manifest.read_bytes()
    problems = []
    if git("status", "--porcelain", "--untracked-files=all").strip():
        problems.append("working tree is not clean")
    if git("show", f"HEAD:{relative}") != payload:
        problems.append(f"{relative} is not committed at HEAD")
    if args.out.exists():
        problems.append(f"{args.out} already exists")
    if problems:
        print("STOP:", "; ".join(problems), file=sys.stderr)
        return 1
    manifest = json.loads(payload)
    lines = [
        f'protocol_hash = "{manifest["protocol_hash"]}"',
        "[tuning_manifests]",
        f'"{relative}" = "{digest(payload)}"',
    ]
    for name, selected in manifest["gains"].items():
        lines.append(f"[gains.{name}]")
        lines.extend(f"{key} = {value!r}" for key, value in selected.items())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(("\n".join(lines) + "\n").encode())
    print("\n".join(lines))
    print(f"written: {args.out}. Next: verify --gains-lock {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
