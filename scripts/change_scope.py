"""Classify the index or a committed diff before choosing verification jobs."""

import argparse
import subprocess
import sys
from tempfile import TemporaryDirectory


def documentation(path):
    if path in (b"README.md", b"GLOSSARY.md", b"AGENTS.md"):
        return True
    return path.startswith((b"docs/", b".agents/skills/")) and path.endswith(b".md")


def check_coverage(staged):
    command = [sys.executable, "scripts/story_coverage.py", "--check"]
    if not staged:
        subprocess.run(command, check=True)
        return
    # Untracked evidence and unstaged edits must not change the commit decision.
    with TemporaryDirectory() as snapshot:
        subprocess.run(
            ["git", "checkout-index", "--all", f"--prefix={snapshot}/"], check=True
        )
        subprocess.run(command, cwd=snapshot, check=True)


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
        check_coverage(args.cached)
    return "docs" if docs_only else "full"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--cached", action="store_true")
    source.add_argument("--base")
    print(changed_scope(parser.parse_args()))
