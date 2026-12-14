import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.models import Program, User
from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.workout_repo import WorkoutRepository

ROOT = Path(__file__).resolve().parents[1]


def original_selection(selection):
    # Captured from the migrated SQLite databases produced by the original commands.
    fixture = Path(__file__).with_name("fixtures") / f"exercise_seed_{selection}.json"
    return json.loads(fixture.read_text(encoding="utf-8"))


def report(added, skipped):
    return f"Done — {added} exercises added, {skipped} skipped."


def seed(tmp_path, selection, database_name="test.db"):
    command = subprocess.run(
        [sys.executable, "-m", "seed_catalog", selection],
        env={
            **os.environ,
            "DATABASE_URL": f"sqlite+aiosqlite:///{tmp_path / database_name}",
        },
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert command.returncode == 0, command.stderr
    return command.stdout.strip()


def exercise_fields(exercise):
    return {
        "category": exercise.category.value,
        "equipment": exercise.equipment.value,
        "description": exercise.description,
        "instructions": exercise.instructions,
        "video_url": exercise.video_url,
        "muscles": sorted(
            [link.muscle.value, link.role.value] for link in exercise.muscles
        ),
    }


@pytest.mark.parametrize(("selection", "count"), [("core", 12), ("ppl", 32)])
async def test_seeding_one_selection_preserves_its_definitions(
    selection, count, tmp_path, file_db_session
):
    assert seed(tmp_path, selection) == report(count, 0)
    exercises, total = await ExerciseRepository(file_db_session).get_all(limit=100)
    assert total == count
    assert {
        exercise.name: exercise_fields(exercise) for exercise in exercises
    } == original_selection(selection)


@pytest.mark.parametrize(
    ("first", "second", "first_count", "second_added"),
    [("core", "ppl", 12, 20), ("ppl", "core", 32, 0)],
)
async def test_first_selection_wins_and_reruns_preserve_ids(
    first, second, first_count, second_added, tmp_path, file_db_session
):
    repository = ExerciseRepository(file_db_session)
    assert seed(tmp_path, first) == report(first_count, 0)
    first_exercises, _ = await repository.get_all(limit=100)
    first_ids = {exercise.name: exercise.id for exercise in first_exercises}
    await file_db_session.rollback()

    assert seed(tmp_path, second) == report(second_added, 12)
    combined, total = await repository.get_all(limit=100)
    assert total == 32
    assert {exercise.name: exercise_fields(exercise) for exercise in combined} == {
        **original_selection(second),
        **original_selection(first),
    }
    combined_ids = {exercise.name: exercise.id for exercise in combined}
    assert {name: combined_ids[name] for name in first_ids} == first_ids
    await file_db_session.rollback()

    assert seed(tmp_path, "core") == report(0, 12)
    assert seed(tmp_path, "ppl") == report(0, 32)
    rerun, total = await repository.get_all(limit=100)
    assert total == 32
    assert {exercise.name: exercise.id for exercise in rerun} == combined_ids
    assert {exercise.name: exercise_fields(exercise) for exercise in rerun} == {
        **original_selection(second),
        **original_selection(first),
    }


@pytest.mark.parametrize(
    ("name", "runs"),
    [
        ("Barbell Bench Press", [("core", 11, 1), ("ppl", 20, 12)]),
        ("Push-Up", [("default", 59, 1), ("default", 0, 60)]),
    ],
)
async def test_existing_edited_exercise_keeps_its_workout_reference(
    name, runs, tmp_path, file_db_session
):
    user = User(email="catalog@example.test", google_id="catalog-owner")
    file_db_session.add(user)
    await file_db_session.flush()
    program = Program(user_id=user.id, name="Existing Program")
    file_db_session.add(program)
    await file_db_session.flush()
    workouts = WorkoutRepository(file_db_session)
    workout = await workouts.create(program.id, name="Existing Workout", day_number=1)
    original_id = await ExerciseRepository(file_db_session).create(
        {
            "name": name,
            "category": ExerciseCategory.STRENGTH,
            "equipment": Equipment.BARBELL,
            "description": "Use the narrow grip from my training plan.",
            "muscles": [{"muscle": MuscleGroup.TRICEPS, "role": MuscleRole.PRIMARY}],
        },
        user.id,
    )
    assert original_id is not None
    prescription = await workouts.add_exercise(
        workout.id, original_id, sets=3, reps=8, rest_seconds=90, notes=None
    )
    await file_db_session.commit()

    for selection, added, skipped in runs:
        assert seed(tmp_path, selection) == report(added, skipped)
    reopened = await workouts.get_by_id(workout.id, program.id, fresh=True)
    (saved_prescription,) = reopened.exercises
    assert saved_prescription.id == prescription.id
    assert saved_prescription.exercise_id == original_id
    assert saved_prescription.exercise.created_by == user.id
    assert saved_prescription.exercise.description == (
        "Use the narrow grip from my training plan."
    )
    assert exercise_fields(saved_prescription.exercise)["muscles"] == [
        ["triceps", "primary"]
    ]


async def test_make_reset_recreates_the_expanded_core_first_catalog(tmp_path):
    for entry in ("alembic", "alembic.ini", "scripts"):
        (tmp_path / entry).symlink_to(ROOT / entry)

    database = tmp_path / "chanflex.db"
    database.write_text("A disposable database left over from a previous run.")
    env = {**os.environ, "PYTHONPATH": str(ROOT), "UV_PROJECT": str(ROOT)}
    env.pop("DATABASE_URL", None)
    command = subprocess.run(
        ["make", "-f", str(ROOT / "Makefile"), "reset"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert command.returncode == 0, command.stdout + command.stderr
    assert [
        line for line in command.stdout.splitlines() if line.startswith("Done")
    ] == [
        report(60, 0),
    ]

    engine = create_async_engine(f"sqlite+aiosqlite:///{database}")
    try:
        async with async_sessionmaker(engine)() as session:
            exercises, total = await ExerciseRepository(session).get_all(limit=100)
            assert total == 60
            legacy = {**original_selection("ppl"), **original_selection("core")}
            saved = {exercise.name: exercise_fields(exercise) for exercise in exercises}
            assert {name: saved[name] for name in legacy} == legacy

            expanded = {
                name: fields for name, fields in saved.items() if name not in legacy
            }
            assert expanded["Front Squat"]["equipment"] == "barbell"
            assert expanded["Push-Up"]["video_url"] == (
                "https://www.youtube.com/watch?v=vh72hbUqqfs"
            )
            assert expanded["Kettlebell Swing"]["equipment"] == "kettlebell"
            assert ["abs", "primary"] in expanded["Dead Bug"]["muscles"]
            for fields in expanded.values():
                assert fields["description"] and fields["instructions"]
                assert fields["video_url"].startswith(
                    "https://www.youtube.com/watch?v="
                )
                assert any(role == "primary" for _, role in fields["muscles"])

            ids_before = {exercise.name: exercise.id for exercise in exercises}
        assert seed(tmp_path, "default", database.name) == report(0, 60)
        async with async_sessionmaker(engine)() as session:
            reseeded, total = await ExerciseRepository(session).get_all(limit=100)
            assert total == 60
            assert {exercise.name: exercise.id for exercise in reseeded} == ids_before
    finally:
        await engine.dispose()
