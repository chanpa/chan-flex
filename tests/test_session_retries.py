import re
from datetime import datetime, timedelta, timezone

import pytest_asyncio
from freezegun import freeze_time


@pytest_asyncio.fixture
async def active_session(client, workout_with_exercise):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    started = await client.post(f"/programs/{program.id}/workouts/{workout.id}/start")
    assert started.status_code == 303
    session_url = started.headers["location"]
    active_page = await client.get(session_url)
    set_ids = re.findall(r"onclick=\"logSet\('([^']+)','[^']+'\)\"", active_page.text)
    assert len(set_ids) == 2
    return session_url, set_ids


async def test_log_returns_saved_set_on_retries_before_and_after_finish(
    client, active_session
):
    session_url, (set_id, incomplete_set_id) = active_session
    log_url = f"{session_url}/sets/{set_id}/log"

    first = await client.post(
        log_url, data={"weight_kg": "42.5", "reps_completed": "8", "notes": "Original"}
    )
    assert first.status_code == 200
    saved = first.json()
    assert saved["ok"] is True
    assert saved["completed"] is True
    assert saved["weight_kg"] == 42.5
    assert saved["reps_completed"] == 8
    assert saved["notes"] == "Original"
    assert saved["completed_at"]

    retry = await client.post(
        log_url, data={"weight_kg": "92", "reps_completed": "5", "notes": "Retry"}
    )
    assert retry.status_code == 200
    assert retry.json() == saved

    assert (await client.post(f"{session_url}/finish")).status_code == 303

    late_retry = await client.post(log_url, data={"weight_kg": "invalid"})
    assert late_retry.status_code == 200
    assert late_retry.json() == saved
    assert (
        await client.post(f"{session_url}/sets/{incomplete_set_id}/log")
    ).status_code == 404


async def test_finish_retry_keeps_the_original_notes_and_finish_time(
    client, active_session
):
    session_url, _ = active_session
    finish_url = f"{session_url}/finish"
    now = datetime.now(timezone.utc)

    with freeze_time(now + timedelta(minutes=5), real_asyncio=True):
        first = await client.post(finish_url, data={"notes": "Original session notes"})
    assert first.status_code == 303
    assert first.headers["location"] == session_url

    with freeze_time(now + timedelta(minutes=15), real_asyncio=True):
        retry = await client.post(finish_url, data={"notes": "Replacement notes"})
        detail = await client.get(session_url)
    assert retry.status_code == 303
    assert retry.headers["location"] == session_url

    assert detail.status_code == 200
    assert "Original session notes" in detail.text
    assert "Replacement notes" not in detail.text
    assert re.search(r">\s*5\s*</p>\s*<p[^>]*>Minutes</p>", detail.text)
