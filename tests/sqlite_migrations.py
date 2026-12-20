"""Use the project's Alembic environment from synchronous SQLite tests."""

from pathlib import Path

import pytest
from alembic.config import Config

from alembic import command


def _migrate(database, action, revision):
    # env.py runs its own event loop. Supplying only the scripts directory
    # also keeps it from replacing pytest's log handlers with the CLI's.
    config = Config()
    scripts = Path(__file__).resolve().parents[1] / "alembic"
    config.set_main_option("script_location", str(scripts).replace("%", "%%"))
    with pytest.MonkeyPatch.context() as environment:
        environment.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{database}")
        action(config, revision)


def upgrade(database: Path, revision: str) -> None:
    _migrate(database, command.upgrade, revision)


def downgrade(database: Path, revision: str) -> None:
    _migrate(database, command.downgrade, revision)
