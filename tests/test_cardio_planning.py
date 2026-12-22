import json
import re
from html import unescape

import pytest
from sqlalchemy import select

from app.db.models import (
    CardioResult,
    Exercise,
    SessionSet,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    ExerciseMuscle,
    MuscleGroup,
    MuscleRole,
)
from tests.html_helpers import exercise_text


def card(page, workout_exercise_id):
    parts = page.text.split(f'data-workout-exercise-id="{workout_exercise_id}"')
    assert len(parts) == 2, f"card {workout_exercise_id} not rendered once"
    return parts[1].split('data-workout-exercise-id="')[0]


async def add_cardio_exercise(db, name, activity_type, *, supported_measurements=None):
    exercise = Exercise(
        name=name,
        exercise_type=ExerciseType.CARDIO,
        activity_type=activity_type,
        equipment=Equipment.MACHINE,
        supported_measurements=supported_measurements,
    )
    db.add(exercise)
    await db.flush()
    return exercise


async def test_plan_cardio_occurrence_with_duration_distance_and_incline(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    db_session.add(
        ExerciseMuscle(
            exercise_id=workout_with_exercise["exercise"].id,
            muscle=MuscleGroup.CHEST,
            role=MuscleRole.PRIMARY,
        )
    )
    treadmill = await add_cardio_exercise(
        db_session, "Planning Treadmill Walk", ActivityType.TREADMILL
    )
    await db_session.commit()
    workout_url = f"/programs/{program.id}/workouts/{workout.id}"

    added = await client.post(
        f"{workout_url}/exercises",
        data={
            "exercise_id": treadmill.id,
            "duration": "00:30:00",
            "distance": "5",
            "incline": "12",
            "notes": "Keep a steady pace",
        },
        follow_redirects=False,
    )
    assert added.status_code == 303

    page = await client.get(workout_url)
    assert page.status_code == 200
    rows = (
        await db_session.scalars(
            select(WorkoutExercise)
            .where(WorkoutExercise.workout_id == workout.id)
            .order_by(WorkoutExercise.position)
        )
    ).all()
    assert [row.exercise_id for row in rows] == [
        workout_with_exercise["exercise"].id,
        treadmill.id,
    ]
    cardio = rows[1]
    assert cardio.targets == {"duration": 1800, "distance": 5.0, "incline": 12.0}
    assert cardio.sets is None and cardio.reps is None

    strength_card = card(page, workout_with_exercise["workout_exercise"].id)
    cardio_card = card(page, cardio.id)
    assert data_attrs(strength_card, "data-cardio-target") == []
    assert "data-strength-target" in strength_card
    assert "data-strength-target" not in cardio_card
    assert cardio_card.index('data-cardio-target="duration"') < cardio_card.index(
        'data-cardio-target="distance"'
    )
    assert "30:00" in cardio_card
    assert "5 km" in cardio_card
    assert "12%" in cardio_card
    assert "Keep a steady pace" in cardio_card

    assert page.text.count('aria-label="Muscles worked"') == 1
    assert "Chest" in page.text

    preview = await client.get(f"/programs/{program.id}/publish")
    assert (
        "Planning Treadmill Walk Duration 30:00 Distance 5 km Incline 12%"
        " Keep a steady pace" in exercise_text(preview.text)
    )

    rows[0].is_archived = True
    await db_session.commit()
    cardio_only = (await client.get(workout_url)).text
    assert "Planning Treadmill Walk" in cardio_only
    assert "Muscles worked" not in cardio_only and "Show names" not in cardio_only


def data_attrs(html, name):
    return re.findall(rf'{name}="([^"]+)"', html)


@pytest.mark.parametrize(
    ("targets", "message"),
    [
        ({}, "Enter a duration, a distance, or both."),
        ({"duration": "00:00:00"}, "greater than zero"),
        ({"duration": "00:75:00"}, "Enter duration as hh:mm:ss."),
        ({"distance": "-1"}, "greater than zero"),
        ({"distance": "NaN"}, "finite number"),
        ({"distance": "inf"}, "finite number"),
        ({"duration": "600", "incline": "12"}, "not supported"),
    ],
)
async def test_invalid_cardio_targets_leave_plan_unchanged(
    client, db_session, workout_with_exercise, targets, message
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    walk = await add_cardio_exercise(db_session, "Outdoor Walk", ActivityType.WALKING)
    await db_session.commit()
    url = f"/programs/{program.id}/workouts/{workout.id}"
    result = await client.post(
        f"{url}/exercises",
        data={"exercise_id": walk.id, "notes": "Keep these notes", **targets},
    )
    assert result.status_code == 422
    assert message in result.text
    assert "Keep these notes" in result.text
    page = await client.get(url)
    assert "Outdoor Walk" not in page.text


async def test_cardio_snapshot_survives_resume_plan_removal_and_archive(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    strength = workout_with_exercise["workout_exercise"]
    walk = await add_cardio_exercise(
        db_session, "Treadmill Walk", ActivityType.TREADMILL
    )
    await db_session.commit()
    url = f"/programs/{program.id}/workouts/{workout.id}"
    for data in (
        {"duration": "00:10:00", "incline": "12", "notes": "Warm up"},
        {"distance": "2.5", "incline": "4"},
    ):
        added = await client.post(
            f"{url}/exercises", data={"exercise_id": walk.id, **data}
        )
        assert added.status_code == 303

    start = await client.post(f"{url}/start")
    assert start.status_code == 303
    session_url = start.headers["location"]
    session_id = session_url.rsplit("/", 1)[-1]
    saved = await db_session.get(WorkoutSession, session_id, populate_existing=True)
    lift, first, second = saved.prescription
    assert lift["exercise_type"] == "strength"
    assert (lift["sets"], lift["reps"]) == (strength.sets, strength.reps)
    assert first["workout_exercise_id"] != second["workout_exercise_id"]
    assert first["exercise_type"] == "cardio"
    assert first["activity_type"] == "treadmill"
    assert first["supported_measurements"] == [
        "duration",
        "distance",
        "incline",
        "heart_rate",
        "calories",
    ]
    assert first["measurement_units"] == {
        "duration": "hh:mm:ss",
        "distance": "km",
        "incline": "%",
        "heart_rate": "bpm",
        "calories": "kcal",
    }
    assert first["targets"] == {"duration": 600, "incline": 12}
    assert first["notes"] == "Warm up"
    assert second["targets"] == {"distance": 2.5, "incline": 4}
    assert [row["position"] for row in saved.prescription] == [1, 2, 3]
    sets = (
        await db_session.scalars(
            select(SessionSet).where(SessionSet.session_id == session_id)
        )
    ).all()
    assert [item.workout_exercise_id for item in sets] == [strength.id] * strength.sets
    original = saved.prescription

    removed = await client.post(
        f"{url}/exercises/{first['workout_exercise_id']}/delete"
    )
    assert removed.status_code == 303
    assert "Warm up" not in (await client.get(url)).text
    resumed = await client.post(f"{url}/start")
    assert resumed.headers["location"] == session_url
    active = await client.get(session_url)
    cardio_url = f"{session_url}/cardio/{first['workout_exercise_id']}"
    assert f'data-cardio-url="{cardio_url}"' in active.text
    assert "Warm up" in active.text
    assert (
        await client.post(f"{cardio_url}/log", data={"duration": "500", "incline": "8"})
    ).status_code == 200
    await db_session.refresh(saved)
    assert saved.prescription == original

    assert (await client.post(f"{session_url}/finish")).status_code == 303
    assert (await client.post(f"{url}/archive")).status_code == 303
    await db_session.refresh(saved)
    assert saved.prescription == original


async def test_legacy_cardio_plan_keeps_sets_without_inventing_targets(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    legacy = await add_cardio_exercise(db_session, "Legacy Cardio", None)
    legacy.category = ExerciseCategory.CARDIO
    row = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=legacy.id,
        position=2,
        sets=2,
        reps=8,
        rest_seconds=30,
        notes="Original instructions",
    )
    db_session.add(row)
    await db_session.commit()
    url = f"/programs/{program.id}/workouts/{workout.id}"
    editor = await client.get(url + "/draft")
    token = re.search(r'name="edit_revision"\s+value="([^"]+)"', editor.text)[1]
    choices = json.loads(
        unescape(re.search(r'id="existing-choices"\s+value="([^"]+)"', editor.text)[1])
    )
    positions = [[choice["fields"] for choice in group] for group in choices]
    renamed = await client.post(
        url + "/draft",
        data=dict(
            name="Legacy rename", edit_revision=token, positions=json.dumps(positions)
        ),
    )
    assert renamed.status_code == 303
    page = await client.get(url)
    assert "Legacy rename" in page.text
    assert "Original instructions" in card(page, row.id)
    assert data_attrs(card(page, row.id), "data-cardio-target") == []
    start = await client.post(f"{url}/start")
    assert start.status_code == 303
    saved = await db_session.get(
        WorkoutSession, start.headers["location"].rsplit("/", 1)[-1]
    )
    entry = saved.prescription[1]
    assert (entry["sets"], entry["reps"], entry["rest_seconds"]) == (2, 8, 30)
    assert entry["exercise_type"] == "cardio"
    assert entry["activity_type"] is None
    assert entry["supported_measurements"] is None
    assert entry["measurement_units"] is None
    assert entry["targets"] is None
    active = await client.get(start.headers["location"])
    assert "Legacy Cardio" in active.text
    assert "data-cardio-url" not in active.text

    session_url = start.headers["location"]
    rejected = await client.post(
        f"{session_url}/cardio/{row.id}/log", data={"duration": "90"}
    )
    assert rejected.status_code == 404
    set_id = await db_session.scalar(
        select(SessionSet.id).where(
            SessionSet.session_id == saved.id,
            SessionSet.workout_exercise_id == row.id,
            SessionSet.set_number == 1,
        )
    )
    logged = await client.post(
        f"{session_url}/sets/{set_id}/log",
        data={"reps_completed": 7, "notes": "Legacy effort"},
    )
    assert logged.status_code == 200
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    assert (await client.post(f"{url}/exercises/{row.id}/delete")).status_code == 303
    await db_session.refresh(saved)
    history = await client.get(session_url)
    assert "Legacy Cardio" in history.text
    assert "Legacy effort" in history.text
    assert "30s rest" in exercise_text(history.text)
    assert "Recorded result" not in history.text
    assert await db_session.scalar(select(CardioResult)) is None


async def test_progress_compares_original_cardio_targets(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    bike = await add_cardio_exercise(
        db_session, "Indoor Bike", ActivityType.STATIONARY_CYCLING
    )
    await db_session.commit()
    url = f"/programs/{program.id}/workouts/{workout.id}"
    for resistance in ("6", "8"):
        added = await client.post(
            f"{url}/exercises",
            data={
                "exercise_id": bike.id,
                "distance": "5",
                "resistance": resistance,
                "power": "150",
            },
        )
        assert added.status_code == 303
        page = await client.get(url)
        assert f"Level {resistance}" in page.text
        assert "150 W" in page.text
        started = await client.post(f"{url}/start")
        session_url = started.headers["location"]
        session_id = session_url.rsplit("/", 1)[-1]
        session = await db_session.get(WorkoutSession, session_id)
        first_set = await db_session.scalar(
            select(SessionSet).where(
                SessionSet.session_id == session_id, SessionSet.set_number == 1
            )
        )
        logged = await client.post(
            f"{session_url}/sets/{first_set.id}/log",
            data={"weight_kg": "40", "reps_completed": "8"},
        )
        assert logged.status_code == 200
        assert (await client.post(f"{session_url}/finish")).status_code == 303
        await db_session.refresh(session)
        occurrence_id = session.prescription[-1]["workout_exercise_id"]
        assert (
            await client.post(f"{url}/exercises/{occurrence_id}/delete")
        ).status_code == 303

    progress = await client.get(
        f"/progress/workouts?workout_id={workout.id}&metric=duration"
    )
    assert progress.status_code == 200
    assert "Targets changed" in progress.text
