"""Exercise the pre-commit hook with a real Git index and a recording uv."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HEALTH = "tests/test_health.py"
WORKFLOW = "tests/test_workflow.py"
CANCELLATION = "tests/test_obsolete_verification.py"
BATCH = "scripts/batch.py"


def git(*args):
    subprocess.run(["git", *args], check=True)


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    Path("scripts").mkdir()
    Path("tests").mkdir()
    for path in (
        "Makefile",
        ".tool-versions",
        ".nvmrc",
        "scripts/node-bin.sh",
        "scripts/check-commit.sh",
    ):
        shutil.copy(ROOT / path, path)
    for path in (HEALTH, WORKFLOW, CANCELLATION, BATCH):
        Path(path).write_text(path)
    uv = Path("uv")
    uv.write_text("""#!/bin/sh
if [ "$1" = --version ]; then cat .tool-versions; exit; fi
echo "$*" >> calls
for arg in "$@"; do
    if [ "$arg" = "$FAIL_SUITE" ]; then exit 1; fi
done
""")
    uv.chmod(0o755)
    git("init", "-q")
    git("config", "commit.gpgSign", "false")
    git("config", "core.hooksPath", "/dev/null")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.test")
    git("add", ".")
    git("commit", "-qm", "base")


def check_commit():
    subprocess.run([ROOT / ".githooks/pre-commit"], check=True)
    return Path("calls").read_text().splitlines()


@pytest.mark.parametrize(
    "path",
    [
        BATCH,
        "scripts/batch_inspect.py",
        "scripts/verification.py",
        "scripts/verify-local.sh",
        "tests/batch_gh.py",
    ],
)
def test_staged_batch_change(checkout, path):
    Path(path).write_text("changed")
    git("add", path)
    assert check_commit() == [
        "run --locked python scripts/story_coverage.py --check",
        "run --locked ruff check .",
        "run --locked ruff format --check .",
        f"run --locked pytest -q {HEALTH} {WORKFLOW} {CANCELLATION}",
    ]


def test_staged_batch_rename_and_deletion(checkout):
    git("mv", BATCH, "scripts/other.py")
    git("rm", CANCELLATION)
    Path(CANCELLATION).write_text("unstaged replacement")
    assert check_commit()[-1] == f"run --locked pytest -q {HEALTH} {WORKFLOW}"


def test_mixed_staged_changes_run_each_suite_once(checkout):
    git("rm", BATCH)
    for path in (
        "tests/batch_gh.py",
        HEALTH,
        WORKFLOW,
        CANCELLATION,
        "tests/test_more.py",
    ):
        Path(path).write_text("changed")
    git("add", ".")
    assert (
        check_commit()[-1]
        == f"run --locked pytest -q {HEALTH} {WORKFLOW} {CANCELLATION} tests/test_more.py"
    )


def test_staged_deletion_blocks_commit_on_failure(checkout, monkeypatch):
    git("rm", BATCH)
    git("config", "core.hooksPath", ROOT / ".githooks")
    monkeypatch.setenv("FAIL_SUITE", CANCELLATION)
    result = subprocess.run(["git", "commit", "-m", "remove"])
    assert result.returncode != 0
    assert (
        Path("calls").read_text().splitlines()[-1]
        == f"run --locked pytest -q {HEALTH} {WORKFLOW} {CANCELLATION}"
    )
    assert subprocess.check_output(["git", "log", "-1", "--format=%s"]) == b"base\n"


def test_unstaged_batch_change_keeps_focused_checks(checkout):
    Path(BATCH).write_text("unstaged")
    Path("app").mkdir()
    Path("app/session.py").touch()
    git("add", "app/session.py")
    assert check_commit()[-2:] == [
        "run --locked pytest -q tests/test_session_*.py tests/test_cardio_results.py tests/test_workout_history.py",
        f"run --locked pytest -q {HEALTH}",
    ]
