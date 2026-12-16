from datetime import datetime

import pytest

from app.db.models import Program, ProgramRun, Workout, WorkoutExercise, WorkoutSession


async def add_workout(db, program, name, day, exercise=None):
    workout = Workout(program_id=program.id, name=name, day_number=day)
    db.add(workout)
    await db.flush()
    if exercise:
        db.add(
            WorkoutExercise(workout_id=workout.id, exercise_id=exercise.id, position=1)
        )
    await db.commit()
    return workout


@pytest.mark.asyncio
async def test_dashboard_suggests_the_next_trainable_workout(
    client, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    await add_workout(db_session, program, "Empty Workout", 2)
    third = await add_workout(db_session, program, "Workout C", 3, items["exercise"])
    fourth = await add_workout(db_session, program, "Workout D", 4, items["exercise"])

    def workout_url(workout):
        return f"/programs/{program.id}/workouts/{workout.id}"

    async def expect_next(workout):
        dashboard = await client.get("/")
        assert f'aria-label="Start next workout: {workout.name}"' in dashboard.text

    await expect_next(first)
    started = await client.post(f"{workout_url(third)}/start")
    third_session = started.headers["location"]
    assert (await client.post(f"{third_session}/finish")).status_code == 303
    await expect_next(fourth)
    started = await client.post(f"{workout_url(fourth)}/start")
    fourth_session = started.headers["location"]
    assert (await client.post(f"{fourth_session}/finish")).status_code == 303
    await expect_next(first)
    assert (
        await client.post(
            f"{fourth_session}/delete", data={"intent": "delete_finished"}
        )
    ).status_code == 303
    await expect_next(fourth)


@pytest.mark.asyncio
async def test_dashboard_skips_archives_and_resets_the_suggestion_on_restore(
    client, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    second = await add_workout(db_session, program, "Workout B", 2, items["exercise"])
    third = await add_workout(db_session, program, "Workout C", 3, items["exercise"])
    fourth = await add_workout(db_session, program, "Workout D", 4, items["exercise"])
    program_url = f"/programs/{program.id}"
    started = await client.post(f"{program_url}/workouts/{second.id}/start")
    session_url = started.headers["location"]
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    for workout in (second, third):
        assert (
            await client.post(f"{program_url}/workouts/{workout.id}/archive")
        ).status_code == 303

    dashboard = await client.get("/")
    assert f'aria-label="Start next workout: {fourth.name}"' in dashboard.text
    for workout in (second, third):
        assert f"{program_url}/workouts/{workout.id}/start" not in dashboard.text

    assert (await client.post(f"{program_url}/archive")).status_code == 303
    assert (await client.post(f"{program_url}/restore")).status_code == 303
    dashboard = await client.get("/")
    assert f'aria-label="Start next workout: {first.name}"' in dashboard.text
    assert (await client.get(session_url)).status_code == 200


@pytest.mark.asyncio
async def test_dashboard_orders_by_session_activity_and_finish_order(
    client, db_session, user, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    second = await add_workout(db_session, program, "Workout B", 2, items["exercise"])
    third = await add_workout(db_session, program, "Workout C", 3, items["exercise"])
    other = Program(user_id=user.id, name="Other")
    empty = [
        Program(id="untrained-b", user_id=user.id, name="Aardvark"),
        Program(id="untrained-a", user_id=user.id, name="Aardvark"),
        Program(id="untrained-z", user_id=user.id, name="Zebra"),
    ]
    db_session.add_all([other, *empty])
    await db_session.commit()
    other_workout = await add_workout(
        db_session, other, "Other Workout", 1, items["exercise"]
    )
    run = ProgramRun(program_id=program.id)
    other_run = ProgramRun(program_id=other.id)
    db_session.add_all([run, other_run])
    await db_session.flush()
    db_session.add_all(
        [
            WorkoutSession(
                user_id=user.id,
                program_run_id=(other_run.id if workout == other_workout else run.id),
                workout_id=workout.id,
                started_at=datetime(2026, 1, start),
                finished_at=datetime(2026, 1, finish),
            )
            for workout, start, finish in (
                (second, 1, 5),
                (first, 3, 4),
                (other_workout, 3, 4),
            )
        ]
    )
    other.updated_at = datetime(2030, 1, 1)
    await db_session.commit()

    dashboard = await client.get("/")
    assert f'aria-label="Start next workout: {third.name}"' in dashboard.text
    cards = [
        dashboard.text.index(f'aria-labelledby="dashboard-program-{item}"')
        for item in (program.id, other.id, "untrained-a", "untrained-b", "untrained-z")
    ]
    assert cards == sorted(cards)
