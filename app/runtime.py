"""One-shot production commands and the container server."""

import argparse
import asyncio
import os
from pathlib import Path

import httpx
import uvicorn
from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine


def inspect_schema(connection):
    tables = set(inspect(connection).get_table_names())
    revisions = MigrationContext.configure(connection).get_current_heads()
    return tables, revisions


async def schema(url):
    engine = create_async_engine(url)
    try:
        async with engine.connect() as connection:
            return await connection.run_sync(inspect_schema)
    finally:
        await engine.dispose()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=("init", "migrate", "check", "health", "serve")
    )
    action = parser.parse_args().action
    required = {
        "ENV": "production",
        "AUTH_PROVIDER": "google",
        "REDIRECT_URI": "https://flex.chanpalizer.com/auth/callback/google",
    }
    for key, expected in required.items():
        if os.getenv(key) != expected:
            raise SystemExit(f"Require {key}={expected}")
    for key in (
        "GOOGLE_CLIENT_ID",
        "GOOGLE_CLIENT_SECRET",
        "SECRET_KEY",
        "ADMIN_EMAIL",
        "DATABASE_URL",
    ):
        if not os.getenv(key, "").strip():
            raise SystemExit(f"Missing {key}")
    url = make_url(os.environ["DATABASE_URL"])
    if url.drivername == "sqlite+aiosqlite":
        path = Path(url.database or "")
        if not path.is_absolute() or url.query:
            raise SystemExit("Require an absolute SQLite file without URI options")
        if action != "init" and not path.is_file():
            raise SystemExit("Missing SQLite database")
    elif url.drivername != "postgresql+psycopg" or not url.database:
        raise SystemExit("Require SQLite or an explicit PostgreSQL database")

    config = Config("alembic.ini")
    tables, revisions = asyncio.run(schema(url))
    if action == "init":
        if tables:
            raise SystemExit("Initialization requires an empty database")
    elif not revisions or "users" not in tables:
        raise SystemExit("Missing Chan Flex schema")
    if action in ("init", "migrate"):
        command.upgrade(config, "head")
        tables, revisions = asyncio.run(schema(url))
    if revisions != (ScriptDirectory.from_config(config).get_current_head(),):
        raise SystemExit("Schema does not match this image")
    if action == "health":
        response = httpx.get(
            "http://127.0.0.1:8001/healthz",
            headers={"Host": "flex.chanpalizer.com"},
            trust_env=False,
        )
        if response.raise_for_status().json() != {"status": "ok"}:
            raise SystemExit("Unexpected health response")
    if action == "serve":
        uvicorn.run("app.main:app", host="0.0.0.0", port=8001)


if __name__ == "__main__":
    main()
