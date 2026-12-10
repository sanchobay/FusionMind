"""Limited Git operations for approved Claude Code implementation work."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_BRANCHES = frozenset({"g2/adoption", "g2/configs"})


def git(*args: str, capture: bool = False) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=capture, text=True
    )
    return result.stdout if capture else ""


def require_branch() -> str:
    branch = git("symbolic-ref", "--quiet", "--short", "HEAD", capture=True).strip()
    if branch not in ALLOWED_BRANCHES:
        raise ValueError(f"Git write denied on branch {branch!r}")
    return branch


def require_safe_path(name: str) -> None:
    path = PurePosixPath(name)
    if (
        not name
        or name.startswith("-")
        or path.is_absolute()
        or not path.parts
        or ".." in path.parts
        or path.parts[0] in {".git", "protocol", "results"}
        or path.name == "ATTEMPTS.jsonl"
        or any(part == ".git" for part in path.parts)
    ):
        raise ValueError(f"Protected or invalid path: {name!r}")


def require_safe_index() -> None:
    paths = git("diff", "--cached", "--name-only", "--no-renames", "-z", capture=True)
    for path in paths.split("\0"):
        if path:
            require_safe_path(path)


def main(args: list[str]) -> int:
    if not args:
        raise ValueError("Usage: agent_git.py add <files> | commit <message> | push")
    action, *values = args
    branch = require_branch()
    if action == "add" and values:
        for name in values:
            require_safe_path(name)
            # Explicit regular files only; no recursive staging or pathspec globs.
            path = ROOT / name
            if (
                path.is_symlink()
                or not path.is_file()
                or not path.resolve().is_relative_to(ROOT)
            ):
                raise ValueError(f"Not an explicit regular file: {name!r}")
        require_safe_index()
        git("--literal-pathspecs", "add", "--", *values)
    elif action == "commit" and len(values) == 1 and values[0].strip():
        for state in (
            "MERGE_HEAD",
            "CHERRY_PICK_HEAD",
            "REVERT_HEAD",
            "rebase-merge",
            "rebase-apply",
            "sequencer",
        ):
            state_path = Path(
                git("rev-parse", "--git-path", state, capture=True).strip()
            )
            if (ROOT / state_path).exists():
                raise ValueError(f"Commit denied during {state}")
        require_safe_index()
        git("commit", "-m", values[0])
    elif action == "push" and not values:
        ref = f"refs/heads/{branch}"
        git("push", "--no-follow-tags", "origin", f"{ref}:{ref}")
    else:
        raise ValueError("Invalid Git operation or arguments")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (ValueError, subprocess.CalledProcessError) as error:
        print(f"agent_git: {error}", file=sys.stderr)
        sys.exit(1)
