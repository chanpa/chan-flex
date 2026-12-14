import re

import pytest

from app.db.models import Exercise, User
from app.db.models.exercise import ActivityType, ExerciseType


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.fixture
async def cardio_session(request, client, db_session, workout_with_exercise):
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
    assert "Complete cardio" not in finished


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
    resumed = (await client.post(f"{workout_url}/start")).headers["location"]
    page = (await client.get(resumed)).text
    first_card, second_card = page.split("data-exercise-card")[-2:]
    assert "Previous result" in first_card and "Long effort" in first_card
    assert "Previous result" in second_card and "Short effort" in second_card
    assert "Short effort" not in first_card
    assert "Long effort" not in second_card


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
        ("0", "Elapsed minutes"),
        ("13:00", "Cardio duration"),
        ("1.75 km", "Total distance"),
        ("0 kcal", "Total calories"),
    ):
        assert re.search(
            rf">\s*{re.escape(value)}\s*</p>\s*<p[^>]*>{label}</p>", history
        )
    assert "Sets done" not in history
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
