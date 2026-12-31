import html
import json
import os
import re
import sqlite3
import subprocess
import sys

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.models import Exercise, Program, User, Workout
from app.db.models.exercise import Equipment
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
    assert path in (await client.get("/workouts/archived")).text
    assert 'href="/workouts/archived"' in (await client.get(path)).text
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


async def test_saved_alternative_editor_distinguishes_private_exercise(
    client, db_session, workout_with_exercise, user
):
    shared = workout_with_exercise["exercise"]
    private = Exercise(name=shared.name, is_shared=False, created_by=user.id)
    db_session.add(private)
    await db_session.commit()
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    original = f"/programs/{program.id}/workouts/{workout.id}"

    async def options(path):
        return re.findall(
            r'data-workout-exercise-id="([^"]+)"', (await client.get(path)).text
        )

    (primary,) = await options(original)
    added = await client.post(
        original + "/exercises",
        data={
            "alternative_to": primary,
            "exercise_id": private.id,
            "sets": 2,
            "reps": 8,
        },
    )
    assert added.status_code == 303
    saved = (await client.post(original + "/save")).headers["location"]
    catalog, alternative = await options(saved)
    for option, exercise, expected in [
        (catalog, shared, False),
        (alternative, private, True),
    ]:
        page = await client.get(saved, params={"edit_id": option})
        selected = re.search(r'data-selected="([^"]+)"', page.text)[1]
        selection = json.loads(html.unescape(selected))
        assert selection["id"] == exercise.id
        assert selection["private"] is expected


async def test_review_same_name_replacement(
    client, db_session, workout_with_exercise, user
):
    shared = workout_with_exercise["exercise"]
    shared.public_author = "Avery"
    shared.instructions = "Grip the bar"
    private = Exercise(
        name=shared.name,
        is_shared=False,
        created_by=user.id,
        equipment=Equipment.DUMBBELL,
        instructions="Press each side",
    )
    db_session.add(private)
    await db_session.commit()
    workouts = f"/programs/{workout_with_exercise['program'].id}/workouts"
    original = f"{workouts}/{workout_with_exercise['workout'].id}"
    source = (await client.post(original + "/save")).headers["location"]
    placement = (
        await client.post(workouts + "/copy", data={"source_id": source.split("/")[-1]})
    ).headers["location"]
    option = re.search(
        r'data-workout-exercise-id="([^"]+)"', (await client.get(source)).text
    )[1]
    edited = await client.post(
        source + "/exercises",
        data={"exercise_id": private.id, "edit_id": option, "sets": 2, "reps": 8},
    )
    assert edited.status_code == 303
    page = await client.get(placement + "/review")
    current, proposed = re.split(r"Library source\s*</h2>", page.text)
    assert "barbell" in current and "Requirements unknown" in current
    assert "dumbbell" in proposed
    assert "Grip the bar" in current and "Press each side" in proposed
    assert "Regression Exercise · By Avery" in current
    assert "Regression Exercise" in proposed and ">Private<" in proposed


@pytest.mark.parametrize("url", ["sqlite://", "postgresql://"])
@pytest.mark.parametrize("direction", ["upgrade", "downgrade"])
def test_workout_migration_offline_sql(url, direction):
    revisions = ["20261219_sharing", "20261219_workouts"]
    if direction == "downgrade":
        revisions.reverse()
    sql = subprocess.check_output(
        [sys.executable, "-m", "alembic", direction, ":".join(revisions), "--sql"],
        env={**os.environ, "DATABASE_URL": url},
        text=True,
    )
    assert "workout_name" in sql and "source_option_id" in sql
    if direction == "upgrade":
        assert "ck_workout_owner" in sql and "UPDATE workout_sessions" in sql
    else:
        assert "program_id" in sql and "NOT NULL" in sql


async def test_preview_duplicate_library_workouts_before_copying(
    client, workout_with_exercise
):
    paths = []
    for notes in ["Light", "Heavy"]:
        response = await client.post(
            "/workouts", data={"name": "Press", "notes": notes}
        )
        paths.append(response.headers["location"])
    program = workout_with_exercise["program"].id
    page = await client.get(f"/programs/{program}/workouts/new")
    for number, path in enumerate(sorted(paths), 1):
        label = f"Press ({number})"
        assert label in page.text
        assert f'href="{path}"' in page.text and f"Preview {label}" in page.text
    await client.post("/workouts", data={"name": "Press (1)"})
    page = await client.get(f"/programs/{program}/workouts/new")
    for number in (1, 2, 3):
        assert page.text.count(f"Preview Press ({number})") == 1


def test_offline_downgrade_keeps_history_when_library_blocks_it():
    sql = subprocess.check_output(
        [
            sys.executable,
            "-m",
            "alembic",
            "downgrade",
            "20261219_workouts:20261219_sharing",
            "--sql",
        ],
        env={**os.environ, "DATABASE_URL": "sqlite://"},
        text=True,
    )
    db = sqlite3.connect(":memory:")
    try:
        db.executescript("""
            CREATE TABLE workouts(id, program_id, name, day_number, notes, is_archived, library_user_id);
            INSERT INTO workouts VALUES ('w', NULL, 'Push', NULL, NULL, 0, 'user');
            CREATE TABLE workout_sessions(id, workout_name);
            INSERT INTO workout_sessions VALUES ('s', 'Historical name');
            CREATE TABLE workout_exercises(id, source_option_id);
        """)
        with pytest.raises(sqlite3.IntegrityError):
            db.executescript(sql)
        assert db.execute("SELECT workout_name FROM workout_sessions").fetchone() == (
            "Historical name",
        )
    finally:
        db.close()


@pytest.mark.parametrize("change", [{"load_kg": 5}, {"side": "left"}])
async def test_pre_upgrade_library_revision_detects_strength_edits(
    client, db_session, user, workout_with_exercise, change
):
    from app.db.models import WorkoutExercise

    option = WorkoutExercise(
        id="original",
        exercise=Exercise(id="bench", name="Bench Press"),
        sets=3,
        reps=8,
        position=1,
        published_equipment={"requirements": None},
    )
    source = Workout(
        id="press", name="Press", library_user_id=user.id, exercises=[option]
    )
    db_session.add(source)
    placement = workout_with_exercise["workout"]
    placement.source_workout_id = source.id
    # Saved by the 20261219_workouts version for this 3 × 8 source.
    placement.source_revision = (
        "bc2ef78bb84a782cf3faeb39424fdb8eac5169e8267a93e702386826a19a41c8"
    )
    await db_session.commit()
    review = f"/programs/{placement.program_id}/workouts/{placement.id}/review"
    assert "still at the copied revision" in (await client.get(review)).text
    for field, value in change.items():
        setattr(option, field, value)
    await db_session.commit()
    assert "The Library source has changed" in (await client.get(review)).text


async def test_draft_retries_are_atomic(client, workout_with_exercise):
    option = {
        "exercise_id": workout_with_exercise["exercise"].id,
        "sets": "2",
        "reps": "9",
    }
    data = {
        "name": "Evening draft",
        "draft_id": "93ea278e-4e31-4cf5-81e6-17b52662f111",
        "positions": json.dumps([[option]]),
    }
    for invalid in [
        {"cover": "../file"},
        {"cover": "6"},
        *[
            {"positions": json.dumps([[option], [{**option, **patch}]])}
            for patch in (
                {"sets": "0"},
                {"side": "invalid"},
                {"rest_seconds": "-1"},
                {"load_kg": "nan"},
                {"seconds": "10"},
            )
        ],
    ]:
        assert (await client.post("/workouts", data=data | invalid)).status_code == 422
        assert "Evening draft" not in (await client.get("/workouts")).text
    saved = (await client.post("/workouts", data=data)).headers["location"]
    assert (await client.post("/workouts", data=data)).headers["location"] == saved
    page = await client.get(saved)
    assert "2 sets × 9 reps" in " ".join(re.sub("<[^>]+>", " ", page.text).split())
    assert "var(--cover-0)" in page.text


def test_workout_cover_legacy_writers(tmp_path):
    from tests.sqlite_migrations import upgrade

    database = tmp_path / "covers.db"
    upgrade(database, "20261226_weekly_goal")
    insert = "INSERT INTO workouts (id, name, library_user_id) VALUES (?, 'Lift','1')"
    with sqlite3.connect(database) as db:
        db.execute(
            "INSERT INTO users (id,google_id,email) VALUES ('1','old','old@test')"
        )
        db.execute(insert, ("a",))
    upgrade(database, "20261227_workout_cover")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT cover FROM workouts").fetchone() == (None,)
        db.execute("UPDATE workouts SET cover=5")
        db.execute(insert, ("b",))
    upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT cover FROM workouts ORDER BY id").fetchall() == [
            (5,),
            (None,),
        ]


async def test_edit_prescription_draft(client, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    row = workout_with_exercise["workout_exercise"]
    path = f"/programs/{workout.program_id}/workouts/{workout.id}"
    page = await client.get(path + "/draft")
    assert page.status_code == 200
    token = re.search(r'name="edit_revision"\s+value="([^"]+)"', page.text)[1]
    choice = dict(source="0", exercise_id=row.exercise_id, sets="4", reps="7")
    data = dict(name="Revised", edit_revision=token, positions=json.dumps([[choice]]))
    invalid = json.dumps([[choice], [choice]])
    assert (
        await client.post(path + "/draft", data=dict(data, positions=invalid))
    ).status_code == 422
    added = dict(exercise_id=row.exercise_id, sets="2", reps="15")
    data["positions"] = json.dumps([[added], [choice]])
    response = await client.post(path + "/draft", data=data)
    assert response.status_code == 303
    assert response.headers["location"] == path
    stale = dict(data, positions="[]")
    assert (await client.post(path + "/draft", data=stale)).status_code == 409
    detail = await client.get(path)
    assert f'data-workout-exercise-id="{row.id}"' in detail.text
    assert "2 sets × 15 reps" in " ".join(re.sub("<[^>]+>", " ", detail.text).split())
    assert "4 sets × 7 reps" in " ".join(re.sub("<[^>]+>", " ", detail.text).split())


async def test_active_session_blocks_draft_save(client, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    path = f"/programs/{workout.program_id}/workouts/{workout.id}"
    page = await client.get(path + "/draft")
    token = re.search(r'name="edit_revision"\s+value="([^"]+)"', page.text)[1]
    assert (await client.post(path + "/start")).status_code == 303
    data = dict(name="Discarded", edit_revision=token, positions="[]")
    assert (await client.post(path + "/draft", data=data)).status_code == 409
    assert "Regression Exercise" in (await client.get(path)).text


@pytest.mark.parametrize("query", ["", "?nested=1"])
async def test_workout_save_announces_progress(client, query):
    response = await client.get("/workouts/new" + query)
    assert response.status_code == 200
    draft = response.text.split('id="workout-draft"', 1)[1].split("</form>", 1)[0]
    assert 'data-saving role="status"' in draft
    assert 'form="workout-draft"' in response.text
