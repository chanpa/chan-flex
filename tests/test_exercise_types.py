import html
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest
from sqlalchemy import event

from app.db.models import Exercise, ExerciseMuscle
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)
from tests import sqlite_migrations

ROOT = Path(__file__).resolve().parents[1]
PREVIOUS_MIGRATION = "20261213_personal_timezone"
EXERCISE_TYPE_MIGRATION = "20261214_exercise_types"
PROGRAM_RUN_PARENT = "20261214_cardio_timers"


@pytest.mark.parametrize(
    ("direction", "revisions", "statements"),
    [
        (
            "upgrade",
            f"{PREVIOUS_MIGRATION}:head",
            (
                ("CREATE TYPE exercisetype", "ADD COLUMN exercise_type"),
                ("CREATE TYPE activitytype", "ADD COLUMN activity_type"),
            ),
        ),
        (
            "downgrade",
            f"{EXERCISE_TYPE_MIGRATION}:{PREVIOUS_MIGRATION}",
            (
                ("DROP COLUMN exercise_type", "DROP TYPE exercisetype"),
                ("DROP COLUMN activity_type", "DROP TYPE activitytype"),
            ),
        ),
    ],
)
def test_postgresql_migration_orders_native_enum_ddl(direction, revisions, statements):
    command = subprocess.run(
        [sys.executable, "-m", "alembic", direction, revisions, "--sql"],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": "postgresql+psycopg://localhost/test"},
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    for before, after in statements:
        assert command.stdout.index(before) < command.stdout.index(after)


def test_activity_type_rules_define_supported_measurements_and_units():
    from app.services.activity_types import (
        DistanceUnit,
        Measurement,
        RateUnit,
        exercise_supported_measurements,
        measurement_unit,
        rules_for,
        supported_measurements,
    )

    running = rules_for(ActivityType.RUNNING)
    assert running.distance_unit is DistanceUnit.KILOMETRES
    assert running.default_comparison == "Pace"
    assert running.preferred_rate is RateUnit.PACE_PER_KM
    assert supported_measurements(ActivityType.RUNNING) == (
        Measurement.DURATION,
        Measurement.DISTANCE,
        Measurement.HEART_RATE,
        Measurement.CALORIES,
    )

    treadmill = rules_for(ActivityType.TREADMILL)
    assert treadmill.preferred_rate is RateUnit.PACE_PER_KM
    assert Measurement.INCLINE in supported_measurements(ActivityType.TREADMILL)
    assert measurement_unit(Measurement.DISTANCE, ActivityType.TREADMILL) == "km"

    rowing = rules_for(ActivityType.ROWING)
    assert rowing.distance_unit is DistanceUnit.METRES
    assert rowing.preferred_rate is RateUnit.PACE_PER_500M
    assert Measurement.POWER in supported_measurements(ActivityType.ROWING)
    assert measurement_unit(Measurement.DISTANCE, ActivityType.ROWING) == "m"

    assert supported_measurements(ActivityType.STAIR_CLIMBING) == (
        Measurement.DURATION,
        Measurement.FLOORS,
        Measurement.HEART_RATE,
        Measurement.CALORIES,
    )
    assert supported_measurements(ActivityType.JUMP_ROPE) == (
        Measurement.DURATION,
        Measurement.JUMPS,
        Measurement.HEART_RATE,
        Measurement.CALORIES,
    )

    other = supported_measurements(
        ActivityType.OTHER, ["distance", "incline", "calories"]
    )
    assert other == (
        Measurement.DURATION,
        Measurement.DISTANCE,
        Measurement.INCLINE,
        Measurement.CALORIES,
    )
    assert measurement_unit(Measurement.DISTANCE, ActivityType.OTHER) == "km"
    assert exercise_supported_measurements(
        ActivityType.OTHER, ["distance", "calories"]
    ) == (
        Measurement.DURATION,
        Measurement.DISTANCE,
        Measurement.CALORIES,
    )
    assert exercise_supported_measurements(None, None) == ()

    with pytest.raises(ValueError):
        supported_measurements(ActivityType.OTHER, ["not-a-measurement"])


def test_migration_preserves_existing_programs_and_sessions_on_repeated_upgrade(
    tmp_path,
):
    database = tmp_path / "legacy.db"
    sqlite_migrations.upgrade(database, PROGRAM_RUN_PARENT)

    connection = sqlite3.connect(database)
    connection.executescript(
        """
        INSERT INTO users (id, google_id, email, email_verified, name, created_at)
        VALUES
            ('legacy-user', 'legacy-google', 'legacy@example.test', 1, 'Legacy', '2026-01-01 00:00:00'),
            ('second-user', 'second-google', 'second@example.test', 1, 'Second', '2026-01-01 00:00:00');

        INSERT INTO exercises (id, name, category, equipment, created_at)
        VALUES
            ('legacy-cardio', 'Legacy Cardio', 'CARDIO', 'OTHER', '2026-01-01 00:00:00'),
            ('legacy-strength', 'Legacy Squat', 'STRENGTH', 'BARBELL', '2026-01-01 00:00:00');
        UPDATE exercises SET exercise_type = 'CARDIO', activity_type = 'RUNNING'
        WHERE id = 'legacy-cardio';

        INSERT INTO exercise_muscles (exercise_id, muscle, role)
        VALUES
            ('legacy-cardio', 'QUAD', 'PRIMARY'),
            ('legacy-strength', 'QUAD', 'PRIMARY');

        INSERT INTO programs (id, user_id, name, created_at, updated_at, is_archived)
        VALUES
            ('legacy-program', 'legacy-user', 'Legacy Program', '2026-01-01 00:00:00', '2026-01-01 00:00:00', 0),
            ('archived-program', 'second-user', 'Archived Program', '2026-01-01 00:00:00', '2026-01-01 00:00:00', 1);

        INSERT INTO workouts (id, program_id, name, day_number, is_archived)
        VALUES
            ('legacy-workout', 'legacy-program', 'Legacy Workout', 1, 0),
            ('archived-workout', 'archived-program', 'Archived Workout', 1, 0);

        INSERT INTO workout_exercises (id, workout_id, exercise_id, position, sets, reps, is_archived)
        VALUES
            ('legacy-we-cardio', 'legacy-workout', 'legacy-cardio', 1, 3, 10, 0),
            ('legacy-we-strength', 'legacy-workout', 'legacy-strength', 2, 5, 5, 0),
            ('archived-we-strength', 'archived-workout', 'legacy-strength', 1, 4, 8, 0);

        INSERT INTO workout_sessions (id, user_id, workout_id, started_at, finished_at, notes)
        VALUES
            ('legacy-session', 'legacy-user', 'legacy-workout', '2026-01-02 10:00:00', '2026-01-02 11:00:00', 'Old notes'),
            ('legacy-active-session', 'legacy-user', 'legacy-workout', '2026-01-04 10:00:00', NULL, 'In progress notes'),
            ('archived-session', 'second-user', 'archived-workout', '2026-01-03 10:00:00', '2026-01-03 11:00:00', 'Archived notes');

        INSERT INTO session_sets (id, session_id, workout_exercise_id, set_number, completed, completed_at, weight_kg, reps_completed)
        VALUES
            ('legacy-set-cardio', 'legacy-session', 'legacy-we-cardio', 1, 1, '2026-01-02 10:10:00', 10.0, 12),
            ('legacy-set-strength', 'legacy-session', 'legacy-we-strength', 1, 1, '2026-01-02 10:20:00', 100.0, 5),
            ('legacy-active-set', 'legacy-active-session', 'legacy-we-strength', 1, 1, '2026-01-04 10:20:00', 90.0, 5),
            ('archived-set-strength', 'archived-session', 'archived-we-strength', 1, 1, '2026-01-03 10:20:00', 80.0, 8);

        INSERT INTO cardio_results
            (session_id, workout_exercise_id, duration_seconds, measurements, notes, completed_at)
        VALUES
            ('legacy-session', 'legacy-we-cardio', 1800, '{"distance": 5.2, "calories": 300}', 'Steady run', '2026-01-02 10:30:00'),
            ('legacy-active-session', 'legacy-we-cardio', 900, '{"distance": 2.5}', 'Warm-up', '2026-01-04 10:30:00');
        """
    )
    connection.commit()
    connection.row_factory = sqlite3.Row

    def migration_snapshot():
        return {
            table: [tuple(row) for row in connection.execute(query).fetchall()]
            for table, query in {
                "programs": "SELECT id, user_id, is_archived FROM programs ORDER BY id",
                "workouts": "SELECT id, program_id FROM workouts ORDER BY id",
                "workout_exercises": "SELECT id, workout_id, exercise_id, position, sets, reps FROM workout_exercises ORDER BY id",
                "sessions": "SELECT id, user_id, workout_id, started_at, finished_at, notes FROM workout_sessions ORDER BY id",
                "sets": "SELECT id, session_id, workout_exercise_id, set_number, completed, completed_at, weight_kg, reps_completed FROM session_sets ORDER BY id",
                "cardio": "SELECT session_id, workout_exercise_id, duration_seconds, measurements, notes, completed_at FROM cardio_results ORDER BY session_id, workout_exercise_id",
            }.items()
        }

    before = migration_snapshot()
    sqlite_migrations.upgrade(database, "head")
    after_first_upgrade = migration_snapshot()
    assert after_first_upgrade == before
    assert (
        connection.execute(
            "SELECT COUNT(*) FROM workouts WHERE reminder IS NOT NULL OR recommendation IS NOT NULL OR publication_key IS NOT NULL"
        ).fetchone()[0]
        == 0
    )
    for table, field in (("workouts", "role"), ("workout_sessions", "workout_role")):
        assert {
            row[0] for row in connection.execute(f"SELECT {field} FROM {table}")
        } == {"regular"}
    assert (
        connection.execute(
            "SELECT id FROM workout_sessions WHERE pending_choices IS NOT NULL"
        ).fetchall()
        == []
    )
    exercises = {
        row["id"]: dict(row)
        for row in connection.execute("SELECT * FROM exercises").fetchall()
    }
    assert exercises["legacy-cardio"]["category"] == "CARDIO"
    assert exercises["legacy-cardio"]["equipment"] == "OTHER"
    assert exercises["legacy-cardio"]["exercise_type"] == "CARDIO"
    assert exercises["legacy-cardio"]["activity_type"] == "RUNNING"
    assert exercises["legacy-cardio"]["supported_measurements"] is None
    assert exercises["legacy-strength"]["category"] == "STRENGTH"
    assert exercises["legacy-strength"]["equipment"] == "BARBELL"
    assert exercises["legacy-strength"]["exercise_type"] == "STRENGTH"
    assert exercises["legacy-strength"]["activity_type"] is None

    prescriptions = connection.execute(
        "SELECT id, exercise_id, sets, reps FROM workout_exercises WHERE workout_id = 'legacy-workout' ORDER BY position"
    ).fetchall()
    assert [tuple(row) for row in prescriptions] == [
        ("legacy-we-cardio", "legacy-cardio", 3, 10),
        ("legacy-we-strength", "legacy-strength", 5, 5),
    ]
    sets = connection.execute(
        "SELECT id, workout_exercise_id, weight_kg, reps_completed FROM session_sets ORDER BY id"
    ).fetchall()
    assert [tuple(row) for row in sets] == [
        ("archived-set-strength", "archived-we-strength", 80.0, 8),
        ("legacy-active-set", "legacy-we-strength", 90.0, 5),
        ("legacy-set-cardio", "legacy-we-cardio", 10.0, 12),
        ("legacy-set-strength", "legacy-we-strength", 100.0, 5),
    ]
    assert connection.execute(
        "SELECT session_id, workout_exercise_id, duration_seconds, measurements, notes "
        "FROM cardio_results"
    ).fetchone()[:5] == (
        "legacy-session",
        "legacy-we-cardio",
        1800,
        '{"distance": 5.2, "calories": 300}',
        "Steady run",
    )
    runs = connection.execute(
        "SELECT id, program_id, started_on, provisional_started_at FROM program_runs ORDER BY program_id"
    ).fetchall()
    assert [tuple(run) for run in runs] == [
        ("archived-program", "archived-program", "2026-01-03 10:00:00", None),
        ("legacy-program", "legacy-program", "2026-01-02 10:00:00", None),
    ]
    assert [
        tuple(row)
        for row in connection.execute(
            "SELECT id, program_run_id FROM workout_sessions ORDER BY id"
        )
    ] == [
        ("archived-session", "archived-program"),
        ("legacy-active-session", "legacy-program"),
        ("legacy-session", "legacy-program"),
    ]
    assert connection.execute(
        "SELECT id, user_id, workout_id, started_at, finished_at, notes, program_run_id "
        "FROM workout_sessions WHERE id = 'legacy-active-session'"
    ).fetchone()[:] == (
        "legacy-active-session",
        "legacy-user",
        "legacy-workout",
        "2026-01-04 10:00:00",
        None,
        "In progress notes",
        "legacy-program",
    )
    assert connection.execute(
        "SELECT id, session_id, workout_exercise_id, set_number, completed, completed_at, weight_kg, reps_completed "
        "FROM session_sets WHERE session_id = 'legacy-active-session'"
    ).fetchone()[:] == (
        "legacy-active-set",
        "legacy-active-session",
        "legacy-we-strength",
        1,
        1,
        "2026-01-04 10:20:00",
        90.0,
        5,
    )
    assert connection.execute(
        "SELECT session_id, workout_exercise_id, duration_seconds, measurements, notes, completed_at "
        "FROM cardio_results WHERE session_id = 'legacy-active-session'"
    ).fetchone()[:] == (
        "legacy-active-session",
        "legacy-we-cardio",
        900,
        '{"distance": 2.5}',
        "Warm-up",
        "2026-01-04 10:30:00",
    )
    assert connection.execute(
        "SELECT id, user_id, workout_id, finished_at, notes FROM workout_sessions "
        "WHERE id = 'legacy-session'"
    ).fetchone()[:] == (
        "legacy-session",
        "legacy-user",
        "legacy-workout",
        "2026-01-02 11:00:00",
        "Old notes",
    )
    run_snapshot = [
        tuple(row)
        for row in connection.execute(
            "SELECT id, program_id, started_on, provisional_started_at FROM program_runs ORDER BY id"
        )
    ]
    sqlite_migrations.upgrade(database, "head")
    assert migration_snapshot() == before
    assert [
        tuple(row)
        for row in connection.execute(
            "SELECT id, program_id, started_on, provisional_started_at FROM program_runs ORDER BY id"
        )
    ] == run_snapshot
    assert connection.execute("SELECT COUNT(*) FROM program_runs").fetchone()[0] == 2
    assert (
        connection.execute(
            "SELECT COUNT(*) FROM workout_sessions WHERE program_run_id IS NULL"
        ).fetchone()[0]
        == 0
    )
    muscles = connection.execute(
        "SELECT exercise_id, muscle, role FROM exercise_muscles ORDER BY exercise_id"
    ).fetchall()
    assert [tuple(row) for row in muscles] == [
        ("legacy-cardio", "QUAD", "PRIMARY"),
        ("legacy-strength", "QUAD", "PRIMARY"),
    ]
    connection.close()


def _exercise_links(markup: str) -> list[str]:
    return [
        html.unescape(link)
        for link in re.findall(
            r'href="((?:/discover)?/exercises/[0-9a-f-]{36}(?:\?[^"]*)?)"', markup
        )
    ]


async def test_cardio_exercise_requires_activity_type_and_accepts_optional_equipment(
    client,
):
    missing_activity = await client.post(
        "/exercises",
        data={"name": "Cardio Without Activity", "exercise_type": "cardio"},
    )
    assert missing_activity.status_code == 422
    assert "Select an activity type" in missing_activity.text

    created = await client.post(
        "/exercises",
        data={
            "name": "Treadmill Intervals",
            "description": "A machine walk with changing incline.",
            "exercise_type": "cardio",
            "activity_type": "treadmill",
            "equipment": "machine",
            "instructions": "Start easy\nRaise the incline\nCool down",
        },
        follow_redirects=False,
    )
    assert created.status_code == 303

    detail = await client.get(
        "/exercises", params={"search": "Treadmill Intervals", "type": "cardio"}
    )
    assert detail.status_code == 200
    (exercise_link,) = _exercise_links(detail.text)
    assert "Treadmill" in detail.text
    assert 'aria-label="Muscles worked"' not in detail.text

    page = await client.get(exercise_link)
    assert page.status_code == 200
    assert "Activity type" in page.text
    assert "Treadmill" in page.text
    assert "Duration" in page.text
    assert "Distance" in page.text
    assert "Incline" in page.text
    assert "Track personal progress" in page.text
    assert 'aria-label="Muscles worked"' not in page.text


async def test_strength_exercise_still_requires_category_equipment_and_primary_muscle(
    client,
):
    missing_muscle = await client.post(
        "/exercises",
        data={
            "name": "No Muscle Strength",
            "exercise_type": "strength",
            "category": "strength",
            "equipment": "barbell",
        },
    )
    assert missing_muscle.status_code == 422
    assert "At least one muscle is required" in missing_muscle.text

    missing_equipment = await client.post(
        "/exercises",
        data={
            "name": "No Equipment Strength",
            "exercise_type": "strength",
            "category": "strength",
            "muscles[0][muscle]": "quads",
            "muscles[0][role]": "primary",
        },
    )
    assert missing_equipment.status_code == 422
    assert "Select a valid value" in missing_equipment.text


async def test_other_cardio_exercise_stores_selected_supported_measurements(client):
    created = await client.post(
        "/exercises",
        data={
            "name": "Skierg Machine",
            "exercise_type": "cardio",
            "activity_type": "other",
            "measurements": ["distance", "calories"],
        },
        follow_redirects=False,
    )
    assert created.status_code == 303

    listing = await client.get(
        "/exercises", params={"search": "Skierg Machine", "type": "cardio"}
    )
    (exercise_link,) = _exercise_links(listing.text)
    page = await client.get(exercise_link)
    assert page.status_code == 200
    assert "Other" in page.text
    assert "Distance (km)" in page.text
    assert "Calories (kcal)" in page.text
    assert "Duration (hh:mm:ss)" in page.text
    assert "Incline" not in page.text


@pytest.mark.parametrize("query", ["missing", "Match"])
async def test_quick_search_skips_catalog_count(
    client, db_session, filter_catalog, query
):
    statements = []

    @event.listens_for(db_session.bind.sync_engine, "before_cursor_execute")
    def record_read(conn, cursor, statement, parameters, context, executemany):
        if "exercises" in statement.lower():
            statements.append(statement)

    response = await client.get("/exercises/search", params={"q": query})
    assert response.status_code == 200
    assert statements
    assert not any(re.search(r"\bcount\s*\(", sql, re.I) for sql in statements)


@pytest.fixture
async def filter_catalog(db_session):
    exercises = [
        Exercise(
            name=f"Filter Match Strength {index:02}",
            exercise_type=ExerciseType.STRENGTH,
            category=ExerciseCategory.STRENGTH,
            equipment=Equipment.BARBELL,
            muscles=[ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)],
        )
        for index in range(10)
    ]
    exercises.extend(
        [
            Exercise(
                name="Filter Match Strength Dumbbell",
                exercise_type=ExerciseType.STRENGTH,
                category=ExerciseCategory.STRENGTH,
                equipment=Equipment.DUMBBELL,
                muscles=[
                    ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)
                ],
            ),
            Exercise(
                name="Filter Match Strength Back",
                exercise_type=ExerciseType.STRENGTH,
                category=ExerciseCategory.STRENGTH,
                equipment=Equipment.BARBELL,
                muscles=[
                    ExerciseMuscle(muscle=MuscleGroup.LATS, role=MuscleRole.PRIMARY)
                ],
            ),
            Exercise(
                name="Filter Match Cardio Walk 00",
                exercise_type=ExerciseType.CARDIO,
                activity_type=ActivityType.WALKING,
                equipment=Equipment.MACHINE,
            ),
            Exercise(
                name="Filter Match Cardio Walk 01",
                exercise_type=ExerciseType.CARDIO,
                activity_type=ActivityType.WALKING,
                equipment=Equipment.MACHINE,
            ),
            Exercise(
                name="Filter Match Treadmill",
                exercise_type=ExerciseType.CARDIO,
                activity_type=ActivityType.TREADMILL,
                equipment=Equipment.MACHINE,
            ),
        ]
    )
    db_session.add_all(exercises)
    await db_session.commit()


@pytest.mark.parametrize(
    ("exercise_type", "search", "expected"),
    [
        ("strength", "mAtCh", [f"Filter Match Strength {i:02}" for i in range(10)]),
        (
            "cardio",
            "mAtCh",
            [
                "Filter Match Cardio Walk 00",
                "Filter Match Cardio Walk 01",
                "Filter Match Treadmill",
            ],
        ),
        ("cardio", "tReAd", ["Filter Match Treadmill"]),
        ("cardio", "sTrEngTh", []),
    ],
)
async def test_quick_search_matches_first_catalog_page(
    client, filter_catalog, exercise_type, search, expected
):
    catalog = await client.get(
        "/discover/exercises",
        params={"type": exercise_type, "search": search, "limit": 10},
    )
    quick = await client.get(
        "/exercises/search", params={"type": exercise_type, "q": search}
    )
    assert catalog.status_code == quick.status_code == 200
    assert [item["name"] for item in quick.json()] == expected
    assert [f"/discover/exercises/{item['id']}" for item in quick.json()] == [
        urlsplit(link).path for link in _exercise_links(catalog.text)
    ]


async def test_catalog_type_and_activity_filters_combine_with_search_equipment_and_pagination(
    client, filter_catalog
):
    strength_page = await client.get(
        "/discover/exercises",
        params={
            "limit": 9,
            "search": "Filter Match",
            "type": "strength",
            "muscle": "chest",
            "equipment": "barbell",
            "activity_type": "walking",
        },
    )
    assert strength_page.status_code == 200
    text = " ".join(strength_page.text.split())
    assert "1–9 of 10" in text
    assert "Filter Match Strength 00" in strength_page.text
    assert "Filter Match Cardio Walk 00" not in strength_page.text
    assert re.search(
        r'<select[^>]*name="activity_type"[^>]*disabled', strength_page.text
    )
    assert not re.search(r'<option\s+value="walking"[^>]*selected', strength_page.text)
    assert re.search(r'<option\s+value="strength"[^>]*selected', strength_page.text)
    next_link = re.search(r'href="(\?offset=9[^"]*)"', strength_page.text)
    assert next_link is not None
    next_url = html.unescape(next_link.group(1))
    assert parse_qs(next_url.split("?", 1)[1]) == {
        "offset": ["9"],
        "limit": ["9"],
        "search": ["Filter Match"],
        "type": ["strength"],
        "muscle": ["chest"],
        "equipment": ["barbell"],
    }

    second_page = await client.get("/discover/exercises" + next_url)
    second_text = " ".join(second_page.text.split())
    assert "10–10 of 10" in second_text
    assert "Filter Match Strength 09" in second_page.text
    assert re.search(r'<option\s+value="strength"[^>]*selected', second_page.text)
    assert re.search(r'<option\s+value="chest"[^>]*selected', second_page.text)
    assert re.search(r'<option\s+value="barbell"[^>]*selected', second_page.text)

    cardio_page = await client.get(
        "/discover/exercises",
        params={"search": "Filter Match", "type": "cardio"},
    )
    assert "Filter Match Cardio Walk 00" in cardio_page.text
    assert "Filter Match Treadmill" in cardio_page.text
    assert "Filter Match Strength 00" not in cardio_page.text
    for name in ("muscle", "category", "body_area", "tendon", "isometric"):
        assert re.search(
            rf'<(?:select|input)[^>]*name="{name}"[^>]*disabled', cardio_page.text
        )
    assert 'name="activity_type"' in cardio_page.text
    assert not re.search(
        r'<select[^>]*name="activity_type"[^>]*disabled', cardio_page.text
    )

    activity_page = await client.get(
        "/discover/exercises",
        params={
            "search": "Filter Match",
            "type": "cardio",
            "activity_type": "treadmill",
        },
    )
    assert "Filter Match Treadmill" in activity_page.text
    assert "Filter Match Cardio Walk 00" not in activity_page.text
    assert re.search(r'<option\s+value="treadmill"[^>]*selected', activity_page.text)

    cardio_equipment = await client.get(
        "/discover/exercises",
        params={
            "search": "Filter Match",
            "type": "cardio",
            "equipment": "machine",
        },
    )
    assert "Filter Match Cardio Walk 00" in cardio_equipment.text
    assert "Filter Match Treadmill" in cardio_equipment.text
    assert "Filter Match Strength 00" not in cardio_equipment.text

    paged_cardio = await client.get(
        "/discover/exercises",
        params={
            "search": "Filter Match",
            "type": "cardio",
            "activity_type": "walking",
            "muscle": "chest",
            "category": "strength",
            "limit": "1",
        },
    )
    cardio_next = re.search(r'href="(\?offset=1[^"]*)"', paged_cardio.text)
    assert cardio_next is not None
    cardio_next_url = html.unescape(cardio_next.group(1))
    cardio_query = parse_qs(cardio_next_url.split("?", 1)[1])
    assert "muscle" not in cardio_query
    assert "category" not in cardio_query
    assert cardio_query["type"] == ["cardio"]
    assert cardio_query["activity_type"] == ["walking"]
    paged_second = await client.get("/discover/exercises" + cardio_next_url)
    assert "2–2 of 2" in " ".join(paged_second.text.split())
    assert "Filter Match Cardio Walk 01" in paged_second.text
    assert "Filter Match Cardio Walk 00" not in paged_second.text


async def test_legacy_cardio_exercise_remains_readable_without_inventing_measurements(
    client, db_session
):
    exercise = Exercise(
        name="Legacy Cardio Machine",
        exercise_type=ExerciseType.CARDIO,
        category=ExerciseCategory.CARDIO,
        equipment=Equipment.MACHINE,
        muscles=[ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)],
    )
    db_session.add(exercise)
    await db_session.commit()

    listing = await client.get(
        "/discover/exercises",
        params={"search": "Legacy Cardio Machine", "type": "cardio"},
    )
    assert "Activity not set" in listing.text

    page = await client.get(f"/discover/exercises/{exercise.id}")
    assert page.status_code == 200
    assert "Activity not specified" in page.text
    assert "historical measurements stay unknown" in " ".join(page.text.split())
    assert "Track personal progress" in page.text
    assert 'aria-label="Muscles worked"' not in page.text


def test_upgrade_keeps_legacy_ties_as_separate_exercises(tmp_path):
    database = tmp_path / "ties.db"
    sqlite_migrations.upgrade(database, "20261216_follow_programs")
    with sqlite3.connect(database) as db:
        db.executemany(
            """INSERT INTO workout_exercises
            (id, workout_id, exercise_id, position, sets, reps, is_archived)
            VALUES (?, 'w', 'e', ?, 3, 10, 0)""",
            [("a", 1), ("b", 1), ("c", 2)],
        )
    sqlite_migrations.upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute(
            "SELECT position FROM workout_exercises WHERE workout_id='w' ORDER BY id"
        ).fetchall() == [(1,), (2,), (3,)]


def test_upgrade_only_binds_unique_shared_exercises(tmp_path):
    import json

    database = tmp_path / "references.db"
    sqlite_migrations.upgrade(database, "20261219_shared")
    with sqlite3.connect(database) as db:
        db.execute(
            """INSERT INTO exercises(id,name,is_shared,instructions,created_at) VALUES ('decoy','Press',0,'Secret',CURRENT_TIMESTAMP)"""
        )
        db.execute("""INSERT INTO exercises(id,name,exercise_type,activity_type,created_at)
            VALUES ('Run','Run','CARDIO','RUNNING',CURRENT_TIMESTAMP)""")
        for name in ("Press", "Row", "ROW"):
            db.execute(
                "INSERT INTO exercises(id,name,created_at) VALUES (?,?,CURRENT_TIMESTAMP)",
                (name, name),
            )
        db.execute("UPDATE exercises SET equipment='BARBELL' WHERE id='Press'")
        db.execute("""INSERT INTO exercises(id,name,exercise_type,activity_type,equipment,created_at)
            VALUES ('walk','Treadmill Walking (Official)','CARDIO','TREADMILL','MACHINE',CURRENT_TIMESTAMP)""")
        key, workouts = db.execute(
            "SELECT id, workouts FROM official_programs LIMIT 1"
        ).fetchone()
        alias = {"name": "Day", "exercises": [{"name": "Treadmill Walking"}]}
        db.execute(
            "UPDATE official_programs SET workouts=? WHERE id=?",
            (json.dumps([alias, *json.loads(workouts)]), key),
        )
        snapshot = {
            "workouts": [
                {
                    "name": "Day",
                    "exercises": [
                        {
                            "name": "PRESS",
                            "alternatives": [
                                {"name": "Run", "equipment": "machine"},
                                {"name": "Run", "equipment": "obsolete"},
                                {"name": "Press", "equipment": "dumbbell"},
                                {"name": "Missing"},
                                {"name": "Row"},
                                {
                                    "name": "Run",
                                    "targets": {"distance": 500},
                                    "measurement_units": {"distance": "m"},
                                },
                                {
                                    "name": "Run",
                                    "activity_type": "running",
                                    "targets": {"distance": 500},
                                    "measurement_units": {"distance": "m"},
                                },
                            ],
                        }
                    ],
                }
            ]
        }
        db.execute(
            """INSERT INTO community_programs
            (id,author_id,display_name,name,description,goals,experience,weekly_frequency,snapshot)
            VALUES ('legacy','owner','Coach','Plan','','[]','beginner','[1,1]',?)""",
            (json.dumps(snapshot),),
        )
    sqlite_migrations.upgrade(database, "head")
    with sqlite3.connect(database) as db:
        plan = json.loads(
            db.execute("SELECT snapshot FROM community_programs").fetchone()[0]
        )
        choice = plan["workouts"][0]["exercises"][0]
        assert choice["exercise"]["id"] == "Press"
        assert choice["exercise"]["name"] == "PRESS"
        assert "Secret" not in str(plan)
        assert choice["exercise"]["revision"]
        run, *unresolved = choice["alternatives"]
        assert run["exercise"]["equipment"] == "machine"
        assert all(item.get("unresolved") for item in unresolved)
        official = json.loads(
            db.execute(
                "SELECT workouts FROM official_programs WHERE id=?", (key,)
            ).fetchone()[0]
        )
        walk = official[0]["exercises"][0]["exercise"]
        assert (walk["id"], walk["name"]) == ("walk", "Treadmill Walking")
        for workout in official:
            for row in workout["exercises"]:
                for option in [row, *row.get("alternatives", [])]:
                    assert option["exercise"]["id"] and option["exercise"]["revision"]


def test_upgrade_preserves_pre_setup_copies_after_catalog_rename(tmp_path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from app.db.models import WorkoutExercise
    from app.services.workout_views import build_prescription_rows

    database = tmp_path / "copies.db"
    sqlite_migrations.upgrade(database, "20261218_free_weights")
    with sqlite3.connect(database) as db:
        db.execute("""INSERT INTO exercises(id,name,instructions,requirements,created_at)
            VALUES ('e','Press','Stay tall','[]',CURRENT_TIMESTAMP)""")
        for plan, official, community in (
            ("official", "source", None),
            ("community", None, "source"),
            ("personal", None, None),
        ):
            db.execute(
                """INSERT INTO programs
                (id,user_id,name,created_at,updated_at,is_archived,source_listing_id,source_community_id)
                VALUES (?,'owner','Plan',CURRENT_TIMESTAMP,CURRENT_TIMESTAMP,0,?,?)""",
                (plan, official, community),
            )
            db.execute(
                """INSERT INTO workouts(id,program_id,name,day_number,is_archived)
                VALUES (?,?,'Day',1,0)""",
                (plan, plan),
            )
            db.execute(
                """INSERT INTO workout_exercises
                (id,workout_id,exercise_id,position,sets,reps,is_archived)
                VALUES (?,?,'e',1,3,10,0)""",
                (plan, plan),
            )
    sqlite_migrations.upgrade(database, "head")
    with sqlite3.connect(database) as db:
        db.execute(
            "UPDATE exercises SET name='New press', instructions='New cue' WHERE id='e'"
        )
    with Session(create_engine(f"sqlite:///{database}")) as session:
        for copy in ("official", "community"):
            (row,) = build_prescription_rows([session.get(WorkoutExercise, copy)])
            assert row["exercise"].name == "Press"
            assert (
                row["workout_exercise"].reviewed_exercise["instructions"] == "Stay tall"
            )
            assert row["requirements"] == "Requirements unknown"
        assert session.get(WorkoutExercise, "personal").prescribed_name == "New press"


def test_personal_name_upgrade_keeps_shared_attribution(tmp_path):
    database = tmp_path / "private.db"
    sqlite_migrations.upgrade(database, "20261219_identity")
    with sqlite3.connect(database) as db:
        db.execute("""INSERT INTO exercises(id,name,created_by,created_at)
            VALUES ('original','Press','contributor',CURRENT_TIMESTAMP)""")
    sqlite_migrations.upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute(
            "SELECT id,created_by,is_shared,is_archived FROM exercises"
        ).fetchone() == ("original", "contributor", 1, 0)
        for owner in ("one", "two"):
            db.execute(
                """INSERT INTO exercises(id,name,created_by,is_shared,created_at)
                VALUES (?,'Press',?,0,CURRENT_TIMESTAMP)""",
                (owner, owner),
            )
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("""INSERT INTO exercises(id,name,created_by,is_shared,created_at)
                VALUES ('duplicate','Press','one',0,CURRENT_TIMESTAMP)""")
