import re

import pytest
from sqlalchemy import select

from app.db.models import Exercise, SessionSet, WorkoutExercise
from app.db.models.exercise import Equipment, ExerciseCategory
from tests.html_helpers import compact_html


@pytest.mark.asyncio
async def test_active_session_order_keeps_unfinished_first_and_completed_locked(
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
    third_exercise = Exercise(
        name="Session Order Third Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    db_session.add(third_exercise)
    await db_session.flush()
    third = WorkoutExercise(
        workout_id=workout_with_exercise["workout"].id,
        exercise_id=third_exercise.id,
        position=3,
        sets=1,
        reps=10,
    )
    db_session.add(third)
    db_session.add(second)
    await db_session.commit()

    started = await client.post(
        f"/programs/{workout_with_exercise['program'].id}"
        f"/workouts/{workout_with_exercise['workout'].id}/start"
    )
    session_url = started.headers["location"]
    session_id = session_url.rsplit("/", 1)[-1]
    order_url = f"{session_url}/order"

    initial = await client.get(session_url)
    assert (
        initial.text.index(f'id="exercise-{first.id}"')
        < initial.text.index(f'id="exercise-{second.id}"')
        < initial.text.index(f'id="exercise-{third.id}"')
    )

    saved = await client.post(
        order_url, json={"exercise_ids": [first.id, third.id, second.id]}
    )
    assert saved.status_code == 200
    page = await client.get(session_url)
    second_link = page.text.index(f'id="exercise-{second.id}"')
    third_link = page.text.index(f'id="exercise-{third.id}"')
    assert third_link < second_link

    duplicate = await client.post(
        order_url, json={"exercise_ids": [second.id, second.id, first.id]}
    )
    assert duplicate.status_code == 422

    first_sets = list(
        await db_session.scalars(
            select(SessionSet).where(
                SessionSet.session_id == session_id,
                SessionSet.workout_exercise_id == first.id,
            )
        )
    )
    for index, session_set in enumerate(first_sets, start=1):
        logged = await client.post(
            f"{session_url}/sets/{session_set.id}/log",
            data={"weight_kg": "40", "reps_completed": "8"},
        )
        assert logged.status_code == 200
        current_order = await client.get(session_url)
        order_after_log = [
            current_order.text.index(f'id="exercise-{exercise_id}"')
            for exercise_id in (first.id, third.id, second.id)
        ]
        if index < len(first_sets):
            assert "X-Exercise-Completion-Index" not in logged.headers
            assert "data-completion-index" not in current_order.text
            assert order_after_log == sorted(order_after_log)
        else:
            assert logged.headers["X-Exercise-Completion-Index"] == "0"
            assert re.findall(
                r'data-exercise-id="([^"]+)"[^>]*data-completion-index="(\d+)"',
                current_order.text,
            ) == [(first.id, "0")]
            assert order_after_log != sorted(order_after_log)

    moved_completed = await client.post(
        order_url, json={"exercise_ids": [first.id, second.id, third.id]}
    )
    assert moved_completed.status_code == 409

    completed_first = await client.get(session_url)
    completed_first_order = [
        completed_first.text.index(f'id="exercise-{exercise_id}"')
        for exercise_id in (
            third.id,
            second.id,
            first.id,
        )
    ]
    assert completed_first_order == sorted(completed_first_order)
    valid_unfinished_reorder = await client.post(
        order_url, json={"exercise_ids": [second.id, third.id, first.id]}
    )
    assert valid_unfinished_reorder.status_code == 200
    persisted = await client.get(session_url)
    assert (
        persisted.text.index(f'id="exercise-{second.id}"')
        < persisted.text.index(f'id="exercise-{third.id}"')
        < persisted.text.index(f'id="exercise-{first.id}"')
    )

    assert (await client.post(f"{session_url}/finish")).status_code == 303
    finished_reorder = await client.post(
        order_url, json={"exercise_ids": [second.id, third.id, first.id]}
    )
    assert finished_reorder.status_code == 409


@pytest.mark.asyncio
async def test_stale_order_after_choice_preserves_saved_positions_and_targets(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    workout = item["workout"]
    original = item["workout_exercise"]
    option = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=item["exercise"].id,
        position=1,
        option_index=1,
        sets=3,
        reps=12,
    )
    second = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=item["exercise"].id,
        position=2,
        sets=1,
        reps=6,
    )
    db_session.add_all([option, second])
    await db_session.commit()
    plan = f"/programs/{item['program'].id}/workouts/{workout.id}"
    started = await client.post(f"{plan}/start")
    url = started.headers["location"]
    saved = await client.post(
        f"{url}/order", json={"exercise_ids": [second.id, original.id]}
    )
    assert saved.status_code == 200
    chosen = await client.post(f"{url}/choose", data={"option_id": option.id})
    assert chosen.status_code == 303
    stale = await client.post(
        f"{url}/order", json={"exercise_ids": [original.id, second.id]}
    )
    assert stale.status_code == 422

    resumed = await client.get(url)
    assert re.findall(r'data-exercise-id="([^"]+)"', resumed.text) == [
        second.id,
        option.id,
    ]
    assert re.findall(r'data-suggestion="(\d+)"', resumed.text) == [
        "6",
        "12",
        "12",
        "12",
    ]
    workout_page = await client.get(plan)
    assert re.findall(r'data-workout-exercise-id="([^"]+)"', workout_page.text) == [
        original.id,
        option.id,
        second.id,
    ]

    chosen_sets = re.findall(r'data-set-url="([^"]+)"', resumed.text)[1:]
    assert len(chosen_sets) == 3
    for set_url in chosen_sets:
        logged = await client.post(
            f"{set_url}/log", data={"reps_completed": 11, "notes": "Chosen set"}
        )
        assert logged.status_code == 200
    assert (await client.post(f"{url}/finish")).status_code == 303
    assert (
        await client.post(f"{plan}/exercises/{option.id}/delete")
    ).status_code == 303
    await db_session.refresh(option)
    assert option.is_archived
    history = compact_html((await client.get(url)).text)
    assert history.index("1 × 6") < history.index("3 × 12")
    assert "2 × 8" not in history
    assert history.count("Chosen set") == 3
