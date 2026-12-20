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
PARALLEL = "run --locked pytest -q -n auto --maxprocesses=8 --dist=worksteal"


def git(*args):
    subprocess.run(["git", *args], check=True)


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    # A parent make can pass command-line overrides back into the hook.
    for key in ("MAKEFLAGS", "MAKEOVERRIDES", "MFLAGS", "PYTEST_WORKERS"):
        monkeypatch.delenv(key, raising=False)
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
        "scripts/focused_browser.py",
        "scripts/change_scope.py",
        "tests/batch_gh.py",
        "tests/batch_gh.sh",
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
        f"{PARALLEL} {HEALTH} {WORKFLOW} {CANCELLATION}",
    ]


def test_staged_batch_rename_and_deletion(checkout):
    git("mv", BATCH, "scripts/other.py")
    git("rm", CANCELLATION)
    Path(CANCELLATION).write_text("unstaged replacement")
    assert check_commit()[-1] == f"{PARALLEL} {HEALTH} {WORKFLOW}"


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
        == f"{PARALLEL} {HEALTH} {WORKFLOW} {CANCELLATION} tests/test_more.py"
    )


def test_staged_deletion_blocks_commit_on_failure(checkout, monkeypatch):
    git("rm", BATCH)
    git("config", "core.hooksPath", ROOT / ".githooks")
    monkeypatch.setenv("FAIL_SUITE", CANCELLATION)
    result = subprocess.run(["git", "commit", "-m", "remove"])
    assert result.returncode != 0
    assert (
        Path("calls").read_text().splitlines()[-1]
        == f"{PARALLEL} {HEALTH} {WORKFLOW} {CANCELLATION}"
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


@pytest.fixture
def push(checkout, monkeypatch):
    for key in ("CI", "FORCE_VERIFY"):
        monkeypatch.delenv(key, raising=False)
    for name in (
        "verification.py",
        "verify-local.sh",
        "check-focused.sh",
        "focused_browser.py",
    ):
        shutil.copy(ROOT / "scripts" / name, "scripts")
    font = Path("node_modules/@fontsource/barlow/files/barlow-latin-400-normal.woff2")
    font.parent.mkdir(parents=True)
    font.touch()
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

    return push


def test_branch_push_checks_committed_scope_and_separates_cache(push, monkeypatch):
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


def test_docs_only_commit_and_push_skip_tests(push, monkeypatch):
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
    assert push() == ""


PLANK = "e2e/test_exercise_alternatives.py::test_separate_plank_correction"
TIMER = "e2e/test_hold_timer.py::test_mobile_hold_and_cardio"
PROGRESS = "e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds"
RECORDS = "e2e/test_progress_workout_journey.py::test_personal_records_agree_across_exercise_overview_and_finished_session"


def commit_paths(*paths):
    for path in map(Path, paths):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(str(path))
    git("add", ".")
    git("commit", "-qm", "change")


def test_focused_journeys_report_overlapping_paths_and_reuse_success(push, capfd):
    git("init", "--bare", ".git/origin")
    git("remote", "add", "origin", ".git/origin")
    git("push", "origin", "HEAD:main")
    git("switch", "-c", "topic")
    active = "app/frontend/templates/sessions/active.html"
    script = "app/frontend/static/active-session.js"
    commit_paths(active, script)
    commit_paths("README.md")
    batch = ["python3", ROOT / BATCH, "100"]
    subprocess.run([*batch, "init", "1"], check=True)
    base, head = subprocess.check_output(
        ["git", "rev-parse", "origin/main", "HEAD"], text=True
    ).splitlines()
    subprocess.run(
        [
            *batch,
            "record",
            "1",
            "implementing",
            "--branch",
            "topic",
            "--worktree",
            Path.cwd(),
            "--base",
            base,
            "--head",
            head,
            "--depends",
        ],
        check=True,
    )
    subprocess.run([*batch, "record", "1", "review"], check=True)
    capfd.readouterr()
    subprocess.run([*batch, "verify", "1"], check=True)
    output = capfd.readouterr().err
    assert active in output and script in output
    calls = Path(".git/calls").read_text()
    for journey in (PLANK, TIMER, PROGRESS):
        assert journey in output
        assert calls.count(journey) == 1
    cached = push()
    assert HEALTH not in cached and "e2e/" not in cached


def test_focused_journeys_follow_renames_and_deletions(push, monkeypatch, capfd):
    detail = "app/frontend/templates/sessions/detail.html"
    timer = "app/frontend/static/cardio-timers.js"
    overview = "app/frontend/templates/progress/_overview.html"
    commit_paths(detail, timer, "other.html")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("mv", detail, "archive.html")
    git("rm", timer)
    Path(overview).parent.mkdir()
    git("mv", "other.html", overview)
    git("commit", "-qm", "move")
    monkeypatch.setenv("FAIL_SUITE", PLANK)
    with pytest.raises(subprocess.CalledProcessError):
        subprocess.run(["make", "verify-focused", "BASE=origin/main"], check=True)
    with pytest.raises(subprocess.CalledProcessError):
        push()
    monkeypatch.delenv("FAIL_SUITE")
    calls = push()
    assert PLANK in calls and TIMER in calls and RECORDS in calls
    output = capfd.readouterr().out
    assert all(path in output for path in (detail, timer, overview))
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    commit_paths("app/routes/access.py")
    assert "e2e/" not in push()


def test_focused_journeys_invalidate_replaced_head_and_changed_base(push):
    commit_paths("app/services/workout_history.py")
    commit_paths("app/services/strength_progress.py")
    calls = push()
    assert PLANK in calls and RECORDS in calls
    git("commit", "--allow-empty", "-qm", "replacement")
    assert PLANK in push()
    git("update-ref", "refs/remotes/origin/main", "HEAD~2")
    calls = push()
    assert RECORDS in calls and PLANK not in calls


@pytest.mark.parametrize(
    ("path", "journey"),
    [
        ("app/services/session_writes.py", PLANK),
        ("app/routes/sessions.py", PLANK),
        ("app/services/cardio_timers.py", TIMER),
        ("app/frontend/templates/sessions/_cardio.html", TIMER),
        ("app/frontend/templates/progress/_exercise.html", RECORDS),
        (
            "app/services/cardio_exercise_progress.py",
            "e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown",
        ),
    ],
)
def test_focused_journeys_cover_session_and_progress_inputs(push, path, journey):
    commit_paths(path)
    assert journey in push()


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
    # The untracked file must not satisfy the staged story.
    assert subprocess.run([hook]).returncode
    git("add", "docs")
    evidence.write_text("unstaged invalid edit")
    subprocess.run([hook], check=True)
    git("commit", "-qm", "story")
    evidence.write_text("invalid")
    git("add", "docs")
    assert subprocess.run([hook]).returncode
    assert not Path("calls").exists()
