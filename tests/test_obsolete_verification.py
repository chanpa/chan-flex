"""Rehearse cancellation through the batch CLI and the actual local cache."""

import json
import os
import select
import subprocess
from contextlib import contextmanager
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BATCH = ["python3", ROOT / "scripts/batch.py", "100"]


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    for key in list(os.environ):
        if key.startswith("GIT_") or key in {"FORCE_VERIFY", "CI"}:
            monkeypatch.delenv(key)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    for tool in ("node", "npm", "uv"):
        path = tmp_path / tool
        path.write_text("#!/bin/sh\necho v1\n")
        path.chmod(0o755)
    run("git", "init", "-b", "main")
    run("git", "config", "user.email", "test@example.test")
    run("git", "config", "user.name", "Test")
    run("git", "config", "core.hooksPath", "/dev/null")
    run("git", "add", ".")
    run("git", "commit", "-m", "main")
    run("git", "init", "--bare", ".git/origin")
    run("git", "remote", "add", "origin", str(tmp_path / ".git/origin"))
    run("git", "push", "origin", "main")
    base = run("git", "rev-parse", "HEAD")
    run("git", "switch", "-c", "feature")
    Path("Makefile").write_text(f"""verify-local:
	@sh {ROOT}/scripts/verify-local.sh
test test-e2e:
	@echo $@ >> .git/log
	@if test -p .git/gate && test "$@" = test; then echo ready > .git/ready; read reply < .git/gate; fi
""")
    run("git", "add", ".")
    run("git", "commit", "-m", "feature")
    head = run("git", "rev-parse", "HEAD")
    run(*BATCH, "init", "1")
    run(
        *BATCH,
        "record",
        "1",
        "implementing",
        "--branch",
        "feature",
        "--worktree",
        tmp_path,
        "--base",
        base,
        "--head",
        head,
        "--depends",
    )
    run(*BATCH, "record", "1", "review")
    os.mkfifo(".git/gate")
    os.mkfifo(".git/ready")
    return head


def run(*cmd):
    return subprocess.run(
        cmd, check=True, text=True, capture_output=True, timeout=10
    ).stdout.strip()


@contextmanager
def waiting(*command, success=False):
    ready = os.open(".git/ready", os.O_RDWR | os.O_NONBLOCK)
    with (
        subprocess.Popen(["cat"], stdin=subprocess.PIPE) as unrelated,
        # Keep the supervisor in pytest's group so outer cancellation reaches it.
        subprocess.Popen(command, stderr=subprocess.PIPE) as checks,
    ):
        try:
            assert select.select([ready], [], [], 10)[0]
            assert os.read(ready, 64).strip() == b"ready"
            yield checks
            assert (checks.wait(timeout=5) == 0) == success
            assert unrelated.poll() is None
        finally:
            os.close(ready)
            unrelated.stdin.close()
            if checks.poll() is None:
                checks.terminate()


def test_cancel_before_release_and_verify_replacement(checkout):
    with waiting(*BATCH, "verify", "1") as checks:
        run("git", "commit", "--allow-empty", "-m", "replacement")
        replacement = run("git", "rev-parse", "HEAD")
        _, error = checks.communicate(timeout=5)
        assert replacement in error.decode()
    assert "verified" not in json.loads(run(*BATCH, "show"))["tickets"][0]
    Path(".git/gate").unlink()
    run(*BATCH, "record", "1", "review", "--head", replacement)
    run(*BATCH, "verify", "1")
    assert (
        json.loads(run(*BATCH, "verify", "1"))["tickets"][0]["verified"] == replacement
    )
    assert Path(".git/log").read_text().splitlines() == ["test", "test", "test-e2e"]


def test_concurrent_review_survives_verification(checkout):
    with waiting(*BATCH, "verify", "1"):
        run(*BATCH, "record", "1", "review", "--standards", "pass")
        run(*BATCH, "record", "1", "review", "--spec", "blocked")
    ticket = json.loads(run(*BATCH, "show"))["tickets"][0]
    assert "verified" not in ticket
    assert ticket["history"][-1]["spec"] == "blocked"


def test_dirty_checkout_stops_direct_verification(checkout):
    with waiting("sh", ROOT / "scripts/verify-local.sh") as checks:
        Path("edits").write_text("keep")
        _, error = checks.communicate(timeout=5)
        assert b"Dirty" in error and checkout in error.decode()
    assert Path("edits").read_text() == "keep"


def test_fetched_base_changes_during_verification(checkout):
    with waiting(*BATCH, "verify", "1") as checks:
        run("git", "update-ref", "refs/remotes/origin/main", checkout)
        _, error = checks.communicate(timeout=5)
        assert f"base {checkout}" in error.decode()


def test_stable_run_retains_concurrent_approval(checkout):
    with waiting(*BATCH, "verify", "1", success=True):
        run(*BATCH, "record", "1", "review", "--spec", "pass")
        run("sh", "-c", "echo go > .git/gate")
    ticket = json.loads(run(*BATCH, "show"))["tickets"][0]
    assert ticket["verified"] == checkout and ticket["spec"] == "pass"


def test_final_fetch_rejects_cache_after_main_moves(checkout):
    with waiting(*BATCH, "verify", "1") as checks:
        run("git", "push", ".git/origin", "HEAD:main")
        run("sh", "-c", "echo go > .git/gate")
        _, error = checks.communicate(timeout=5)
        assert checkout in error.decode()
    Path(".git/gate").unlink()
    run("sh", ROOT / "scripts/verify-local.sh")
    assert Path(".git/log").read_text().splitlines() == ["test", "test-e2e"] * 2
