"""Supervise the process group created for one local verification."""

import os
import signal
import subprocess
import sys
import time
from contextlib import contextmanager, suppress
from pathlib import Path
from tempfile import TemporaryDirectory
from select import PIPE_BUF, select


quiet = False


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
def supervise(command, path, check, log=None):
    cache = (
        Path(git(path, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        / "verified"
    )
    cache.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=cache) as pending:
        env = dict(os.environ, VERIFY_WORKTREE=str(path), VERIFY_PENDING=pending)
        previous = signal.signal(signal.SIGTERM, interrupted)
        try:
            run_checks(command, path, check, log, env)
        finally:
            signal.signal(signal.SIGTERM, previous)
        # Allow the batch to revalidate the checkpoint and fetch main before
        # publishing any cache entry, even for an otherwise successful run.
        yield
        for entry in Path(pending).iterdir():
            entry.replace(cache / entry.name)


def append_log(log, chunk):
    limit = 64 * 1024
    if log.tell() + len(chunk) > limit:
        log.seek(max(0, log.tell() + len(chunk) - limit))
        chunk = log.read() + chunk
        log.seek(0)
    log.write(chunk[-limit:])
    log.flush()


def wait_for_checks(process, log, check):
    deadline = time.monotonic() + 0.5
    stream = process.stdout
    while process.poll() is None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            check()
            deadline = time.monotonic() + 0.5
        elif stream is None:
            with suppress(subprocess.TimeoutExpired):
                return process.wait(timeout=remaining)
        elif select([stream], [], [], remaining)[0]:
            if chunk := stream.read1(16384):
                capture(log, chunk)
            else:
                stream = None
    return process.returncode


def capture(log, chunk):
    append_log(log, chunk)
    if not quiet:
        forward(chunk)


def forward(chunk):
    # A writable pipe guarantees space for PIPE_BUF bytes. Drop live output
    # under backpressure so cancellation never waits for a reader.
    fd = sys.stderr.fileno()
    with suppress(OSError):
        while chunk and select([], [fd], [], 0)[1]:
            written = os.write(fd, chunk[:PIPE_BUF])
            chunk = chunk[written:]


def run_checks(command, path, check, log, env):
    stdout = subprocess.PIPE if log else None
    stderr = subprocess.STDOUT if log else None
    with subprocess.Popen(
        command, cwd=path, env=env, start_new_session=True, stdout=stdout, stderr=stderr
    ) as process:
        try:
            result = wait_for_checks(process, log, check)
        except BaseException:
            # Keep the leader unreaped until escalation so its group ID can't be recycled.
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGTERM)
                time.sleep(0.25)
                os.killpg(process.pid, signal.SIGKILL)
            raise
        if log:
            # Descendants may still hold the pipe. Only drain buffered output.
            os.set_blocking(process.stdout.fileno(), False)
            while chunk := process.stdout.read1(16384):
                capture(log, chunk)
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
        with supervise(["sh", *sys.argv[1:]], path, check):
            pass
    except (ValueError, OSError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
