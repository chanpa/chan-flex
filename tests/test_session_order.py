import pytest
from sqlalchemy import select

from app.db.models import Exercise, SessionSet, WorkoutExercise
from app.db.models.exercise import Equipment, ExerciseCategory


@pytest.mark.asyncio
async def test_active_session_order_persists_and_completed_card_cannot_move(
    client, db_session, workout_with_exercise
):
    first = workout_with_exercise["workout_exercise"]
    second_exercise = Exercise(
        name="Session Order Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    db_session.add(second_exercise)
    await db_session.flush()
    second = WorkoutExercise(
        workout_id=workout_with_exercise["workout"].id,
        exercise_id=second_exercise.id,
        position=2,
        sets=1,
        reps=10,
    )
    db_session.add(second)
    await db_session.commit()

    started = await client.post(
        f"/programs/{workout_with_exercise['program'].id}"
        f"/workouts/{workout_with_exercise['workout'].id}/start"
    )
    session_url = started.headers["location"]
    session_id = session_url.rsplit("/", 1)[-1]
    order_url = f"{session_url}/order"

    saved = await client.post(order_url, json={"exercise_ids": [second.id, first.id]})
    assert saved.status_code == 200
    page = await client.get(session_url)
    second_link = page.text.index(f'href="/exercises/{second_exercise.id}"')
    first_link = page.text.index(
        f'href="/exercises/{workout_with_exercise["exercise"].id}"'
    )
    assert second_link < first_link

    duplicate = await client.post(
        order_url, json={"exercise_ids": [second.id, second.id]}
    )
    assert duplicate.status_code == 422

    first_sets = await db_session.scalars(
        select(SessionSet).where(
            SessionSet.session_id == session_id,
            SessionSet.workout_exercise_id == first.id,
        )
    )
    for session_set in first_sets:
        logged = await client.post(
            f"{session_url}/sets/{session_set.id}/log",
            data={"weight_kg": "40", "reps_completed": "8"},
        )
        assert logged.status_code == 200

    moved_completed = await client.post(
        order_url, json={"exercise_ids": [first.id, second.id]}
    )
    assert moved_completed.status_code == 409

    assert (await client.post(f"{session_url}/finish")).status_code == 303
    finished_reorder = await client.post(
        order_url, json={"exercise_ids": [second.id, first.id]}
    )
    assert finished_reorder.status_code == 409
