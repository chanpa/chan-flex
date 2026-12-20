import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.models import OfficialProgram, Program, User, WorkoutExercise
from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole
from app.exercise_catalog import DEFINITIONS
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.workout_repo import WorkoutRepository
from app.services.activity_types import exercise_supported_measurements

DEFAULT_COUNT = len(DEFINITIONS)
ROOT = Path(__file__).resolve().parents[1]


def original_selection(selection):
    # Captured from the migrated SQLite databases produced by the original commands.
    fixture = Path(__file__).with_name("fixtures") / f"exercise_seed_{selection}.json"
    return json.loads(fixture.read_text(encoding="utf-8"))


def report(added, existing):
    return f"Done — {added} exercises added, {existing} existing."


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
        "category": exercise.category.value if exercise.category else None,
        "equipment": exercise.equipment.value if exercise.equipment else None,
        "description": exercise.description,
        "instructions": exercise.instructions,
        "video_url": exercise.video_url,
        "muscles": sorted(
            [link.muscle.value, link.role.value] for link in exercise.muscles
        ),
    }


async def test_follow_creates_the_same_exercises_as_default_seeding(
    tmp_path, file_db_session, client, db_session
):
    # Seed a separate database so Follow must create every Exercise itself.
    assert seed(tmp_path, "default") == report(DEFAULT_COUNT, 0)
    seeded, _ = await ExerciseRepository(file_db_session).get_all(limit=DEFAULT_COUNT)
    listing = OfficialProgram(
        id="all-defaults",
        name="All defaults",
        description="",
        progression="",
        workouts=[
            {
                "name": "All movements",
                "exercises": [{"name": exercise.name} for exercise in seeded],
            }
        ],
    )
    db_session.add(listing)
    await db_session.commit()
    response = await client.post("/discover/programs/all-defaults/follow")
    assert response.status_code == 303

    def catalog_fields(exercise):
        return {
            **exercise_fields(exercise),
            "id": exercise.id,
            "official_key": exercise.official_key,
            "requirements": exercise.requirements,
            "exercise_type": exercise.exercise_type,
            "activity_type": exercise.activity_type,
            "measurements": exercise_supported_measurements(
                exercise.activity_type, exercise.supported_measurements
            ),
            "created_by": exercise.created_by,
        }

    followed, total = await ExerciseRepository(db_session).get_all(limit=DEFAULT_COUNT)
    assert total == DEFAULT_COUNT
    assert {row.name: catalog_fields(row) for row in followed} == {
        row.name: catalog_fields(row) for row in seeded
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
        ("Barbell Bench Press", [("core", 12, 0), ("ppl", 20, 12)]),
        ("Push-Up", [("default", DEFAULT_COUNT, 0), ("default", 0, DEFAULT_COUNT)]),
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
    prescription = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=original_id,
        position=1,
        sets=3,
        reps=8,
        rest_seconds=90,
    )
    file_db_session.add(prescription)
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


async def test_make_reset_recreates_the_expanded_core_first_catalog(reset_database):
    database, output = reset_database
    assert [line for line in output.splitlines() if line.startswith("Done")] == [
        report(DEFAULT_COUNT, 0),
    ]

    engine = create_async_engine(f"sqlite+aiosqlite:///{database}")
    try:
        async with async_sessionmaker(engine)() as session:
            exercises, total = await ExerciseRepository(session).get_all(
                limit=DEFAULT_COUNT
            )
            assert total == DEFAULT_COUNT
            legacy = {**original_selection("ppl"), **original_selection("core")}
            saved = {exercise.name: exercise_fields(exercise) for exercise in exercises}
            assert {name: saved[name] for name in legacy} == legacy

            cardio = {
                "Outdoor Walking": "walking",
                "Outdoor Running": "running",
                "Treadmill Walking": "treadmill",
                "Treadmill Running": "treadmill",
                "Cycling": "cycling",
                "Stationary Cycling": "stationary_cycling",
                "Rowing": "rowing",
                "Swimming": "swimming",
                "Elliptical": "elliptical",
                "Stair Climbing": "stair_climbing",
                "Jump Rope": "jump_rope",
            }
            classification = {
                exercise.name: (
                    exercise.exercise_type.value,
                    exercise.activity_type.value if exercise.activity_type else None,
                )
                for exercise in exercises
            }
            assert {name for name in saved if name in cardio} == set(cardio)
            for name, activity in cardio.items():
                assert classification[name] == ("cardio", activity)
                assert saved[name]["category"] is None
                assert saved[name]["muscles"] == []
                assert saved[name]["description"] and saved[name]["instructions"]

            expanded = {
                name: fields
                for name, fields in saved.items()
                if name not in legacy and classification[name][0] == "strength"
            }
            assert expanded["Front Squat"]["equipment"] == "barbell"
            assert expanded["Push-Up"]["video_url"] == (
                "https://www.youtube.com/watch?v=mm6_WcoCVTA"
            )
            assert expanded["Kettlebell Swing"]["equipment"] == "kettlebell"
            assert ["abs", "primary"] in expanded["Dead Bug"]["muscles"]
            for fields in expanded.values():
                assert fields["description"] and fields["instructions"]
                assert not fields["video_url"] or fields["video_url"].startswith(
                    "https://www.youtube.com/watch?v="
                )
                assert any(role == "primary" for _, role in fields["muscles"])

            ids_before = {exercise.name: exercise.id for exercise in exercises}
        assert seed(database.parent, "default", database.name) == report(
            0, DEFAULT_COUNT
        )
        async with async_sessionmaker(engine)() as session:
            reseeded, total = await ExerciseRepository(session).get_all(
                limit=DEFAULT_COUNT
            )
            assert total == DEFAULT_COUNT
            assert {exercise.name: exercise.id for exercise in reseeded} == ids_before
    finally:
        await engine.dispose()


async def test_default_equipment_and_free_weight_movements(tmp_path, file_db_session):
    seed(tmp_path, "default")
    rows, total = await ExerciseRepository(file_db_session).get_all(limit=DEFAULT_COUNT)
    by_name = {row.name: row for row in rows}
    assert total == len(by_name) == DEFAULT_COUNT
    assert (
        by_name["Plank"].strength_unit
        == by_name["Side Plank"].strength_unit
        == "seconds"
    )
    assert all(row.requirements is not None for row in rows)
    for name, items in {
        "Pull-Up": ["pull_up_bar"],
        "Hanging Knee Raise": ["pull_up_bar"],
        "Parallel Bar Dip": ["parallel_bars"],
        "Trap Bar Deadlift": ["trap_bar", "plates"],
        "Barbell Bench Press": ["barbell", "plates", "rack", "bench"],
        "Dumbbell Bench Press": ["dumbbell", "bench"],
        "Dumbbell Step-Up": ["dumbbell", "step"],
        "Push-Up": [],
    }.items():
        assert by_name[name].requirements == items
    for name, primary, items in [
        ("Underhand Barbell Row", "lats", ["barbell", "plates"]),
        ("Barbell Rear Delt Row", "rear_delts", ["barbell", "plates"]),
        ("Barbell Reverse Curl", "brachialis", ["barbell", "plates"]),
        ("Lying Barbell Triceps Extension", "triceps", ["barbell", "plates", "bench"]),
        ("Barbell Reverse Lunge", "quads", ["barbell", "plates", "rack"]),
        ("Dumbbell Fly", "chest", ["dumbbell", "bench"]),
        ("Barbell Pullover", "lats", ["barbell", "plates", "bench"]),
        ("Dumbbell Pullover", "lats", ["dumbbell", "bench"]),
        ("Dumbbell Deadlift", "hamstrings", ["dumbbell"]),
        ("Barbell Calf Raise", "calf", ["barbell", "plates", "rack"]),
        ("Standing Dumbbell Calf Raise", "calf", ["dumbbell"]),
        ("Chest-Supported Dumbbell Row", "lats", ["dumbbell", "bench"]),
        ("Hamstring Walkout", "hamstrings", []),
        ("Barbell Upright Row", "side_delts", ["barbell", "plates"]),
        ("Dumbbell Skull Crusher", "triceps", ["dumbbell", "bench"]),
    ]:
        row = by_name[name]
        assert row.requirements == items
        assert row.equipment.value == (items[0] if items else "bodyweight")
        assert [primary, "primary"] in exercise_fields(row)["muscles"]


@pytest.mark.parametrize("customized", [False, True])
def test_upgrade_preserves_custom_and_provisions_defaults_once(tmp_path, customized):
    import sqlite3

    database = tmp_path / "test.db"

    def upgrade(target):
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", target],
            env={**os.environ, "DATABASE_URL": f"sqlite+aiosqlite:///{database}"},
            cwd=ROOT,
            check=True,
        )

    upgrade("20261217_rest")
    with sqlite3.connect(database) as db:
        db.executescript("""
        INSERT INTO users (id, google_id, email, email_verified, name, created_at)
        VALUES ('user','user','user@example.test',1,'Owner','2026-01-01');
        INSERT INTO exercises (id,name,category,equipment,created_by,created_at)
        VALUES ('seed','Pull-Up','STRENGTH','BODYWEIGHT',NULL,'2026-01-01'),
               ('custom','Push-Up','STRENGTH','BODYWEIGHT','user','2026-01-01');
        """)
        old = "A single-leg exercise that uses a stable box or bench to train the legs and hips."
        edited = "Use the step by the door."
        db.executemany(
            """INSERT INTO exercises (id,name,category,equipment,created_by,created_at,description)
            VALUES (?,?,'STRENGTH','DUMBBELL',?,'2026-01-01',?)""",
            [
                ("step", "Dumbbell Step-Up", "user" if customized else None, old),
                (
                    "alias",
                    "Dumbbell Step-Up (Official)",
                    None,
                    edited if customized else old,
                ),
            ],
        )
    upgrade("20261219_private")
    with sqlite3.connect(database) as db:
        db.execute("""INSERT INTO exercises (id,name,category,equipment,created_by,created_at,is_shared)
            VALUES ('draft','Push-Up','STRENGTH','BODYWEIGHT','user','2026-01-01',0)""")
    upgrade("20261222_workout_names")
    if not customized:
        # Both historical spellings received the correction. Resolve this
        # duplicate before crossing the one-to-one binding migration.
        with sqlite3.connect(database) as db:
            db.execute("UPDATE exercises SET created_by='user' WHERE id='alias'")
    upgrade("head")
    with sqlite3.connect(database) as db:
        assert db.execute(
            "SELECT id,created_by,is_shared,source_id FROM exercises WHERE name='Push-Up' ORDER BY id"
        ).fetchall() == [("custom", "user", 1, None), ("draft", "user", 0, None)]
        db.execute("""INSERT INTO exercises (id,name,category,equipment,created_by,created_at,is_shared,source_id,public_author)
            VALUES ('listing','Push-Up','STRENGTH','BODYWEIGHT','user','2026-01-01',1,'draft','Coach')""")
        db.execute("INSERT INTO saved_exercises VALUES ('user','listing')")
    downgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "downgrade", "20261219_private"],
        env={**os.environ, "DATABASE_URL": f"sqlite+aiosqlite:///{database}"},
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert downgrade.returncode != 0
    assert "Cannot downgrade with Community Exercises" in downgrade.stderr
    with sqlite3.connect(database) as db:
        assert db.execute(
            "SELECT source_id,public_author FROM exercises WHERE id='listing'"
        ).fetchone() == ("draft", "Coach")
        assert db.execute("SELECT * FROM saved_exercises").fetchall() == [
            ("user", "listing")
        ]
    # SQLite can commit column drops before an older downgrade refuses.
    upgrade("head")
    assert seed(tmp_path, "default") == report(DEFAULT_COUNT - 2, 2)
    upgrade("head")
    assert seed(tmp_path, "default") == report(0, DEFAULT_COUNT)
    with sqlite3.connect(database) as db:
        corrected = "A single-leg exercise that uses a stable step or box to train the legs and hips."
        descriptions = dict(
            db.execute(
                "SELECT id,description FROM exercises WHERE id IN ('step','alias')"
            )
        )
        assert descriptions == {
            "step": old if customized else corrected,
            # Only the creatorless alias is bound when the original is personal.
            "alias": corrected,
        }
        assert db.execute(
            "SELECT requirements FROM exercises WHERE id='custom'"
        ).fetchone() == (None,)
        assert json.loads(
            db.execute("SELECT requirements FROM exercises WHERE id='seed'").fetchone()[
                0
            ]
        ) == ["pull_up_bar"]
        workouts = json.loads(
            db.execute(
                "SELECT workouts FROM official_programs WHERE id='beginner-5x5'"
            ).fetchone()[0]
        )
        assert all(
            "requirements" in row
            for workout in workouts
            for row in workout["exercises"]
        )


def test_plank_upgrade_retains_rep_targets_and_results(tmp_path):
    import sqlite3

    database = tmp_path / "test.db"

    def upgrade(target):
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", target],
            env={**os.environ, "DATABASE_URL": f"sqlite+aiosqlite:///{database}"},
            cwd=ROOT,
            check=True,
        )

    upgrade("20261219_workouts")
    with sqlite3.connect(database) as db:
        db.executescript("""
        INSERT INTO exercises (id,name,category,equipment,created_at,is_shared)
        VALUES ('old','Plank','STRENGTH','BODYWEIGHT','2026-01-01',1),
               ('other','Side Plank','STRENGTH','BODYWEIGHT','2026-01-01',1);
        INSERT INTO workout_exercises (id,workout_id,exercise_id,position,sets,reps) VALUES ('p','w','old',1,2,8);
        INSERT INTO session_sets (id,session_id,workout_exercise_id,set_number,completed,reps_completed) VALUES ('set','s','p',1,1,7);
        """)
    upgrade("head")
    with sqlite3.connect(database) as db:
        assert db.execute(
            "SELECT exercise_id,reps,seconds FROM workout_exercises WHERE id='p'"
        ).fetchone() == ("old", 8, None)
        assert db.execute(
            "SELECT reps_completed,duration_seconds FROM session_sets WHERE id='set'"
        ).fetchone() == (7, None)
        assert db.execute(
            "SELECT name,strength_unit FROM exercises WHERE NOT is_archived AND name LIKE '%Plank' ORDER BY name"
        ).fetchall() == [("Plank", "seconds"), ("Side Plank", "seconds")]
        assert db.execute(
            "SELECT strength_unit,official_key FROM exercises WHERE id='old'"
        ).fetchone() == ("reps", None)
        assert db.execute("""
            SELECT old.id,replacement.official_key FROM exercises old JOIN exercises replacement
            ON replacement.id=old.timed_replacement_id ORDER BY old.id
        """).fetchall() == [("old", "Plank"), ("other", "Side Plank")]


@pytest.mark.parametrize("with_originals", [True, False])
def test_plank_upgrade_ignores_unrelated_legacy_names(tmp_path, with_originals):
    import sqlite3

    database = tmp_path / "test.db"

    def migrate(direction, target):
        subprocess.run(
            [sys.executable, "-m", "alembic", direction, target],
            env={**os.environ, "DATABASE_URL": f"sqlite+aiosqlite:///{database}"},
            cwd=ROOT,
            check=True,
        )

    migrate("upgrade", "20261219_workouts")
    names = ("Plank", "Side Plank")
    with sqlite3.connect(database) as db:
        for name in names:
            rows = [(name + " unrelated", name + " (legacy reps)", "CHEST")]
            if with_originals:
                rows.append((name + " original", name, "ABS"))
            for key, label, muscle in rows:
                db.execute(
                    """INSERT INTO exercises (id,name,category,equipment,created_at,is_shared,description)
                    VALUES (?,?,'STRENGTH','BODYWEIGHT','2026-01-01',1,?)""",
                    (key, label, key),
                )
                db.execute(
                    "INSERT INTO exercise_muscles VALUES (?,?,'PRIMARY')", (key, muscle)
                )
        db.execute("UPDATE exercises SET is_archived=1 WHERE id='Side Plank original'")
        before = db.execute("SELECT * FROM exercises ORDER BY id").fetchall()
        muscles = db.execute(
            "SELECT * FROM exercise_muscles ORDER BY exercise_id"
        ).fetchall()

    migrate("upgrade", "head")
    with sqlite3.connect(database) as db:
        mapped = db.execute("""SELECT old.id,old.is_archived,new.name FROM exercises old
            JOIN exercises new ON old.timed_replacement_id=new.id ORDER BY new.name""").fetchall()
        assert mapped == (
            [(name + " original", 1, name) for name in names] if with_originals else []
        )
        assert (
            db.execute("""SELECT name,description,muscle,role FROM exercises
            JOIN exercise_muscles ON exercise_id=id WHERE strength_unit='seconds' ORDER BY name""").fetchall()
            == (
                [(name, name + " original", "ABS", "PRIMARY") for name in names]
                if with_originals
                else []
            )
        )
        assert (
            db.execute("""SELECT name,description,muscle,is_archived FROM exercises
            JOIN exercise_muscles ON exercise_id=id WHERE id LIKE '% unrelated' ORDER BY name""").fetchall()
            == [
                (name + " (legacy reps)", name + " unrelated", "CHEST", 0)
                for name in names
            ]
        )

    migrate("downgrade", "20261219_workouts")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT * FROM exercises ORDER BY id").fetchall() == before
        assert (
            db.execute("SELECT * FROM exercise_muscles ORDER BY exercise_id").fetchall()
            == muscles
        )


HOLD_REQUIREMENTS = {
    "Leg Extension Hold": ["leg_extension"],
    "Wall Sit": [],
    "Spanish Squat Hold": ["resistance_band", "band_anchor"],
    "Standing Calf Raise Hold": [],
    "Single-Leg Calf Raise Hold": [],
    "Dumbbell Calf Raise Hold": ["dumbbell"],
    "Bent-Knee Calf Raise Hold": [],
    "Seated Calf Raise Hold": ["seated_calf_raise"],
    "Push-Up Hold": [],
    "Wall Press Hold": [],
    "Dumbbell Bench Press Hold": ["dumbbell", "bench"],
    "Wall External Rotation Hold": [],
    "Cable External Rotation Hold": ["cable", "cable_handle"],
    "Dumbbell Curl Hold": ["dumbbell"],
    "Cable Curl Hold": ["cable", "cable_handle"],
    "Self-Resisted Curl Hold": [],
    "Dumbbell Wrist Extension Hold": ["dumbbell"],
    "Self-Resisted Wrist Extension": [],
    "Dumbbell Wrist Flexion Hold": ["dumbbell"],
    "Self-Resisted Wrist Flexion": [],
    "Cable Triceps Pushdown Hold": ["cable", "pushdown_attachment"],
}


async def test_official_holds(tmp_path, file_db_session):
    from app.services.equipment import fits_setup
    from app.services.exercise_revisions import official_id

    seed(tmp_path, "default")
    rows, _ = await ExerciseRepository(file_db_session).get_all(limit=DEFAULT_COUNT)
    timed = {row.name: row for row in rows if row.strength_unit == "seconds"}
    assert timed.keys() >= HOLD_REQUIREMENTS.keys() | {"Plank", "Side Plank"}
    for name, items in HOLD_REQUIREMENTS.items():
        row = timed[name]
        assert row.id == official_id(name)
        assert row.requirements == items
        assert fits_setup("bodyweight", frozenset(items)) == (not items)
        assert fits_setup("barbell", frozenset(items)) == (not items)
        assert fits_setup("dumbbell", frozenset(items)) == (
            not items or name.startswith("Dumbbell")
        )
        assert fits_setup("resistance_bands", frozenset(items)) == (
            not items or name == "Spanish Squat Hold"
        )
        assert fits_setup("full_gym", frozenset(items)) == (
            not name.startswith(("Cable", "Spanish"))
        )
