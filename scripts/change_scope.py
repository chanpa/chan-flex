"""Classify the index or a committed diff before choosing verification jobs."""

import argparse
import subprocess
import sys


def scope(paths):
    if not paths:
        return "full"
    coverage = False
    for path in paths:
        if path in (b"README.md", b"GLOSSARY.md", b"AGENTS.md"):
            continue
        if not path.startswith((b"docs/", b".agents/skills/")) or not path.endswith(
            b".md"
        ):
            return "full"
        if path == b"docs/product-spec.md" or path.startswith(b"docs/coverage/"):
            coverage = True
    return "coverage" if coverage else "docs"


def changed_scope(revisions):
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
    if diff.returncode:
        return "full"
    return scope(diff.stdout.split(b"\0")[:-1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--cached", action="store_true")
    source.add_argument("--base")
    args = parser.parse_args()
    result = changed_scope(["--cached"] if args.cached else [args.base, "HEAD"])
    if result == "coverage":
        subprocess.run(
            [sys.executable, "scripts/story_coverage.py", "--check"], check=True
        )
    print(result)
