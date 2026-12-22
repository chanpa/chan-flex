import json
import re
from html import unescape

import pytest

from app.db.models import Exercise, User
from app.db.models.exercise import ActivityType, ExerciseType


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.fixture(params=["program", "library"])
def start_context(request):
    return request.param


@pytest.fixture
async def cardio_session(
    request, client, db_session, workout_with_exercise, start_context
):
    exercise = Exercise(
        name="Outdoor Run",
        exercise_type=ExerciseType.CARDIO,
        activity_type=getattr(request, "param", ActivityType.RUNNING),
    )
    db_session.add(exercise)
    await db_session.commit()
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    url = f"/programs/{program.id}/workouts/{workout.id}"
    for distance in ("5", "2"):
        assert (
            await client.post(
                f"{url}/exercises",
                data={"exercise_id": exercise.id, "distance": distance},
            )
        ).status_code == 303
    if start_context == "library":
        url = (await client.post(url + "/save")).headers["location"]
    session_url = (await client.post(f"{url}/start")).headers["location"]
    page = await client.get(session_url)
    first, second = re.findall(r'data-cardio-url="([^"]+)"', page.text)
    return url, session_url, first, second


async def test_cardio_requires_positive_duration_and_preserves_optional_zero(
    client, cardio_session
):
    _, session_url, first, second = cardio_session
    for invalid in (
        {"distance": "5"},
        {"duration": "0"},
        {"duration": "-1"},
        {"duration": "600", "distance": "NaN"},
        {"duration": "600", "distance": "5.0000000000000001"},
        {"duration": "600", "calories": "-1"},
        {"duration": "600", "incline": "12"},
    ):
        assert (await client.post(f"{first}/log", data=invalid)).status_code == 422

    saved = await client.post(
        f"{first}/log",
        data={"duration": "00:20:00", "distance": "3.8", "calories": "0"},
    )
    assert saved.status_code == 200
    assert saved.json()["measurements"] == {
        "duration": 1200,
        "distance": 3.8,
        "calories": 0,
    }
    active = (await client.get(session_url)).text
    assert active.index(second) < active.index(first)
    assert "5:16 min/km" in active
    assert "11.4 km/h" in active


@pytest.mark.parametrize(
    ("cardio_session", "pace"),
    [(ActivityType.ROWING, "5:00 min/500m"), (ActivityType.SWIMMING, "1:00 min/100m")],
    indirect=["cardio_session"],
)
async def test_metre_activities_use_their_own_pace_interval(
    client, cardio_session, pace
):
    _, session_url, first, _ = cardio_session
    response = await client.post(
        f"{first}/log", data={"duration": "600", "distance": "1000"}
    )
    assert response.status_code == 200
    page = (await client.get(session_url)).text
    assert "1000 m" in page
    assert pace in page
    assert "6.0 km/h" in page


async def test_cardio_duplicate_save_and_delayed_retry_preserve_correction(
    client, cardio_session, race_posts
):
    _, session_url, first, second = cardio_session
    data = {"duration": "600", "distance": "1", "notes": "Original effort"}
    original, duplicate = await race_posts(
        f"{first}/log",
        f"{first}/log",
        first_data=data,
        second_data={"duration": "900"},
    )
    assert original.status_code == duplicate.status_code == 200
    assert original.json() == duplicate.json()
    edited = await client.post(
        f"{first}/edit",
        data={"duration": "700", "distance": "0", "notes": "Corrected effort"},
    )
    assert edited.json()["completed_at"] == original.json()["completed_at"]
    assert edited.json()["measurements"] == {"duration": 700, "distance": 0}
    assert not any(row["label"] == "Average pace" for row in edited.json()["rows"])
    assert (await client.post(f"{first}/log", data=data)).json() == edited.json()
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    assert (await client.post(f"{first}/log")).json() == edited.json()
    assert (await client.post(f"{second}/log", data=data)).status_code == 404
    finished = (await client.get(session_url)).text
    assert "Corrected effort" in finished
    assert "Skipped" in finished
    assert "Save effort" not in finished
    assert "data-cardio-url" not in finished


@pytest.mark.parametrize(
    "first_action", ["log", "edit", "finish_before_log", "finish_before_edit"]
)
async def test_cardio_write_and_finish_follow_commit_order(
    first_action, client, cardio_session, race_posts
):
    _, session_url, first, _ = cardio_session
    data = {"duration": "600", "notes": "Race result"}
    editing = first_action in {"edit", "finish_before_edit"}
    if editing:
        original = await client.post(f"{first}/log", data={"duration": "500"})
        assert original.status_code == 200
    write_url = f"{first}/{'edit' if editing else 'log'}"
    finish_url = f"{session_url}/finish"
    if first_action.startswith("finish"):
        finished, written = await race_posts(finish_url, write_url, second_data=data)
        assert written.status_code == (409 if editing else 404)
        if editing:
            assert written.json() == {**original.json(), "ok": False}
    else:
        written, finished = await race_posts(write_url, finish_url, first_data=data)
        assert written.status_code == 200
    assert finished.status_code == 303
    page = await client.get(session_url)
    assert ("Race result" in page.text) == (written.status_code == 200)


async def test_previous_cardio_result_is_per_occurrence_and_skips_empty_attempts(
    client, cardio_session
):
    workout_url, session_url, first, second = cardio_session
    for path, notes in ((first, "Long effort"), (second, "Short effort")):
        assert (
            await client.post(f"{path}/log", data={"duration": "200", "notes": notes})
        ).status_code == 200
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    skipped = (await client.post(f"{workout_url}/start")).headers["location"]
    assert (await client.post(f"{skipped}/finish")).status_code == 303
    workout = (await client.get(workout_url)).text
    assert workout.count("Last cardio result") == 2
    assert "Long effort" in workout and "Short effort" in workout
    resumed = (await client.post(f"{workout_url}/start")).headers["location"]
    page = (await client.get(resumed)).text
    first_card, second_card = page.split("data-exercise-card")[-2:]
    assert "Previous result" in first_card and "Long effort" in first_card
    assert "Previous result" in second_card and "Short effort" in second_card
    assert "Short effort" not in first_card
    assert "Long effort" not in second_card
    first_url = first.replace(session_url, resumed)
    assert (
        await client.post(
            f"{first_url}/log", data={"duration": "130", "notes": "Faster effort"}
        )
    ).status_code == 200
    assert (await client.post(f"{resumed}/finish")).status_code == 303
    workout = (await client.get(workout_url)).text
    assert workout.count("Prior cardio result") == 1
    assert workout.index("Faster effort") < workout.index("Long effort")


async def test_cardio_writes_are_account_and_occurrence_scoped(
    client, anonymous_client, login_as, db_session, cardio_session
):
    _, session_url, first, _ = cardio_session
    stranger = User(
        google_id="stranger", email="stranger@example.test", name="Stranger"
    )
    db_session.add(stranger)
    await db_session.commit()
    login_as(anonymous_client, stranger.id)
    assert (await anonymous_client.get(session_url)).status_code == 404
    for action in ("log", "edit"):
        assert (
            await anonymous_client.post(f"{first}/{action}", data={"duration": "60"})
        ).status_code == 404
    timer_start = {"action": "start", "revision": 0}
    assert (
        await anonymous_client.post(f"{first}/timer", json=timer_start)
    ).status_code == 404
    page = (await client.get(session_url)).text
    strength_id = re.findall(r'data-exercise-id="([^"]+)"', page)[0]
    assert (
        await client.post(
            f"{session_url}/cardio/{strength_id}/log", data={"duration": "60"}
        )
    ).status_code == 404
    assert (
        await client.post(f"{first}/log", data={"duration": "60"})
    ).status_code == 200
    assert (await client.post(f"{first}/timer", json=timer_start)).status_code == 409
    undo = {"result_id": first.rsplit("/", 1)[1], "previous_index": 1}
    assert (
        await anonymous_client.post(f"{session_url}/undo", json=undo)
    ).status_code == 404
    assert (await client.post(f"{session_url}/undo", json=undo)).status_code == 303


async def test_mixed_order_retains_completed_positions_and_abandon_discards_results(
    client, cardio_session
):
    workout_url, session_url, first, second = cardio_session
    page = (await client.get(session_url)).text
    strength, warmup, cooldown = re.findall(r'data-exercise-id="([^"]+)"', page)
    assert (
        await client.post(
            f"{session_url}/order", json={"exercise_ids": [cooldown, warmup, strength]}
        )
    ).status_code == 200
    assert (
        await client.post(f"{second}/log", data={"duration": "300"})
    ).status_code == 200
    assert (
        await client.post(f"{first}/log", data={"duration": "600"})
    ).status_code == 200
    assert (
        await client.post(
            f"{session_url}/order", json={"exercise_ids": [strength, warmup, cooldown]}
        )
    ).status_code == 409
    assert (
        await client.post(f"{second}/edit", data={"duration": "400"})
    ).status_code == 200
    assert (await client.post(f"{workout_url}/start")).headers[
        "location"
    ] == session_url
    resumed = (await client.get(session_url)).text
    assert re.findall(r'data-exercise-id="([^"]+)"', resumed) == [
        strength,
        cooldown,
        warmup,
    ]
    assert (await client.post(f"{session_url}/abandon")).status_code == 303
    assert (await client.get(session_url)).status_code == 404
    replacement = (await client.post(f"{workout_url}/start")).headers["location"]
    assert "Previous result" not in (await client.get(replacement)).text


async def test_cardio_timer_reopens_and_excludes_paused_time(
    client, cardio_session, monkeypatch
):
    workout, session, first, second = cardio_session
    clock = 1_800_000_000_000
    monkeypatch.setattr("app.services.cardio_timers.time_ns", lambda: clock * 1_000_000)
    first_id, second_id = (path.rsplit("/", 1)[-1] for path in (first, second))

    async def change(path, action, revision):
        response = await client.post(
            f"{path}/timer", json={"action": action, "revision": revision}
        )
        assert response.status_code == 200
        return response.json()["timers"]

    started = await change(first, "start", 0)
    clock += 12_500
    paused = await change(first, "pause", started[first_id]["revision"])
    clock += 90_000
    assert (await client.post(f"{workout}/start")).headers["location"] == session
    page = (await client.get(session)).text
    reopened = json.loads(unescape(re.search(r'data-cardio-timers="([^"]+)"', page)[1]))
    assert reopened[first_id]["state"] == "paused"
    assert reopened[first_id]["elapsed_ms"] == 12_500

    started = await change(second, "start", 0)
    clock += 4_000
    resumed = await change(first, "resume", paused[first_id]["revision"])
    assert resumed[second_id]["state"] == "paused"
    assert resumed[second_id]["elapsed_ms"] == 4_000
    clock += 7_500
    stopped = await change(first, "stop", resumed[first_id]["revision"])
    assert stopped[first_id]["state"] == "stopped"
    assert stopped[first_id]["elapsed_ms"] == 20_000
    clock += 100_000
    stopped = await change(second, "stop", stopped[second_id]["revision"])
    assert stopped[second_id]["elapsed_ms"] == 4_000
    page = (await client.get(session)).text
    assert "data-completed" not in page
    assert (await client.post(f"{first}/log", data={"duration": "21"})).json()[
        "measurements"
    ] == {"duration": 21}


async def test_switching_timers_rejects_a_delayed_stop_and_excludes_paused_time(
    client, cardio_session, monkeypatch
):
    _, session, first, second = cardio_session
    clock = 1_800_000_000_000
    monkeypatch.setattr("app.services.cardio_timers.time_ns", lambda: clock * 1_000_000)
    first_id, second_id = (path.rsplit("/", 1)[-1] for path in (first, second))
    start = {"action": "start", "revision": 0}
    started = await client.post(f"{first}/timer", json=start)
    original = started.json()["timers"][first_id]["revision"]
    clock += 2_500
    switched = await client.post(f"{second}/timer", json=start)
    paused = switched.json()["timers"][first_id]
    assert paused == {"state": "paused", "revision": original + 1, "elapsed_ms": 2500}

    clock += 8_000
    delayed = await client.post(
        f"{first}/timer", json={"action": "stop", "revision": original}
    )
    assert delayed.status_code == 409
    current = delayed.json()["timers"]
    assert current[first_id] == paused
    assert current[second_id]["state"] == "running"
    assert current[second_id]["elapsed_ms"] == 8000

    resumed = await client.post(
        f"{first}/timer",
        json={"action": "resume", "revision": current[first_id]["revision"]},
    )
    assert resumed.status_code == 200
    timers = resumed.json()["timers"]
    assert timers[second_id]["state"] == "paused"
    assert timers[second_id]["elapsed_ms"] == 8000
    clock += 1_500
    choice = {"timer_choice": "record", "timer_occurrence": first_id}
    finish = f"{session}/finish"
    stale = await client.post(finish, data={**choice, "timer_revision": original})
    assert stale.status_code == 409
    choice["timer_revision"] = timers[first_id]["revision"]
    assert (await client.post(finish, data=choice)).status_code == 303
    recorded = await client.post(f"{first}/log", data={"duration": "99"})
    assert recorded.json()["measurements"] == {"duration": 4}
    assert (
        await client.post(f"{second}/log", data={"duration": "99"})
    ).status_code == 404


async def test_concurrent_timer_starts_and_delayed_retry_leave_one_running(
    client, cardio_session, race_posts, monkeypatch
):
    _, session, first, second = cardio_session
    clock = 1_800_000_000_000
    monkeypatch.setattr("app.services.cardio_timers.time_ns", lambda: clock * 1_000_000)
    first_id, second_id = (path.rsplit("/", 1)[-1] for path in (first, second))
    start = {"action": "start", "revision": 0}
    original, switched = await race_posts(
        f"{first}/timer", f"{second}/timer", first_json=start, second_json=start
    )
    assert original.status_code == switched.status_code == 200
    assert switched.json()["timers"][first_id]["state"] == "paused"
    assert switched.json()["timers"][second_id]["state"] == "running"

    clock += 8_000
    delayed = await client.post(f"{first}/timer", json=start)
    assert delayed.status_code == 409
    timers = delayed.json()["timers"]
    assert timers[first_id]["state"] == "paused"
    assert timers[first_id]["elapsed_ms"] == 0
    assert timers[second_id]["state"] == "running"
    assert timers[second_id]["elapsed_ms"] == 8_000
    assert (await client.post(f"{session}/finish")).status_code == 409


async def test_manual_completion_clears_only_its_timer_and_invalidates_finish(
    client, cardio_session
):
    _, session, first, second = cardio_session
    first_id, second_id = (path.rsplit("/", 1)[-1] for path in (first, second))
    start = {"action": "start", "revision": 0}
    assert (await client.post(f"{first}/timer", json=start)).status_code == 200
    switched = await client.post(f"{second}/timer", json=start)
    timers = switched.json()["timers"]
    reviewed = {
        "timer_choice": "record",
        "timer_occurrence": second_id,
        "timer_revision": timers[second_id]["revision"],
    }

    manual = await client.post(f"{second}/log", data={"duration": "30"})
    assert manual.status_code == 200
    stale = await client.post(
        f"{session}/finish", data=reviewed, headers={"Accept": "application/json"}
    )
    assert stale.status_code == 409
    assert stale.json()["timers"] == {first_id: timers[first_id]}
    assert (await client.post(f"{session}/finish")).status_code == 303
    finished = (await client.get(session)).text
    assert finished.count("Recorded result") == 1
    assert "Skipped" in finished
    retry = await client.post(f"{second}/log", data={"duration": "99"})
    assert retry.json()["measurements"] == {"duration": 30}


async def test_record_and_finish_requires_one_second_and_preserves_the_result_on_retry(
    client, cardio_session, monkeypatch
):
    _, session, first, _ = cardio_session
    clock = 1_800_000_000_000
    monkeypatch.setattr("app.services.cardio_timers.time_ns", lambda: clock * 1_000_000)
    occurrence = first.rsplit("/", 1)[-1]
    started = await client.post(
        f"{first}/timer", json={"action": "start", "revision": 0}
    )
    choice = {
        "timer_choice": "record",
        "timer_occurrence": occurrence,
        "timer_revision": started.json()["timers"][occurrence]["revision"],
        "notes": "One second",
    }
    finish = f"{session}/finish"
    clock += 999
    early = await client.post(
        finish, data=choice, headers={"Accept": "application/json"}
    )
    assert early.status_code == 409
    assert "at least one second" in early.json()["detail"]
    timer = early.json()["timers"][occurrence]
    assert timer["state"] == "running"
    assert timer["elapsed_ms"] == 999
    active = (await client.get(session)).text
    assert "Finish Workout" in active
    assert "data-completed" not in active

    clock += 1
    assert (await client.post(finish, data=choice)).status_code == 303
    clock += 90_000
    assert (await client.post(finish, data=choice)).status_code == 303
    finished = (await client.get(session)).text
    assert "One second" in finished
    assert finished.count("Recorded result") == 1
    saved = await client.post(f"{first}/log", data={"duration": "99"})
    assert saved.json()["measurements"] == {"duration": 1}


@pytest.mark.parametrize("choice", ["record", "discard"])
async def test_finish_timer_choice_targets_the_reviewed_effort_and_retries(
    client, cardio_session, monkeypatch, choice
):
    _, session, first, second = cardio_session
    clock = 1_800_000_000_000
    monkeypatch.setattr("app.services.cardio_timers.time_ns", lambda: clock * 1_000_000)
    first_id, second_id = (path.rsplit("/", 1)[-1] for path in (first, second))
    start = {"action": "start", "revision": 0}
    finish = f"{session}/finish"
    assert (await client.post(f"{first}/timer", json=start)).status_code == 200
    assert (await client.post(f"{second}/timer", json=start)).status_code == 200
    clock += 15_000
    stale = {
        "notes": "Original session notes",
        "timer_choice": choice,
        "timer_occurrence": first_id,
        "timer_revision": "1",
    }
    assert (await client.post(finish, data=stale)).status_code == 409
    reviewed = {**stale, "timer_occurrence": second_id}
    assert (await client.post(finish, data=reviewed)).status_code == 303
    clock += 90_000
    assert (
        await client.post(finish, data={**reviewed, "notes": "Retry notes"})
    ).status_code == 303
    finished = (await client.get(session)).text
    assert "Original session notes" in finished
    assert "Retry notes" not in finished
    assert "Start timer" not in finished
    assert "cardio-timers" not in finished
    assert "Skipped" in finished
    assert (await client.post(f"{second}/timer", json=start)).status_code == 409
    result = await client.post(f"{second}/log", data={"duration": "120"})
    if choice == "record":
        assert result.json()["measurements"] == {"duration": 15}
    else:
        assert result.status_code == 404


@pytest.mark.parametrize("start_first", [True, False])
async def test_timer_start_and_finish_follow_commit_order(
    client, cardio_session, race_posts, start_first
):
    _, session, first, _ = cardio_session
    timer_url = f"{first}/timer"
    finish_url = f"{session}/finish"
    start = {"action": "start", "revision": 0}
    if start_first:
        started, finished = await race_posts(timer_url, finish_url, first_json=start)
        assert started.status_code == 200
        assert finished.status_code == 409
    else:
        finished, started = await race_posts(finish_url, timer_url, second_json=start)
        assert finished.status_code == 303
        assert started.status_code == 409


async def test_history_totals_keep_saved_cardio_after_replacing_targets_and_archiving(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    workout_url = f"/programs/{program.id}/workouts/{workout.id}"
    run = Exercise(
        name="History Run",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.RUNNING,
    )
    row = Exercise(
        name="History Row",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.ROWING,
    )
    stranger = User(
        google_id="history-stranger",
        email="history-stranger@example.test",
        name="History Stranger",
    )
    db_session.add_all([run, row, stranger])
    await db_session.commit()
    for exercise, target, notes in (
        (run, "5", "Long run target"),
        (run, "2", "Short run target"),
        (row, "500", "Row target"),
    ):
        added = await client.post(
            f"{workout_url}/exercises",
            data={"exercise_id": exercise.id, "distance": target, "notes": notes},
        )
        assert added.status_code == 303
    session_url = (await client.post(f"{workout_url}/start")).headers["location"]
    active = (await client.get(session_url)).text
    long_run, short_run, rowing = re.findall(r'data-cardio-url="([^"]+)"', active)
    for attempt, duration, distance, notes in (
        (rowing, "180", "250", "Rowed 250 metres"),
        (long_run, "600", "1.5", "Ran 1.5 kilometres"),
    ):
        result = await client.post(
            f"{attempt}/log",
            data={
                "duration": duration,
                "distance": distance,
                "calories": "0" if attempt == rowing else "",
                "notes": notes,
            },
        )
        assert result.status_code == 200
    assert (await client.post(f"{session_url}/finish")).status_code == 303

    occurrence_id = long_run.rsplit("/", 1)[-1]
    removed = await client.post(f"{workout_url}/exercises/{occurrence_id}/delete")
    assert removed.status_code == 303
    replacement = await client.post(
        f"{workout_url}/exercises",
        data={"exercise_id": run.id, "distance": "7", "notes": "Replacement target"},
    )
    assert replacement.status_code == 303
    assert (await client.post(f"{workout_url}/archive")).status_code == 303

    detail = await client.get(session_url)
    assert detail.status_code == 200
    history = detail.text
    for value, label in (
        ("00:00", "Duration"),
        ("13:00", "Cardio duration"),
        ("1.75 km", "Total distance"),
        ("0 kcal", "Total calories"),
    ):
        assert re.search(
            rf">\s*{re.escape(value)}\s*</p>\s*<p[^>]*>{label}</p>", history
        )
    assert ">Sets</p>" not in history
    assert "Heart rate" not in history
    assert "Replacement target" not in history
    assert "500 m" in history and "250 m" in history
    assert "5 km" in history and "1.5 km" in history
    assert "2 km" in history and "Skipped" in history
    assert history.index("Short run target") < history.index("Rowed 250 metres")
    assert history.index("Rowed 250 metres") < history.index("Ran 1.5 kilometres")
    assert "Edit result" not in history
    assert (
        await client.post(f"{long_run}/edit", data={"duration": "60"})
    ).status_code == 409
    assert (
        await client.post(f"{short_run}/log", data={"duration": "60"})
    ).status_code == 404

    login_as(anonymous_client, stranger.id)
    assert (await anonymous_client.get(session_url)).status_code == 404
    assert session_url not in (await anonymous_client.get("/sessions")).text
    delete_data = {"intent": "delete_finished"}
    assert (
        await anonymous_client.post(f"{session_url}/delete", data=delete_data)
    ).status_code == 404
    assert session_url in (await client.get("/sessions")).text
    deleted = await client.post(f"{session_url}/delete", data=delete_data)
    assert deleted.status_code == 303
    assert deleted.headers["location"] == "/sessions"
    assert session_url not in (await client.get("/sessions")).text
    assert (await client.get(session_url)).status_code == 404


async def test_private_cardio_rating(client, cardio_session):
    _, session, first, _ = cardio_session
    rating = first.replace("/cardio/", "/discomfort/")
    assert (await client.post(rating, data=dict(rating=1))).status_code == 409
    await client.post(first + "/log", data=dict(duration=60))
    for value in [-1, 11, 1.5]:
        assert (await client.post(rating, data=dict(rating=value))).status_code == 422
    for value in [10, "", 0]:
        assert (await client.post(rating, data=dict(rating=value))).status_code == 200
        active = (await client.get(session)).text
        if value == "":
            assert not re.search(r'<option\s+value="10"\s+selected', active)
        else:
            assert re.search(rf'<option\s+value="{value}"\s+selected', active)
    await client.post(session + "/finish")
    assert (await client.post(rating, data=dict(rating=3))).status_code == 409
    saved = (await client.get(session)).text
    assert "Discomfort 0/10" in " ".join(saved.split())
    progress = re.findall(r'href="(/progress/exercises\?exercise_id=[^&]+)', saved)[-2]
    assert "Discomfort 0/10" in " ".join((await client.get(progress)).text.split())


async def test_undo_cardio_restores_order_and_expires_the_old_selection(
    client, cardio_session
):
    _, url, first, second = cardio_session
    data = {"duration": "05:00", "distance": "1", "calories": "0"}
    saved = (await client.post(first + "/log", data=data)).json()
    assert saved["measurements"]["duration"] == 300
    undo = {"result_id": first.rsplit("/", 1)[1], "previous_index": 1}
    assert (await client.post(url + "/undo", json=undo)).status_code == 303
    page = (await client.get(url)).text
    assert page.index(first) < page.index(second)
    assert (await client.post(first + "/log", data=data)).status_code == 409
    selection = re.search(r'data-selection-id="([^"]+)"', page)[1]
    result = await client.post(first + "/log", data={**data, "selection_id": selection})
    assert result.json()["measurements"] == saved["measurements"]
    assert (await client.post(url + "/undo", json=undo)).status_code == 409
    fresh = {**undo, "selection_id": selection}
    assert (await client.post(url + "/undo", json=fresh)).status_code == 303
    assert (
        await client.post(first + "/log", data={**data, "selection_id": selection})
    ).status_code == 409


async def test_undo_cardio_clears_only_the_undone_occurrences_rating(
    client, cardio_session
):
    _, url, first, second = cardio_session
    for path, rating in ((first, 0), (second, 9)):
        assert (await client.post(path + "/log", data={"duration": 30})).is_success
        rate = path.replace("/cardio/", "/discomfort/")
        assert (await client.post(rate, data={"rating": rating})).is_success
    undo = {"result_id": second.rsplit("/", 1)[1], "previous_index": 1}
    assert (await client.post(url + "/undo", json=undo)).status_code == 303
    assert (await client.post(url + "/finish")).status_code == 303
    history = " ".join((await client.get(url)).text.split())
    assert "Discomfort 0/10" in history
    assert "Discomfort 9/10" not in history


async def test_undo_prevents_a_late_rating_from_replacing_the_new_cardio_rating(
    client, cardio_session
):
    _, url, first, second = cardio_session
    occurrence = first.rsplit("/", 1)[1]
    rate = first.replace("/cardio/", "/discomfort/")
    log = {"duration": "60"}
    assert (await client.post(first + "/log", data=log)).is_success
    original = {"rating": 9, "effort_id": occurrence}
    assert (await client.post(rate, data=original)).is_success
    undo = {"result_id": occurrence, "previous_index": 1}
    assert (await client.post(url + "/undo", json=undo)).status_code == 303
    page = (await client.get(url)).text
    selection = re.search(r'data-selection-id="([^"]+)"', page)[1]
    logged = await client.post(first + "/log", data={**log, "selection_id": selection})
    assert logged.is_success
    assert (await client.post(second + "/log", data=log)).is_success
    current = {"rating": 0, "effort_id": selection}
    assert (await client.post(rate, data=current)).is_success
    assert (await client.post(rate, data=original)).status_code == 409
    wrong = {"rating": 9, "effort_id": second.rsplit("/", 1)[1]}
    assert (await client.post(rate, data=wrong)).status_code == 409
    assert (await client.post(url + "/finish")).status_code == 303
    history = " ".join((await client.get(url)).text.split())
    assert "Discomfort 0/10" in history
    assert "Discomfort 9/10" not in history


async def test_concurrent_cardio_edit_prevents_stale_undo(
    client, cardio_session, race_posts
):
    _, url, first, _ = cardio_session
    data = {"duration": 30}
    saved = (await client.post(first + "/log", data=data)).json()
    undo = {"result_id": first.rsplit("/", 1)[1], "previous_index": 1}
    edited, stale = await race_posts(
        first + "/edit", url + "/undo", first_data=data, second_json=undo
    )
    assert edited.json() == saved
    assert stale.status_code == 409
    assert (await client.post(first + "/log", data=data)).json() == saved
    assert (await client.post(url + "/undo", json=undo)).status_code == 409
