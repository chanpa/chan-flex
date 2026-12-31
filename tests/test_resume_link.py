from datetime import datetime

from app.db.models import User, WorkoutSession
from tests.html_helpers import compact_html


async def test_resume_only_my_active_sessions(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    user.timezone = "America/New_York"
    other = User(google_id="other", email="other@example.test")
    db_session.add(other)
    await db_session.flush()
    another_person = WorkoutSession(
        user_id=other.id, workout_id=workout.id, workout_name="Someone else's training"
    )
    finished = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 1, 1, 13),
        finished_at=datetime(2026, 1, 1, 14),
    )
    db_session.add_all([another_person, finished])
    await db_session.commit()

    empty = await client.get("/discover/workouts")
    assert empty.status_code == 200 and 'class="resume"' not in empty.text
    assert another_person.id not in empty.text

    # Older training records can lack a captured name and allow concurrent sessions.
    older = WorkoutSession(
        user_id=user.id, workout_id=workout.id, started_at=datetime(2026, 1, 2, 13)
    )
    newer = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 1, 2, 14, 30),
        workout_name="Original pull & press",
    )
    db_session.add_all([older, newer])
    await db_session.commit()

    assert (await client.get(f"/sessions/{another_person.id}")).status_code == 404
    for path in ("/", "/programs", "/discover/workouts", "/settings"):
        response = await client.get(path)
        assert response.status_code == 200
        assert another_person.id not in response.text
        assert "Someone else" not in response.text
        if path == "/":
            for attempt in (older, newer):
                assert f'href="/sessions/{attempt.id}"' in response.text
            continue
        links = compact_html(response.text).split("<main")[0]
        assert links.count('class="resume"') == 2
        assert links.index(f"/sessions/{newer.id}") < links.index(
            f"/sessions/{older.id}"
        )
        assert "Resume Original pull &amp; press" in links
        assert f"Resume {workout.name}" in links
        assert 'data-started="2026-01-02T09:30:00-05:00"' in links
        assert "Started 09:30" in links
        assert another_person.id not in links and finished.id not in links


async def test_resume_link_leaves_editors_and_active_training_clear(
    client, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    program = f"/programs/{workout.program_id}"
    placement = f"{program}/workouts/{workout.id}"
    active = (await client.post(placement + "/start")).headers["location"]

    for path in (
        "/",
        active,
        "/programs/new",
        program + "/edit",
        placement + "/draft",
        "/workouts/new",
        "/exercises/new",
    ):
        response = await client.get(path)
        assert response.status_code == 200
        assert 'class="resume"' not in response.text

    for path in (program, placement, "/sessions", "/progress"):
        response = await client.get(path)
        assert response.status_code == 200
        assert f'class="resume" href="{active}"' in compact_html(response.text)

    assert (await client.post(active + "/finish")).status_code == 303
    for path in ("/programs", "/sessions", active):
        response = await client.get(path)
        assert response.status_code == 200
        assert 'class="resume"' not in response.text
