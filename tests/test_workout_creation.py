import re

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
        ("private", 404, "Not Found"),
        ("missing", 404, "Not Found"),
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


async def test_library_workout_is_private_and_restores_with_edits(
    client, db_session, login_as
):
    assert "/workouts" in (await client.get("/programs")).text
    assert (await client.post("/workouts", data={"name": " "})).status_code == 422
    assert (await client.post("/workouts", data={"name": "x" * 101})).status_code == 422
    created = await client.post("/workouts", data={"name": "Daily balance"})
    path = created.headers["location"]
    assert path in (await client.get("/workouts")).text
    assert "Daily balance" not in (await client.get("/programs")).text
    assert (
        await client.post(
            path + "/edit", data={"name": "Core balance", "notes": "Before breakfast"}
        )
    ).status_code == 303
    assert (await client.post(path + "/archive")).status_code == 303
    assert path not in (await client.get("/workouts")).text
    assert path in (await client.get("/workouts?archived=true")).text
    assert (await client.post(path + "/restore")).status_code == 303
    detail = (await client.get(path)).text
    assert "Core balance" in detail and "Before breakfast" in detail
    assert '/start"' not in detail
    other = User(google_id="other", email="other@test.com")
    db_session.add(other)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, other.id)
    assert path not in (await client.get("/workouts")).text
    assert (await client.get(path)).status_code == 404
    for action in ("archive", "restore", "edit", "exercises"):
        assert (await client.post(f"{path}/{action}")).status_code == 404


async def test_review_adopts_alternative_in_one_program_with_schedule_choice_and_history(
    client, db_session, workout_with_exercise
):
    workout_with_exercise["exercise"].requirements = ["barbell", "plates", "rack"]
    await db_session.commit()
    exercise = workout_with_exercise["exercise"].id
    source = (await client.post("/workouts", data={"name": "Press"})).headers[
        "location"
    ]

    async def options(path):
        return re.findall(
            r'data-workout-exercise-id="([^"]+)"', (await client.get(path)).text
        )

    async def prescribe(**fields):
        form = {"exercise_id": exercise, "sets": 1, "reps": 7, **fields}
        assert (await client.post(source + "/exercises", data=form)).status_code == 303

    await prescribe()
    await prescribe(alternative_to=(await options(source))[0], notes="Short sets")
    alternative = (await options(source))[1]

    async def place(title):
        program = (await client.post("/programs", data={"name": title})).headers[
            "location"
        ]
        placed = await client.post(
            program + "/workouts/copy", data={"source_id": source.split("/")[-1]}
        )
        return program, placed.headers["location"]

    program, first = await place("Home")
    _, second = await place("Away")
    assert (
        await client.post(program + "/schedule", data={"Monday": first.split("/")[-1]})
    ).status_code == 303
    chosen = (await options(first))[1]
    attempt = (await client.post(first + "/start")).headers["location"]
    assert (
        await client.post(attempt + "/choose", data={"option_id": chosen})
    ).status_code == 303
    log = re.search(r'data-set-url="([^"]+)"', (await client.get(attempt)).text)[1]
    assert (
        await client.post(log + "/log", data={"weight_kg": 12, "reps_completed": 7})
    ).status_code == 200
    await client.post(attempt + "/finish")
    await prescribe(edit_id=alternative, sets=3, notes="Long sets")
    assert "Long sets" not in (await client.get(first)).text

    async def review():
        page = await client.get(first + "/review")
        assert page.status_code == 200
        assert "Long sets" in page.text and "Short sets" in page.text
        assert page.text.count("Barbell, Plates, Rack") == 4
        return {"review": re.search(r'name="review"\s+value="([^"]+)"', page.text)[1]}

    stale = await review()
    await client.post(source + "/edit", data={"name": "Updated press"})
    assert (await client.post(first + "/adopt", data=stale)).status_code == 409
    stale = await review()
    await client.post(first + "/edit", data={"name": "Local press"})
    assert (await client.post(first + "/adopt", data=stale)).status_code == 409
    assert "Local press" in (await client.get(first)).text
    assert (await client.post(first + "/adopt", data=await review())).status_code == 303
    assert "Long sets" in (await client.get(first)).text
    assert "Short sets" in (await client.get(second)).text
    assert re.search(
        f'value="{first.split("/")[-1]}"\\s+selected', (await client.get(program)).text
    )
    past = (await client.get(attempt)).text
    assert (
        "Short sets" in past and "Long sets" not in past and "Updated press" not in past
    )
    again = (await client.post(first + "/start")).headers["location"]
    active = (await client.get(again)).text
    assert f'id="exercise-{chosen}"' in active and active.count("data-set-url=") == 3
