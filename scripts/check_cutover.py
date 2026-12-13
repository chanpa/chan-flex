"""Verify records and save expected accounts for an existing installation, run inside Compose."""

import asyncio
import os
import sys
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.runtime import database_url, verify_accounts


async def main():
    email, sessions, sets = sys.argv[1:]
    expected = (1, int(sessions), int(sets))
    url = database_url()
    if url.drivername == "sqlite+aiosqlite":
        path = Path(url.database or "")
        if not os.access(path, os.R_OK | os.W_OK) or not os.access(
            path.parent, os.W_OK
        ):
            raise SystemExit("Insufficient SQLite permissions")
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
        accounts = await connection.scalars(text("SELECT id FROM users"))
        verify_accounts(set(accounts), cutover=True)
    await engine.dispose()


asyncio.run(main())
