import asyncio
import re
from contextlib import AsyncExitStack

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.models import User
from app.dependencies import get_db
from app.main import create_app


def exercise_form():
    return {
        "name": "  Incline Dumbbell Press  ",
        "category": "hypertrophy",
        "equipment": "dumbbell",
        "description": "Use a low incline",
        "instructions": "Lower slowly",
        "video_url": "https://example.test/press",
        "muscles[0][muscle]": "chest",
        "muscles[0][role]": "primary",
        "muscles[1][muscle]": "triceps",
        "muscles[1][role]": "secondary",
    }


def assert_name_conflict(response):
    assert response.status_code == 409
    assert "Incline Dumbbell Press&#39; already exists" in response.text
    for value in ("  Incline Dumbbell Press  ", "https://example.test/press"):
        assert f'value="{value}"' in response.text
    for value in ("hypertrophy", "dumbbell", "chest", "triceps", "secondary"):
        assert re.search(rf'value="{value}"\s+selected\b', response.text)
    assert "Use a low incline</textarea" in response.text
    assert "Lower slowly</textarea" in response.text


@pytest.mark.asyncio
async def test_duplicate_exercise_keeps_entered_form_values(client):
    form = exercise_form()
    created = await client.post("/exercises", data=form)
    assert created.status_code == 303

    duplicate = await client.post("/exercises", data=form)
    assert_name_conflict(duplicate)


@pytest.mark.asyncio
async def test_concurrent_exercise_submissions_create_one_shared_exercise(
    tmp_path, login_as
):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'catalog.db'}")
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    inserts = asyncio.Barrier(2)
    insert_connections = set()

    @event.listens_for(engine.sync_engine, "before_cursor_execute")
    def overlap_exercise_inserts(connection, cursor, statement, *args):
        if statement.startswith("INSERT INTO exercises "):
            dbapi_connection = connection.connection.dbapi_connection
            insert_connections.add(dbapi_connection)
            dbapi_connection.run_async(
                lambda _: asyncio.wait_for(inserts.wait(), timeout=5)
            )

    async def request_db():
        async with session_factory() as session:
            yield session
            await session.commit()

    app = create_app()
    app.dependency_overrides[get_db] = request_db
    user_ids = []
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with session_factory.begin() as session:
            users = [
                User(
                    google_id=f"catalog-{index}", email=f"catalog-{index}@example.test"
                )
                for index in range(2)
            ]
            session.add_all(users)
            await session.flush()
            user_ids = [user.id for user in users]

        async with AsyncExitStack() as stack:
            clients = [
                await stack.enter_async_context(
                    AsyncClient(
                        transport=ASGITransport(app=app, raise_app_exceptions=False),
                        base_url="http://testserver",
                    )
                )
                for _ in user_ids
            ]
            for client, user_id in zip(clients, user_ids, strict=True):
                login_as(client, user_id)

            responses = await asyncio.gather(
                *(client.post("/exercises", data=exercise_form()) for client in clients)
            )
            assert len(insert_connections) == 2
            assert sorted(response.status_code for response in responses) == [303, 409]
            loser = responses.index(next(r for r in responses if r.status_code == 409))
            assert_name_conflict(responses[loser])

            search = await clients[loser].get(
                "/exercises/search", params={"q": "dumbbell press"}
            )
            assert search.status_code == 200
            assert [exercise["name"] for exercise in search.json()] == [
                "Incline Dumbbell Press"
            ]
    finally:
        await engine.dispose()
