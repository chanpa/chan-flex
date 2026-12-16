import asyncio

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.models import (
    Program,
    ProgramRun,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.dependencies import get_db


def start_path(program, workout):
    return f"/programs/{program.id}/workouts/{workout.id}/start"


@pytest.mark.asyncio
async def test_new_session_belongs_to_a_provisional_program_run(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    response = await client.post(start_path(item["program"], item["workout"]))

    assert response.status_code == 303
    session = await db_session.get(
        WorkoutSession, response.headers["location"].split("/")[-1]
    )
    run = await db_session.get(ProgramRun, session.program_run_id)
    assert run.program_id == item["program"].id
    assert run.started_on is None
    assert run.provisional_started_at == session.started_at


@pytest.mark.asyncio
async def test_abandoning_first_attempt_resets_provisional_start(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    started = await client.post(start_path(item["program"], item["workout"]))
    session_id = started.headers["location"].split("/")[-1]
    session = await db_session.get(WorkoutSession, session_id)
    run = await db_session.get(ProgramRun, session.program_run_id)
    assert run.provisional_started_at == session.started_at

    assert (await client.post(f"/sessions/{session_id}/abandon")).status_code == 303
    await db_session.refresh(run)
    assert run.started_on is None
    assert run.provisional_started_at is None


@pytest.mark.asyncio
async def test_finish_retry_and_last_session_deletion_retain_established_run_date(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    started = await client.post(start_path(item["program"], item["workout"]))
    session_url = started.headers["location"]
    session = await db_session.get(WorkoutSession, session_url.split("/")[-1])
    run = await db_session.get(ProgramRun, session.program_run_id)
    began_at = session.started_at

    assert (
        await client.post(f"{session_url}/finish", data={"notes": "kept"})
    ).status_code == 303
    await db_session.refresh(run)
    assert run.started_on == began_at
    assert run.provisional_started_at is None
    assert (
        await client.post(f"{session_url}/finish", data={"notes": "retry"})
    ).status_code == 303
    assert (
        await client.post(f"{session_url}/delete", data={"intent": "delete_finished"})
    ).status_code == 303
    await db_session.refresh(run)
    assert run.started_on == began_at
    assert await db_session.get(ProgramRun, run.id) is not None


@pytest.mark.asyncio
async def test_later_abandonment_preserves_established_start_date(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    first = await client.post(start_path(item["program"], item["workout"]))
    first_url = first.headers["location"]
    first_session = await db_session.get(WorkoutSession, first_url.split("/")[-1])
    run = await db_session.get(ProgramRun, first_session.program_run_id)
    established_start = first_session.started_at
    assert (await client.post(f"{first_url}/finish")).status_code == 303

    deleted = await client.post(
        f"{first_url}/delete", data={"intent": "delete_finished"}
    )
    assert deleted.status_code == 303

    second = await client.post(start_path(item["program"], item["workout"]))
    second_url = second.headers["location"]
    assert (await client.post(f"{second_url}/abandon")).status_code == 303
    await db_session.refresh(run)
    assert run.started_on == established_start
    assert run.provisional_started_at is None


@pytest.mark.asyncio
async def test_starting_same_workout_resumes_active_session(
    client, workout_with_exercise
):
    path = start_path(
        workout_with_exercise["program"], workout_with_exercise["workout"]
    )
    started = await client.post(path)
    resumed = await client.post(path)

    assert started.status_code == resumed.status_code == 303
    assert started.headers["location"] == resumed.headers["location"]


@pytest.mark.asyncio
async def test_starting_another_workout_offers_to_resume_across_programs(
    client, db_session, user, workout_with_exercise
):
    first = workout_with_exercise
    program, workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Second Workout"
    )
    started = await client.post(start_path(first["program"], first["workout"]))
    blocked = await client.post(start_path(program, workout))

    assert blocked.status_code == 409
    assert "Regression Workout" in blocked.text
    assert f'href="{started.headers["location"]}"' in blocked.text
    assert "Resume" in blocked.text


async def add_workout(db, user_id, exercise_id, name):
    program = Program(user_id=user_id, name=f"{name} Program")
    db.add(program)
    await db.flush()
    workout = Workout(program_id=program.id, name=name, day_number=1)
    db.add(workout)
    await db.flush()
    db.add(
        WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise_id,
            position=1,
            sets=1,
            reps=8,
        )
    )
    await db.commit()
    return program, workout


@pytest.mark.asyncio
async def test_existing_active_sessions_can_each_be_resolved(
    client, db_session, user, workout_with_exercise
):
    first = workout_with_exercise
    second_program, second_workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Second Workout"
    )
    third_program, third_workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Third Workout"
    )
    first_session = WorkoutSession(user_id=user.id, workout_id=first["workout"].id)
    second_session = WorkoutSession(user_id=user.id, workout_id=second_workout.id)
    db_session.add_all([first_session, second_session])
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=first_session.id,
            workout_exercise_id=first["workout_exercise"].id,
            set_number=1,
            weight_kg=42.5,
            reps_completed=8,
            completed=True,
        )
    )
    await db_session.commit()

    first_location = f"/sessions/{first_session.id}"
    second_location = f"/sessions/{second_session.id}"
    third_start = start_path(third_program, third_workout)
    assert (await client.post(start_path(first["program"], first["workout"]))).headers[
        "location"
    ] == first_location
    assert (await client.post(start_path(second_program, second_workout))).headers[
        "location"
    ] == second_location

    blocked = await client.post(third_start)
    assert blocked.status_code == 409
    assert f'href="{first_location}"' in blocked.text
    assert f'href="{second_location}"' in blocked.text

    assert (await client.post(f"{first_location}/finish")).status_code == 303
    assert (await client.post(third_start)).status_code == 409

    assert (
        await client.post(
            f"{second_location}/delete", data={"intent": "delete_finished"}
        )
    ).status_code == 409
    assert (await client.post(f"{second_location}/abandon")).status_code == 303
    assert (await client.get(second_location)).status_code == 404
    assert (await client.post(third_start)).status_code == 303
    await db_session.refresh(first_session)
    finished = await client.get(first_location)
    assert finished.status_code == 200
    assert "42.5" in finished.text


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.mark.asyncio
async def test_simultaneous_starts_create_at_most_one_active_session(
    app, client, db_session, monkeypatch, user, workout_with_exercise
):
    first = workout_with_exercise
    second_program, second_workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Second Workout"
    )
    sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)
    requests_ready = asyncio.Barrier(2)

    async def concurrent_db():
        async with sessions() as session, session.begin():
            await session.connection()
            await asyncio.wait_for(requests_ready.wait(), timeout=5)
            yield session

    with monkeypatch.context() as patch:
        patch.setitem(app.dependency_overrides, get_db, concurrent_db)
        first_response, second_response = await asyncio.gather(
            client.post(start_path(first["program"], first["workout"])),
            client.post(start_path(second_program, second_workout)),
        )

    responses = sorted((first_response, second_response), key=lambda r: r.status_code)
    started, blocked = responses
    assert started.status_code == 303
    assert blocked.status_code == 409
    assert f'href="{started.headers["location"]}"' in blocked.text
    history = await client.get("/sessions")
    assert history.text.count("In Progress") == 1
