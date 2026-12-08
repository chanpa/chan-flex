import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.models import Program, User, Workout
from app.dependencies import get_db
from app.repositories.program_repo import ProgramRepository


async def test_created_workouts_are_persisted_in_day_order(
    app, client, file_db_session, login_as
):
    user = User(google_id="workout-creator", email="creator@example.test")
    file_db_session.add(user)
    await file_db_session.flush()
    program = Program(user_id=user.id, name="Training Plan")
    file_db_session.add(program)
    await file_db_session.flush()
    archived = Workout(
        program_id=program.id, name="Previous Workout", day_number=1, is_archived=True
    )
    file_db_session.add(archived)
    await file_db_session.commit()
    program = await ProgramRepository(file_db_session).get_by_id(program.id, user.id)

    async def override_db():
        yield file_db_session

    app.dependency_overrides[get_db] = override_db
    login_as(client, user.id)
    path = f"/programs/{program.id}/workouts"
    sessions = async_sessionmaker(file_db_session.bind)

    for name, notes, day in [("Push", "Bench first", 2), ("Pull", "Rows first", 3)]:
        response = await client.post(path, data={"name": name, "notes": notes})

        assert response.status_code == 303
        workout_id = response.headers["location"].rsplit("/", 1)[-1]
        assert response.headers["location"] == f"{path}/{workout_id}"
        async with sessions() as reader:
            workout = await reader.get(Workout, workout_id)
            assert workout is not None
            assert (
                workout.program_id,
                workout.name,
                workout.notes,
                workout.day_number,
            ) == (
                program.id,
                name,
                notes,
                day,
            )


@pytest.mark.parametrize(
    ("case", "status", "feedback"),
    [
        ("invalid", 422, "Name is required"),
        ("archived", 409, "This program is archived."),
        ("private", 404, "Program not found"),
        ("missing", 404, "Program not found"),
    ],
)
async def test_rejected_workout_creation_leaves_program_unchanged(
    client, db_session, user, case, status, feedback
):
    owner = user
    if case == "private":
        owner = User(google_id="private-owner", email="private@example.test")
        db_session.add(owner)
        await db_session.flush()
    program = Program(
        user_id=owner.id, name="Training Plan", is_archived=case == "archived"
    )
    db_session.add(program)
    await db_session.flush()
    existing = Workout(program_id=program.id, name="Existing Workout", day_number=1)
    db_session.add(existing)
    await db_session.commit()

    program_id = "missing-program" if case == "missing" else program.id
    response = await client.post(
        f"/programs/{program_id}/workouts",
        data={"name": " ", "notes": "Keep these notes"},
    )

    assert response.status_code == status
    assert feedback in response.text
    if case == "invalid":
        assert "Keep these notes" in response.text
        assert program.name in response.text
    workouts = (await db_session.scalars(select(Workout.id))).all()
    assert workouts == [existing.id]
