"""Supervise the process group created for one local verification."""

import os
import signal
import subprocess
import sys
import time
from contextlib import contextmanager, suppress
from pathlib import Path
from tempfile import TemporaryDirectory


def git(path, *args):
    return subprocess.check_output(["git", *args], cwd=path, text=True).strip()


def check_revision(path, head, branch, base=None):
    current = git(path, "rev-parse", "HEAD")
    main = git(path, "rev-parse", "origin/main") if base else None
    if current != head:
        reason = "HEAD changed"
    elif main != base:
        reason = "origin/main changed"
    elif git(path, "branch", "--show-current") != branch:
        reason = "Branch changed"
    elif git(
        path, "--no-optional-locks", "status", "--porcelain", "--untracked-files=normal"
    ):
        reason = "Dirty worktree"
    else:
        return
    revision = f"base {main}, head {current}" if main else f"head {current}"
    raise ValueError(f"{reason}. Review and verify a clean checkout at {revision}")


def interrupted(signum, frame):
    raise SystemExit(128 + signum)


@contextmanager
def supervise(command, path, check, stdout=None):
    cache = (
        Path(git(path, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        / "verified"
    )
    cache.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=cache) as pending:
        env = dict(os.environ, VERIFY_WORKTREE=str(path), VERIFY_PENDING=pending)
        previous = signal.signal(signal.SIGTERM, interrupted)
        try:
            run_checks(command, path, check, stdout, env)
        finally:
            signal.signal(signal.SIGTERM, previous)
        # Allow the batch to revalidate the checkpoint and fetch main before
        # publishing any cache entry, even for an otherwise successful run.
        yield
        for entry in Path(pending).iterdir():
            entry.replace(cache / entry.name)


def run_checks(command, path, check, stdout, env):
    with subprocess.Popen(
        command, cwd=path, env=env, start_new_session=True, stdout=stdout
    ) as process:
        try:
            while True:
                try:
                    result = process.wait(timeout=0.5)
                    break
                except subprocess.TimeoutExpired:
                    check()
        except BaseException:
            # Keep the leader unreaped until escalation so its group ID can't be recycled.
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGTERM)
                time.sleep(0.25)
                os.killpg(process.pid, signal.SIGKILL)
            raise
        check()
        if result:
            raise subprocess.CalledProcessError(result, command)


if __name__ == "__main__":
    path = Path.cwd()
    head = git(path, "rev-parse", "HEAD")
    branch = git(path, "branch", "--show-current")

    def check():
        check_revision(path, head, branch)

    try:
        check()
        with supervise(["sh", sys.argv[1]], path, check):
            pass
    except (ValueError, OSError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
