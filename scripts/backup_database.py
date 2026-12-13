#!/usr/bin/env python3
"""Create a pre-deploy backup for ChanFlex's configured database."""

from __future__ import annotations

import os
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy.engine import make_url


def main() -> int:
    app_dir = Path(sys.argv[1]).resolve()
    env = {
        key: value
        for key, value in dotenv_values(app_dir / "app/.env").items()
        if value
    }
    env.update(os.environ)
    database_url = env.get("DATABASE_URL", "sqlite+aiosqlite:///./chanflex.db")
    url = make_url(database_url)

    backup_dir = Path(
        env.get(
            "CHANFLEX_BACKUP_DIR",
            Path.home() / ".local/state/chanflex/backups",
        )
    ).expanduser()
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_dir.chmod(0o700)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

    if url.get_backend_name() == "sqlite":
        if not url.database or url.database == ":memory:":
            raise RuntimeError("Cannot back up an in-memory SQLite database")
        database_path = Path(url.database)
        if not database_path.is_absolute():
            database_path = app_dir / database_path
        if not database_path.is_file():
            raise FileNotFoundError(
                f"Configured SQLite database not found: {database_path}"
            )

        destination = backup_dir / f"chanflex-{stamp}.sqlite3"
        with (
            sqlite3.connect(database_path) as source,
            sqlite3.connect(destination) as target,
        ):
            source.backup(target)
            if target.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise RuntimeError("SQLite backup failed integrity check")
    elif url.get_backend_name() == "postgresql":
        pg_dump = shutil.which("pg_dump")
        if not pg_dump:
            raise RuntimeError(
                "pg_dump is required to back up the configured PostgreSQL database"
            )

        destination = backup_dir / f"chanflex-{stamp}.dump"
        command_env = os.environ.copy()
        if url.password:
            command_env["PGPASSWORD"] = url.password
        safe_url = url._replace(
            drivername="postgresql", password=None
        ).render_as_string()
        subprocess.run(
            [
                pg_dump,
                "--format=custom",
                "--file",
                str(destination),
                "--dbname",
                safe_url,
            ],
            check=True,
            env=command_env,
        )
        subprocess.run(
            ["pg_restore", "--file", os.devnull, str(destination)], check=True
        )
    else:
        raise RuntimeError(
            f"Unsupported database type for automatic backup: {url.get_backend_name()}"
        )

    if not destination.is_file() or destination.stat().st_size == 0:
        raise RuntimeError("Database backup was not created or is empty")
    destination.chmod(0o600)
    print(destination)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Database backup failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
