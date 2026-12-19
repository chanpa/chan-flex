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
        "scripts/change_scope.py",
        "scripts/story_coverage.py",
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
        "scripts/check-focused.sh",
        "scripts/change_scope.py",
        "tests/batch_gh.py",
    ],
)
def test_staged_batch_change(checkout, path):
    with Path(path).open("a") as file:
        file.write("\n# changed\n")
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


def test_branch_push_checks_committed_scope_and_separates_cache(checkout, monkeypatch):
    for key in ("CI", "FORCE_VERIFY"):
        monkeypatch.delenv(key, raising=False)
    for name in ("verification.py", "verify-local.sh", "check-focused.sh"):
        shutil.copy(ROOT / "scripts" / name, "scripts")
    Path("uv").write_text(Path("uv").read_text().replace(">> calls", ">> .git/calls"))
    git("add", ".")
    git("commit", "-qm", "base tools")
    git("update-ref", "refs/remotes/origin/main", "HEAD")

    def push():
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        Path(".git/calls").write_text("")
        subprocess.run(
            [ROOT / ".githooks/pre-push"],
            input=f"refs/heads/topic {head} refs/heads/topic {'0' * 40}\n",
            text=True,
            check=True,
        )
        return Path(".git/calls").read_text()

    def commit_file(path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        git("add", str(path))
        git("commit", "-qm", str(path))

    commit_file("notes.md")
    calls = push()
    assert HEALTH in calls and " -k " not in calls
    assert "test-e2e" not in calls and "pytest e2e" not in calls
    assert HEALTH not in push()
    commit_file("app/routes/access.py")
    commit_file("unrelated.md")
    assert "another_user" in push()
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    assert HEALTH in push()  # Same tree, different base.
    commit_file("alembic/versions/change.py")
    assert "upgrade" in push()
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    commit_file("app/official_program_templates_v2.py")
    monkeypatch.setenv("FAIL_SUITE", "upgrade or migration or downgrade")
    with pytest.raises(subprocess.CalledProcessError):
        push()
    monkeypatch.delenv("FAIL_SUITE")
    assert "upgrade" in push()


def test_docs_only_commit_and_push_skip_tests(checkout, monkeypatch):
    for name in ("verification.py", "verify-local.sh", "check-focused.sh"):
        shutil.copy(ROOT / "scripts" / name, "scripts")
    git("add", "scripts")
    git("commit", "-qm", "tools")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    for path in (
        "README.md",
        "GLOSSARY.md",
        "AGENTS.md",
        "docs/adr/nested/more.md",
        ".agents/skills/example/SKILL.md",
    ):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).touch()
    git("add", ".")
    monkeypatch.setenv("FAIL_SUITE", HEALTH)
    subprocess.run([ROOT / ".githooks/pre-commit"], check=True)
    git("commit", "-qm", "docs")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(
        [ROOT / ".githooks/pre-push"],
        input=f"refs/heads/topic {head} refs/heads/topic {'0' * 40}\n",
        text=True,
        check=True,
    )
    assert not Path("calls").exists()


def test_mixed_and_renamed_paths_still_test(checkout):
    Path("docs").mkdir()
    git("mv", BATCH, "docs/old.md")
    git("add", "docs")
    assert WORKFLOW in check_commit()[-1]


def test_documentation_scope_rejects_uncertain_or_unlisted_changes(checkout):
    command = ["python3", "scripts/change_scope.py", "--base"]
    for base in ("HEAD", "0" * 40):
        assert subprocess.check_output([*command, base]) == b"full\n"
    Path("docs").mkdir()
    Path("docs/guide.md").touch()
    Path("docs/run.sh").touch()
    git("add", "docs")
    assert HEALTH in check_commit()[-1]


def test_story_edits_require_coverage_without_running_tests(checkout):
    Path("docs/coverage").mkdir(parents=True)
    Path("docs/product-spec.md").write_text("| EX-01 | story |\n")
    git("add", "docs")
    hook = ROOT / ".githooks/pre-commit"
    result = subprocess.run([hook], capture_output=True, text=True)
    assert result.returncode and "Missing coverage" in result.stderr
    evidence = Path("docs/coverage/EX-01.md")
    evidence.write_text(
        "# EX-01\n\n## Current browser evidence\n\nPending.\n\n"
        "## Other evidence and remaining checks\n\nPending.\n"
    )
    git("add", "docs")
    subprocess.run([hook], check=True)
    git("commit", "-qm", "story")
    evidence.write_text("invalid")
    git("add", "docs")
    assert subprocess.run([hook]).returncode
    assert not Path("calls").exists()
