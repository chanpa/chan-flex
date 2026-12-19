"""Rehearse cancellation through the batch CLI and the actual local cache."""

import json
import os
import select
import signal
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
    for tool in ("node", "npm", "uv", "gh"):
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
    Path("Makefile").write_text(f"""verify-focused:
	@sh {ROOT}/scripts/verify-local.sh $(BASE)
check-uv check-node:
	@true
check-focused test test-e2e:
	@echo $@ >> .git/log
	@if test -f .git/noisy; then head -c 2097152 /dev/zero; echo tail-marker; fi
	@if test -p .git/gate && test "$@" != test-e2e; then echo ready > .git/ready; read reply < .git/gate; fi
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
    ticket = json.loads(run(*BATCH, "show"))["tickets"][0]
    assert "verified" not in ticket
    cancelled = ticket["attempts"][-1]
    assert cancelled["outcome"] == "cancelled" and cancelled["ended"]
    assert replacement in Path(cancelled["log"]).read_text()
    assert "cancelled" in run(*BATCH, "status")
    Path(".git/gate").unlink()
    run(*BATCH, "record", "1", "review", "--head", replacement)
    run(*BATCH, "verify", "1")
    assert (
        json.loads(run(*BATCH, "verify", "1"))["tickets"][0]["verified"] == replacement
    )
    assert Path(".git/log").read_text().splitlines() == [
        "check-focused",
        "check-focused",
    ]


def test_blocking_review_stops_verbose_checks_with_unread_stderr(checkout):
    Path(".git/noisy").touch()
    with waiting(*BATCH, "verify", "1"):
        run(*BATCH, "record", "1", "review", "--spec", "blocked")
    ticket = json.loads(run(*BATCH, "show"))["tickets"][0]
    attempt = ticket["attempts"][-1]
    assert attempt["outcome"] == "superseded"
    assert b"tail-marker" in Path(attempt["log"]).read_bytes()


def test_concurrent_review_survives_verification(checkout):
    with waiting(*BATCH, "verify", "1"):
        run(*BATCH, "record", "1", "review", "--standards", "pass")
        run(*BATCH, "record", "1", "review", "--spec", "blocked")
    ticket = json.loads(run(*BATCH, "show"))["tickets"][0]
    assert "verified" not in ticket
    assert ticket["history"][-1]["spec"] == "blocked"
    assert ticket["attempts"][-1]["outcome"] == "superseded"
    assert "superseded" in run(*BATCH, "status")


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
    attempt = ticket["attempts"][-1]
    assert attempt["id"] == ticket["verification_attempt"]
    assert attempt["base"] == run("git", "rev-parse", "origin/main")
    assert attempt["head"] == checkout
    assert attempt["started"] <= attempt["ended"]
    assert attempt["outcome"] == "passed"
    assert "passed" in run(*BATCH, "status")
    run(*BATCH, "record", "1", "review", "--spec", "blocked")
    status = run(*BATCH, "status")
    assert "superseded" in status and "passed" not in status


@pytest.mark.parametrize("after_checks", [False, True])
def test_fetch_failure_keeps_private_git_diagnostic(checkout, after_checks):
    def break_remote():
        run("git", "remote", "set-url", "origin", ".git/private-missing-repo")

    if after_checks:
        with waiting(*BATCH, "verify", "1"):
            break_remote()
            run("sh", "-c", "echo go > .git/gate")
    else:
        break_remote()
        with pytest.raises(subprocess.CalledProcessError):
            run(*BATCH, "verify", "1")

    checkpoint = run(*BATCH, "show")
    attempt = json.loads(checkpoint)["tickets"][0]["attempts"][-1]
    assert attempt["outcome"] == "failed"
    assert "private-missing-repo" in Path(attempt["log"]).read_text()
    assert "private-missing-repo" not in checkpoint + run(*BATCH, "status")


def test_final_fetch_rejects_cache_after_main_moves(checkout):
    with waiting(*BATCH, "verify", "1") as checks:
        run("git", "push", ".git/origin", "HEAD:main")
        run("sh", "-c", "echo go > .git/gate")
        _, error = checks.communicate(timeout=5)
        assert checkout in error.decode()
    Path(".git/gate").unlink()
    run("make", "verify-focused", f"BASE={checkout}^")
    assert Path(".git/log").read_text().splitlines() == ["check-focused"] * 2


def test_focused_cache_never_substitutes_for_full_verification(checkout):
    Path(".git/gate").unlink()
    run(*BATCH, "verify", "1")
    run("make", "verify-focused", f"BASE={checkout}^")
    run("sh", ROOT / "scripts/verify-local.sh")
    assert Path(".git/log").read_text().splitlines() == [
        "check-focused",
        "test",
        "test-e2e",
    ]


def test_restart_after_coordinator_exit(checkout, tmp_path):
    linked = tmp_path.parent / f"{tmp_path.name}-linked"
    run("git", "worktree", "add", "--detach", linked)
    checkpoint = Path(".git/batches/100.json")
    with waiting(*BATCH, "verify", "1") as checks:
        before = checkpoint.read_bytes()
        gate = os.open(".git/gate", os.O_RDWR)
        try:
            active = run("git", "-C", linked, "rev-parse", "HEAD")
            assert active == checkout
            with pytest.MonkeyPatch.context() as patch:
                patch.chdir(linked)
                assert "running" in run(*BATCH, "status")
                checks.kill()
                checks.wait(timeout=5)
                status = run(*BATCH, "status")
                assert "uncertain" in status and "confirm checks have stopped" in status
        finally:
            os.write(gate, b"go\n")
            os.close(gate)
        assert before == checkpoint.read_bytes()


def test_late_result_after_retry(checkout):
    with waiting(*BATCH, "verify", "1") as checks:
        checks.send_signal(signal.SIGSTOP)
        try:
            run("sh", "-c", "echo go > .git/gate")
            Path(".git/gate").unlink()
            replacement = json.loads(run(*BATCH, "verify", "1"))["tickets"][0]
        finally:
            checks.send_signal(signal.SIGCONT)
    ticket = json.loads(run(*BATCH, "show"))["tickets"][0]
    assert ticket == replacement and ticket["verified"] == checkout
    old, latest = ticket["attempts"]
    assert old["outcome"] == "superseded" and old["ended"]
    assert old["log"] != latest["log"] and latest["outcome"] == "passed"
    assert "superseded" not in Path(latest["log"]).read_text()


def test_bounded_attempts_after_legacy_interruption(checkout):
    checkpoint = Path(".git/batches/100.json")
    batch = json.loads(checkpoint.read_text())
    batch["tickets"][0]["verification_attempt"] = "previous"
    checkpoint.write_text(json.dumps(batch))
    before = checkpoint.read_bytes()
    status = run(*BATCH, "status")
    assert "uncertain" in status and "confirm checks have stopped" in status
    assert checkpoint.read_bytes() == before
    Path(".git/gate").unlink()
    logs = []
    for _ in range(6):
        ticket = json.loads(run(*BATCH, "verify", "1"))["tickets"][0]
        logs.append(Path(ticket["attempts"][-1]["log"]))
    assert len(ticket["attempts"]) == 5
    assert not logs[0].exists()
    assert all(log.is_file() and log.stat().st_mode & 0o077 == 0 for log in logs[1:])


def test_interrupted_log_retention(checkout):
    Path(".git/gate").unlink()
    for _ in range(5):
        ticket = json.loads(run(*BATCH, "verify", "1"))["tickets"][0]
    oldest = ticket["attempts"][0]["log"]
    directory = Path(oldest).parent
    unrelated = directory / "100-1-notes.log"
    unrelated.write_text("keep")
    Path(".git/sitecustomize.py").write_text(f"""
import os, signal, sys

def interrupt(event, args):
    if event == "os.remove" and args[0] == {oldest!r}:
        os.kill(os.getpid(), signal.SIGKILL)

sys.addaudithook(interrupt)
""")
    interrupted = subprocess.run(
        [*BATCH, "verify", "1"], env=dict(os.environ, PYTHONPATH=".git"), timeout=10
    )
    assert interrupted.returncode == -signal.SIGKILL
    retry = json.loads(run(*BATCH, "verify", "1"))["tickets"][0]
    retained = {Path(entry["log"]) for entry in retry["attempts"]}
    assert len(retained) == 5
    assert set(directory.glob("*.log")) == retained | {unrelated}
    assert unrelated.read_text() == "keep"
