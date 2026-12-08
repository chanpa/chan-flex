import asyncio
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import Request
from freezegun import freeze_time
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.dependencies import get_db


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


async def start_and_log(client, workout_with_exercise):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    started = await client.post(f"/programs/{program.id}/workouts/{workout.id}/start")
    assert started.status_code == 303
    session_url = started.headers["location"]
    active_page = await client.get(session_url)
    set_url = re.search(r'data-set-url="([^"]+)"', active_page.text)[1]
    original = await client.post(
        f"{set_url}/log",
        data={"weight_kg": "42.5", "reps_completed": "8", "notes": "Original"},
    )
    assert original.status_code == 200
    return session_url, set_url, original.json()


async def test_edit_preserves_completion_time_and_survives_log_retry(
    client, workout_with_exercise
):
    session_url, set_url, original = await start_and_log(client, workout_with_exercise)

    with freeze_time(
        datetime.now(timezone.utc) + timedelta(minutes=5), real_asyncio=True
    ):
        edited = await client.post(
            f"{set_url}/edit",
            data={"weight_kg": "0", "reps_completed": "0", "notes": "Corrected"},
        )
        assert edited.status_code == 200
        correct = edited.json()
        assert correct == {
            **original,
            "weight_kg": 0.0,
            "reps_completed": 0,
            "notes": "Corrected",
        }

        retry = await client.post(
            f"{set_url}/log",
            data={"weight_kg": "42.5", "reps_completed": "8", "notes": "Original"},
        )
        assert retry.status_code == 200
        assert retry.json() == correct
        cleared = await client.post(
            f"{set_url}/edit",
            data={"weight_kg": "", "reps_completed": "", "notes": ""},
        )
        assert cleared.status_code == 200
        assert cleared.json() == {
            **original,
            "weight_kg": None,
            "reps_completed": None,
            "notes": None,
        }

        assert (await client.post(f"{session_url}/finish")).status_code == 303
        assert (await client.post(f"{set_url}/log")).json() == cleared.json()


@pytest.mark.parametrize("first_action", ["edit", "finish"])
async def test_edit_and_finish_preserve_the_first_committed_result(
    first_action, app, client, db_session, monkeypatch, workout_with_exercise
):
    session_url, set_url, original = await start_and_log(client, workout_with_exercise)
    sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)
    first_reading_form = asyncio.Event()
    release_first = asyncio.Event()
    second_connected = asyncio.Event()

    async def concurrent_db(request: Request):
        async with sessions() as session, session.begin():
            await session.connection()
            if "second" in request.query_params:
                second_connected.set()
            yield session

    async def first_body():
        first_reading_form.set()
        await asyncio.wait_for(release_first.wait(), timeout=5)
        yield bodies[first_action].encode()

    urls = {"edit": f"{set_url}/edit", "finish": f"{session_url}/finish"}
    bodies = {
        "edit": "weight_kg=55&reps_completed=9&notes=Corrected",
        "finish": "notes=Finished",
    }
    form_headers = {"Content-Type": "application/x-www-form-urlencoded"}
    second_action = "finish" if first_action == "edit" else "edit"

    with monkeypatch.context() as patch:
        patch.setitem(app.dependency_overrides, get_db, concurrent_db)
        first = asyncio.create_task(
            client.post(urls[first_action], content=first_body(), headers=form_headers)
        )
        await asyncio.wait_for(first_reading_form.wait(), timeout=5)
        second = asyncio.create_task(
            client.post(
                f"{urls[second_action]}?second",
                content=bodies[second_action],
                headers=form_headers,
            )
        )
        try:
            await asyncio.wait_for(second_connected.wait(), timeout=5)
            completed, _ = await asyncio.wait([second], timeout=0.1)
        finally:
            release_first.set()
            first_response, second_response = await asyncio.wait_for(
                asyncio.gather(first, second), timeout=5
            )

    assert not completed
    history = await client.get(session_url)
    assert history.status_code == 200
    assert "Finished" in history.text
    if first_action == "edit":
        assert first_response.status_code == 200
        assert first_response.json() == {
            **original,
            "weight_kg": 55.0,
            "reps_completed": 9,
            "notes": "Corrected",
        }
        assert second_response.status_code == 303
        assert "Corrected" in history.text
        assert "55" in history.text
    else:
        assert first_response.status_code == 303
        assert second_response.status_code == 409
        assert second_response.json() == {**original, "ok": False}
        assert "Original" in history.text
        assert "Corrected" not in history.text


async def test_abandon_waiting_for_finish_preserves_finished_history(
    app, client, db_session, monkeypatch, workout_with_exercise
):
    session_url, _, _ = await start_and_log(client, workout_with_exercise)
    abandon_url = f"{session_url}/abandon"
    active_page = await client.get(session_url)
    sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)
    finish_reading_form = asyncio.Event()
    release_finish = asyncio.Event()
    abandon_connected = asyncio.Event()

    async def concurrent_db(request: Request):
        async with sessions() as session, session.begin():
            await session.connection()
            if request.url.path == abandon_url:
                abandon_connected.set()
            yield session

    async def finish_body():
        finish_reading_form.set()
        await asyncio.wait_for(release_finish.wait(), timeout=5)
        yield b"notes=Finished"

    with monkeypatch.context() as patch:
        patch.setitem(app.dependency_overrides, get_db, concurrent_db)
        finish = asyncio.create_task(
            client.post(
                f"{session_url}/finish",
                content=finish_body(),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        )
        await asyncio.wait_for(finish_reading_form.wait(), timeout=5)
        abandon = asyncio.create_task(client.post(abandon_url))
        try:
            await asyncio.wait_for(abandon_connected.wait(), timeout=5)
            completed, _ = await asyncio.wait([abandon], timeout=0.1)
        finally:
            release_finish.set()
            finished, abandoned = await asyncio.wait_for(
                asyncio.gather(finish, abandon), timeout=5
            )

    assert not completed
    assert finished.status_code == 303
    assert abandoned.status_code == 409
    assert f'action="{abandon_url}"' in active_page.text
    history = await client.get(session_url)
    assert history.status_code == 200
    assert "Finished" in history.text
    assert "Original" in history.text
    legacy_abandon = await client.post(f"{session_url}/delete")
    assert legacy_abandon.status_code == 409
    assert "Reload" in legacy_abandon.text
    assert (await client.get(session_url)).status_code == 200
    assert (
        await client.post(f"{session_url}/delete", data={"intent": "delete_finished"})
    ).status_code == 303
    assert (await client.get(session_url)).status_code == 404
