from logging.config import fileConfig

from sqlalchemy import inspect, pool

import app.db.models  # noqa: F401 - register model metadata for Alembic
from alembic import context
from app.db.base import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_url():
    import os

    return os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./chanflex.db")


def run_migrations_offline() -> None:
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,  # required for SQLite ALTER TABLE support
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        render_as_batch=True,  # required for SQLite ALTER TABLE support
    )
    with context.begin_transaction():
        # A historical revision (20261216_community_program_revisions)
        # exceeds Alembic's default VARCHAR(32) on PostgreSQL.
        if connection.dialect.name == "postgresql":
            inspector = inspect(connection)
            if not inspector.has_table("alembic_version"):
                connection.exec_driver_sql(
                    "CREATE TABLE alembic_version(version_num VARCHAR(64) PRIMARY KEY)"
                )
            else:
                column = inspector.get_columns("alembic_version")[0]
                if getattr(column["type"], "length", None) == 32:
                    connection.exec_driver_sql(
                        "ALTER TABLE alembic_version ALTER COLUMN version_num TYPE VARCHAR(64)"
                    )
        context.run_migrations()


async def run_migrations_online() -> None:
    from sqlalchemy.ext.asyncio import create_async_engine

    connectable = create_async_engine(get_url(), poolclass=pool.NullPool)
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    import asyncio

    asyncio.run(run_migrations_online())
