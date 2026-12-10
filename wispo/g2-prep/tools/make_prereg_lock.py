"""Write protocol/<suite>.prereg.toml for G2 (TRD 7.5-7.6). For the human operator only.

Run on the recorded Mac, on `main`, with a clean tree, right after the commit that holds the final
configs. HEAD becomes `code_commit`. The lock has the same fields and layout as the fixture lock in
tests/test_evaluation_workflow.py (prepare_prereg). This script only writes one file; it does not
commit, tag or run anything protected.

Usage (repository root, project venv):
    python wispo/g2-prep/tools/make_prereg_lock.py [--suite tier1-v1] [--out PATH] [--also FILE ...]

--also adds more committed files to [files]. `verify --frozen` and every protected run then check
their hashes too (protocol._verify_prereg checks every entry of [files]). Proposed use: pin the
4-outcome rule, --also src/fusionmind_devanalysis/decision.py, which is outside FROZEN_CODE.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from fusionmind.config import canonical_sha256, parse_tier1_config
from fusionmind.protocol import config_paths, digest
from fusionmind.runtime import verification_environment
from fusionmind.scenarios.suite import parse_suite


def git(*args: str) -> bytes:
    return subprocess.run(("git", *args), check=True, capture_output=True).stdout


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", default="tier1-v1")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--also", action="append", default=[], metavar="FILE")
    args = parser.parse_args(argv)
    out = args.out or Path(f"protocol/{args.suite}.prereg.toml")
    problems = []
    if git("branch", "--show-current").strip() != b"main":
        problems.append("current branch is not main")
    if git("status", "--porcelain", "--untracked-files=all").strip():
        problems.append("working tree is not clean")
    if out.exists():
        problems.append(f"{out} already exists")
    paths = config_paths(args.suite)
    committed = {}
    for name in (*paths.values(), *args.also):
        blob = git("show", f"HEAD:{name}")
        if Path(name).read_bytes() != blob:
            problems.append(f"{name} differs from HEAD")
        committed[name] = blob
    if problems:
        print("STOP:", "; ".join(problems), file=sys.stderr)
        return 1
    params = parse_tier1_config(committed[paths["parameters"]])
    suite = parse_suite(committed[paths["suite"]], params)
    if suite.version != args.suite:
        print(f"STOP: suite file declares {suite.version}", file=sys.stderr)
        return 1
    head = git("rev-parse", "HEAD").decode().strip()
    pin = canonical_sha256(verification_environment())
    frozen = "\n".join(
        f'"{name}" = "{digest(blob)}"' for name, blob in committed.items()
    )
    text = (
        f'suite_version = "{suite.version}"\nsuite_seed = {suite.suite_seed}\n'
        f"test_split_id = {suite.test_split_id}\n"
        f'code_commit = "{head}"\n'
        f'verification_environment_sha256 = "{pin}"\n'
        f"[files]\n{frozen}\n"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(text.encode())
    print(text, end="")
    print(
        f"written: {out}. Check: the pin must equal the registered pin before you commit it."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
