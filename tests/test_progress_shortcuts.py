import re
from tests.html_helpers import compact_html
from datetime import datetime, timezone

import pytest

from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseCategory
from app.services.timezones import local_datetime


@pytest.mark.asyncio
async def test_dashboard_activity_matches_progress_qualifying_local_dates(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
    local_date = local_datetime(finished_at, user.timezone).date()
    sessions = [
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=finished_at,
            finished_at=finished_at,
        )
        for _ in range(3)
    ]
    sessions[2].finished_at = finished_at
    db_session.add_all(sessions)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=sessions[0].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
            ),
            SessionSet(
                session_id=sessions[1].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
            ),
            SessionSet(
                session_id=sessions[2].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=False,
            ),
        ]
    )
    await db_session.commit()

    dashboard = await client.get("/")
    progress = await client.get("/progress?range=1y")
    expected_title = f"{local_date.strftime('%A, %B %-d, %Y')}: 2 sessions"

    assert dashboard.status_code == progress.status_code == 200
    assert expected_title in compact_html(dashboard.text)
    assert expected_title in compact_html(progress.text)
    assert 'href="/progress?range=1y"' in dashboard.text


@pytest.mark.asyncio
async def test_training_details_link_to_filtered_progress_and_back(
    client, db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]

    exercise_page = await client.get(f"/exercises/{exercise.id}")
    workout_page = await client.get(f"/programs/{program.id}/workouts/{workout.id}")
    program_page = await client.get(f"/programs/{program.id}")

    assert exercise_page.status_code == 200
    assert (
        f'href="/progress/exercises?exercise_id={exercise.id}'
        f'&amp;return_to=%2Fexercises%2F{exercise.id}"'
    ) in exercise_page.text
    assert workout_page.status_code == 200
    assert (
        f'href="/progress/workouts?workout_id={workout.id}'
        f'&amp;return_to=%2Fprograms%2F{program.id}%2Fworkouts%2F{workout.id}"'
    ) in workout_page.text
    assert program_page.status_code == 200
    assert (
        f'href="/progress/programs?program_id={program.id}'
        f'&amp;return_to=%2Fprograms%2F{program.id}"'
    ) in program_page.text

    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime.now(timezone.utc).replace(tzinfo=None),
        finished_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=workout_with_exercise["workout_exercise"].id,
            set_number=1,
            completed=True,
            completed_at=datetime.now(timezone.utc).replace(tzinfo=None),
            weight_kg=30,
            reps_completed=8,
        )
    )
    await db_session.commit()

    session_page = await client.get(f"/sessions/{session.id}")
    assert session_page.status_code == 200
    assert (
        f'href="/progress/exercises?exercise_id={exercise.id}'
        f'&amp;return_to=%2Fsessions%2F{session.id}"'
    ) in session_page.text


@pytest.mark.asyncio
async def test_shared_exercise_progress_shows_only_current_users_history(
    client, db_session, user
):
    exercise = Exercise(
        name="Shared Progress Shortcut Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    other_user = User(
        google_id="other-shared-progress-user",
        email="other-shared-progress@example.test",
        name="Other lifter",
    )
    db_session.add_all([exercise, other_user])
    await db_session.flush()
    program = Program(user_id=other_user.id, name="Private Training Plan")
    db_session.add(program)
    await db_session.flush()
    workout = Workout(program_id=program.id, name="Private Training Day")
    db_session.add(workout)
    await db_session.flush()
    occurrence = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        position=1,
        sets=1,
        reps=8,
    )
    db_session.add(occurrence)
    await db_session.flush()
    session = WorkoutSession(
        user_id=other_user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 10, 9),
        finished_at=datetime(2026, 3, 10, 10),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=occurrence.id,
            set_number=1,
            completed=True,
            weight_kg=999,
            reps_completed=20,
        )
    )
    await db_session.commit()

    response = await client.get(
        "/progress/exercises",
        params={
            "exercise_id": exercise.id,
            "range": "all",
            "return_to": f"/exercises/{exercise.id}",
        },
    )

    assert response.status_code == 200
    assert "Back to Exercise" in response.text
    assert "No qualifying Shared Progress Shortcut Exercise sessions" in response.text
    assert "Private Training Plan" not in response.text
    assert "Private Training Day" not in response.text
    assert not re.search(r"\b999\b", response.text)

    choices = await client.get("/progress/exercises", params={"q": "Shared"})
    assert choices.status_code == 200
    assert "No Exercises match “Shared”" in choices.text


@pytest.mark.asyncio
async def test_progress_return_navigation_rejects_external_urls(client):
    response = await client.get(
        "/progress", params={"return_to": "https://attacker.example/"}
    )

    assert response.status_code == 200
    assert "attacker.example" not in response.text
    assert "Back to Exercise" not in response.text
