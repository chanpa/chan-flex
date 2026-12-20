"""One-shot production commands and the container server."""

import argparse
import asyncio
import json
import os
from pathlib import Path

import httpx
import uvicorn
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from alembic import command
from app.config import load_settings


def database_url(value, *, initialize=False):
    url = make_url(value)
    if url.drivername == "sqlite+aiosqlite":
        path = Path(url.database or "")
        if not path.is_absolute() or url.query:
            raise SystemExit("Require an absolute SQLite file without URI options")
        if not initialize and not path.is_file():
            raise SystemExit("Missing SQLite database")
    elif url.drivername != "postgresql+psycopg" or not url.database:
        raise SystemExit("Require SQLite or an explicit PostgreSQL database")
    return url


def account_marker():
    return Path(os.environ["CHANFLEX_BACKUP_DIR"]) / ".expected-users"


def verify_accounts(accounts, *, cutover=False):
    marker = account_marker()
    if cutover and not marker.exists() and accounts:
        with marker.open("x") as file:
            json.dump(sorted(accounts), file)
    expected = json.loads(marker.read_text())
    if not isinstance(expected, list) or not set(expected).issubset(accounts):
        raise SystemExit("Missing expected Chan Flex accounts")
    if not expected and accounts:
        # A fresh installation has no accounts until the first sign-in.
        from tempfile import NamedTemporaryFile

        with NamedTemporaryFile("w", dir=marker.parent, delete=False) as file:
            json.dump(sorted(accounts), file)
        os.replace(file.name, marker)


def inspect_schema(connection):
    tables = set(inspect(connection).get_table_names())
    revisions = MigrationContext.configure(connection).get_current_heads()
    if "users" in tables:
        verify_accounts(set(connection.scalars(text("SELECT id FROM users"))))
    return tables, revisions


async def schema(url):
    engine = create_async_engine(url)
    try:
        async with engine.connect() as connection:
            return await connection.run_sync(inspect_schema)
    finally:
        await engine.dispose()


async def install_exercises(url):
    from app.exercise_catalog import DEFAULT_EXERCISES, RETIRED
    from app.services.official_exercises import synchronize

    engine = create_async_engine(url)
    try:
        async with async_sessionmaker(engine).begin() as session:
            await synchronize(session, DEFAULT_EXERCISES, retired=RETIRED)
    finally:
        await engine.dispose()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=("init", "migrate", "check", "health", "serve")
    )
    action = parser.parse_args().action
    try:
        settings = load_settings(require_production=True)
    except RuntimeError as error:
        raise SystemExit(str(error)) from None
    url = database_url(settings.database_url, initialize=action == "init")
    config = Config("alembic.ini")
    tables, revisions = asyncio.run(schema(url))
    if action == "init":
        if tables:
            raise SystemExit("Initialization requires an empty database")
        with account_marker().open("x") as file:
            json.dump([], file)
    elif not revisions or "users" not in tables:
        raise SystemExit("Missing Chan Flex schema")
    if action in ("init", "migrate"):
        command.upgrade(config, "head")
        tables, revisions = asyncio.run(schema(url))
    if revisions != (ScriptDirectory.from_config(config).get_current_head(),):
        raise SystemExit("Schema does not match this image")
    if action in ("init", "migrate"):
        asyncio.run(install_exercises(url))
    if action == "health":
        response = httpx.get(
            "http://127.0.0.1:8001/healthz",
            headers={"Host": "flex.chanpalizer.com"},
            trust_env=False,
        )
        if response.raise_for_status().json() != {"status": "ok"}:
            raise SystemExit("Unexpected health response")
    if action == "serve":
        from app.application import create_app

        uvicorn.run(create_app(settings), host="0.0.0.0", port=8001)


if __name__ == "__main__":
    main()
