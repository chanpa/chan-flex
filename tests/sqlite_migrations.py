"""Use the project's Alembic environment from synchronous SQLite tests."""

import signal
from contextlib import contextmanager
from pathlib import Path

import pytest
from alembic.config import Config

from alembic import command


@contextmanager
def _migration_timeout(seconds, revision):
    # Synchronous tests run on the worker's main thread. Leave an enclosing
    # test runner's alarm alone if it already owns the timer.
    if signal.getitimer(signal.ITIMER_REAL)[0]:
        yield
        return

    def expired(signum, frame):
        raise TimeoutError(f"Alembic migration to {revision} exceeded {seconds}s")

    previous = signal.signal(signal.SIGALRM, expired)
    try:
        signal.alarm(seconds)
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def _migrate(database, action, revision, timeout):
    # env.py runs its own event loop. Supplying only the scripts directory
    # also keeps it from replacing pytest's log handlers with the CLI's.
    config = Config()
    scripts = Path(__file__).resolve().parents[1] / "alembic"
    config.set_main_option("script_location", str(scripts).replace("%", "%%"))
    with pytest.MonkeyPatch.context() as environment:
        environment.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{database}")
        with _migration_timeout(timeout, revision):
            action(config, revision)


def upgrade(database: Path, revision: str, *, timeout: int = 60) -> None:
    _migrate(database, command.upgrade, revision, timeout)


def downgrade(database: Path, revision: str) -> None:
    _migrate(database, command.downgrade, revision, 60)
