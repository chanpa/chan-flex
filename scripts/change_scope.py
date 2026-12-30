"""Classify the index or a committed diff before choosing verification jobs."""

import argparse
import os
import subprocess
import sys
from tempfile import TemporaryDirectory


def documentation(path):
    if path == b"docs/ui.md":
        return False
    if path in (b"README.md", b"GLOSSARY.md", b"AGENTS.md"):
        return True
    return path.startswith((b"docs/", b".agents/skills/")) and path.endswith(b".md")


def check_snapshot(command, staged):
    if not staged:
        subprocess.run(command, check=True)
        return
    # Untracked evidence and unstaged edits must not change the commit decision.
    with TemporaryDirectory() as snapshot:
        subprocess.run(
            ["git", "checkout-index", "--all", f"--prefix={snapshot}/"], check=True
        )
        git_dir = subprocess.check_output(
            ["git", "rev-parse", "--absolute-git-dir"], text=True
        ).strip()
        env = dict(os.environ, GIT_DIR=git_dir, GIT_WORK_TREE=snapshot)
        subprocess.run(command, cwd=snapshot, env=env, check=True)


def changed_scope(args):
    revisions = ["--cached"] if args.cached else [args.base, "HEAD"]
    diff = subprocess.run(
        [
            "git",
            "diff",
            "--name-only",
            "-z",
            "--no-renames",
            "--ignore-submodules=none",
            *revisions,
            "--",
        ],
        stdout=subprocess.PIPE,
    )
    if diff.returncode or not diff.stdout:
        return "full"
    paths = diff.stdout.split(b"\0")[:-1]
    docs_only = all(map(documentation, paths))
    if (args.cached or docs_only) and any(
        p == b"docs/product-spec.md" or p.startswith(b"docs/coverage/") for p in paths
    ):
        check_snapshot(
            [sys.executable, "scripts/story_coverage.py", "--check"], args.cached
        )
    if (
        args.cached
        and not docs_only
        and (
            b"docs/ui.toml" in paths
            or subprocess.check_output(["git", "ls-files", "docs/ui.toml"])
        )
    ):
        # Install in the checkout on make check-commit's PATH before switching
        # to the disposable index snapshot. Keep stdout for the scope result.
        subprocess.run(["make", "check-uv"], stdout=sys.stderr, check=True)
        check_snapshot([sys.executable, "scripts/check_ui.py"], True)
    return "docs" if docs_only else "full"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--cached", action="store_true")
    source.add_argument("--base")
    print(changed_scope(parser.parse_args()))
