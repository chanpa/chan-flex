"""Read-only preflight for an existing installation, run inside Compose."""

import asyncio
import os
import sys
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine


async def main():
    email, sessions, sets = sys.argv[1:]
    expected = (1, int(sessions), int(sets))
    url = make_url(os.environ["DATABASE_URL"])
    if url.drivername == "sqlite+aiosqlite":
        path = Path(url.database or "")
        if not path.is_absolute() or url.query or not path.is_file():
            raise SystemExit("Missing or invalid SQLite file")
        if not os.access(path, os.R_OK | os.W_OK) or not os.access(
            path.parent, os.W_OK
        ):
            raise SystemExit("Insufficient SQLite permissions")
    elif url.drivername != "postgresql+psycopg" or not url.database:
        raise SystemExit("Unsupported database")
    engine = create_async_engine(url)
    async with engine.connect() as connection:
        result = await connection.execute(
            text("""
                SELECT count(DISTINCT u.id), count(DISTINCT w.id), count(s.id)
                FROM users u
                LEFT JOIN workout_sessions w ON w.user_id = u.id
                LEFT JOIN session_sets s ON s.session_id = w.id
                WHERE u.email = :email
            """),
            {"email": email},
        )
        actual = tuple(result.one())
        if actual != expected:
            raise SystemExit(
                f"Users, sessions, sets: expected {expected}, found {actual}"
            )
    await engine.dispose()


asyncio.run(main())
