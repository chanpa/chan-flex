import re
from datetime import timedelta

import pytest
import pytest_asyncio
from freezegun import freeze_time

from app.db.models import WorkoutSession


@pytest_asyncio.fixture
async def active_session(request, client, db_session, workout_with_exercise):
    if getattr(request, "param", None) == "separate":
        occurrence = workout_with_exercise["workout_exercise"]
        occurrence.side = "separate"
        occurrence.sets = 1
        await db_session.commit()
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    started = await client.post(f"/programs/{program.id}/workouts/{workout.id}/start")
    assert started.status_code == 303
    session_url = started.headers["location"]
    active_page = await client.get(session_url)
    set_urls = re.findall(r'data-set-url="([^"]+)"', active_page.text)
    assert len(set_urls) == 2
    return session_url, set_urls


async def test_log_returns_saved_set_on_retries_before_and_after_finish(
    client, active_session
):
    session_url, (set_url, incomplete_set_url) = active_session
    log_url = f"{set_url}/log"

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
    assert (await client.post(f"{incomplete_set_url}/log")).status_code == 404


async def test_finish_retry_keeps_the_original_notes_and_finish_time(
    client, active_session, db_session
):
    session_url, _ = active_session
    finish_url = f"{session_url}/finish"
    attempt = await db_session.get(WorkoutSession, session_url.rsplit("/", 1)[1])
    started_at = attempt.started_at

    with freeze_time(started_at + timedelta(minutes=5), real_asyncio=True):
        first = await client.post(finish_url, data={"notes": "Original session notes"})
    assert first.status_code == 303
    assert first.headers["location"] == session_url

    with freeze_time(started_at + timedelta(minutes=15), real_asyncio=True):
        retry = await client.post(finish_url, data={"notes": "Replacement notes"})
        detail = await client.get(session_url)
    assert retry.status_code == 303
    assert retry.headers["location"] == session_url

    assert detail.status_code == 200
    assert "Original session notes" in detail.text
    assert "Replacement notes" not in detail.text
    assert re.search(r">\s*05:00\s*</p>\s*<p[^>]*>Duration</p>", detail.text)


def undo_set(set_url):
    return {"result_id": set_url.rsplit("/", 1)[1], "previous_index": 0}


async def test_undo_reopens_only_the_latest_set_and_rejects_delayed_retries(
    client, active_session
):
    url, (first, second) = active_session
    log = {"weight_kg": 20, "reps_completed": 5, "notes": "Original"}
    with freeze_time(real_asyncio=True):
        initial = await client.post(first + "/log", data=log)
        latest = await client.post(second + "/log", data=log)
    saved = initial.json()
    assert saved["completed_at"] == latest.json()["completed_at"]
    undo, last = undo_set(first), undo_set(second)
    assert int(initial.headers["X-Result-Revision"]) < int(
        latest.headers["X-Result-Revision"]
    )
    assert latest.headers["X-Undo-Result"] == last["result_id"]
    replay = await client.post(first + "/log")
    assert replay.json() == saved
    assert replay.headers["X-Result-Revision"] == latest.headers["X-Result-Revision"]
    assert replay.headers["X-Undo-Result"] == last["result_id"]
    assert (await client.post(url + "/undo", json=undo)).status_code == 409
    assert (await client.post(url + "/undo", json=last)).status_code == 303
    assert (await client.post(second + "/log", data=log)).status_code == 404
    assert (await client.post(url + "/undo", json=last)).status_code == 409
    assert (await client.post(first + "/log")).json() == saved
    assert (await client.post(url + "/undo", json=undo)).status_code == 409
    fresh = re.findall(r'data-set-url="([^"]+)"', (await client.get(url)).text)
    assert len(fresh) == 2 and fresh[0] == first and fresh[1] != second
    assert (await client.post(fresh[1] + "/log", data=log)).is_success
    assert (await client.post(url + "/undo", json=last)).status_code == 409
    assert (
        await client.post(url + "/undo", json=undo_set(fresh[1]))
    ).status_code == 303


async def test_undo_expires_after_any_correction(client, active_session):
    url, (first, second) = active_session
    saved = (await client.post(first + "/log", data={"reps_completed": 8})).json()
    assert (await client.post(first + "/edit", data={"reps_completed": 7})).is_success
    restored = await client.post(first + "/edit", data={"reps_completed": 8})
    assert restored.json() == saved
    assert "X-Undo-Result" not in restored.headers
    replay = await client.post(first + "/log")
    assert replay.json() == saved
    assert "X-Undo-Result" not in replay.headers
    assert (await client.post(url + "/undo", json=undo_set(first))).status_code == 409
    assert (await client.post(second + "/log", data={"reps_completed": 9})).is_success
    assert (await client.post(first + "/edit", data={"reps_completed": 7})).is_success
    assert (await client.post(url + "/undo", json=undo_set(second))).status_code == 409
    assert (await client.post(first + "/log")).json()["reps_completed"] == 7
    assert (await client.post(second + "/log")).json()["reps_completed"] == 9


async def test_finish_prevents_undo_of_a_fresh_log(client, active_session):
    url, (first, _) = active_session
    saved = (await client.post(first + "/log", data={"reps_completed": 8})).json()
    assert (await client.post(url + "/finish")).status_code == 303
    assert (await client.post(url + "/undo", json=undo_set(first))).status_code == 409
    assert (await client.post(first + "/log")).json() == saved


@pytest.mark.parametrize("active_session", ["together", "separate"], indirect=True)
@pytest.mark.parametrize("keep_first", [False, True])
async def test_undo_keeps_rating_only_while_an_effort_remains(
    client, active_session, workout_with_exercise, keep_first
):
    url, (first, second) = active_session
    rating = url + "/discomfort/" + workout_with_exercise["workout_exercise"].id
    if keep_first:
        assert (
            await client.post(first + "/log", data={"reps_completed": 8})
        ).is_success
    assert (await client.post(second + "/log", data={"reps_completed": 9})).is_success
    assert (await client.post(rating, data={"rating": 9})).is_success
    assert (await client.post(url + "/undo", json=undo_set(second))).status_code == 303
    assert (await client.post(url + "/finish")).status_code == 303
    history = " ".join((await client.get(url)).text.split())
    assert ("Discomfort 9/10" in history) == keep_first
