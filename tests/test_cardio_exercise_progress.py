import re
from datetime import datetime

import pytest

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, ExerciseType
from app.services.activity_types import (
    exercise_supported_measurements,
    measurement_unit,
)
from app.services.progress import ProgressService


async def _finished_session(db, user, workout, finished_at, efforts):
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=finished_at.replace(hour=8),
        finished_at=finished_at,
    )
    db.add(session)
    await db.flush()
    prescription = []
    for position, (exercise, duration, actuals) in enumerate(efforts, 2):
        occurrence = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            position=position,
            targets={"duration": 900},
        )
        db.add(occurrence)
        await db.flush()
        measurements = exercise_supported_measurements(exercise.activity_type)
        prescription.append(
            {
                "exercise_type": "cardio",
                "activity_type": exercise.activity_type.value,
                "exercise_id": exercise.id,
                "workout_exercise_id": occurrence.id,
                "position": position,
                "targets": occurrence.targets,
                "supported_measurements": [item.value for item in measurements],
                "measurement_units": {
                    item.value: measurement_unit(item, exercise.activity_type)
                    for item in measurements
                },
            }
        )
        db.add(
            CardioResult(
                session_id=session.id,
                workout_exercise_id=occurrence.id,
                duration_seconds=duration,
                measurements=actuals,
                completed_at=finished_at,
            )
        )
    session.prescription = prescription
    await db.commit()
    return session


@pytest.mark.asyncio
async def test_completed_strength_set_does_not_add_skipped_cardio_to_search(
    client, db_session, workout_with_exercise
):
    run = Exercise(
        name="Outdoor run",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.RUNNING,
    )
    db_session.add(run)
    await db_session.commit()
    workout = workout_with_exercise["workout"]
    path = f"/programs/{workout.program_id}/workouts/{workout.id}"
    added = await client.post(
        f"{path}/exercises", data={"exercise_id": run.id, "distance": 5}
    )
    assert added.status_code == 303
    started = await client.post(f"{path}/start")
    session_url = started.headers["location"]
    active = await client.get(session_url)
    assert run.name in active.text
    set_url = re.search(r'data-set-url="([^"]+)"', active.text)[1]
    logged = await client.post(
        f"{set_url}/log", data={"weight_kg": 30, "reps_completed": 8}
    )
    assert logged.status_code == 200
    assert (await client.post(f"{session_url}/finish")).status_code == 303

    choices = await client.get("/progress/exercises")
    assert choices.status_code == 200
    assert workout_with_exercise["exercise"].name in choices.text
    assert run.name not in choices.text


@pytest.mark.asyncio
async def test_two_walks_make_one_duration_point_for_the_selected_exercise(
    client, db_session, user, workout_with_exercise
):
    walk, other_walk = [
        Exercise(
            name=name,
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.TREADMILL,
        )
        for name in ("Treadmill walk", "Hill walk")
    ]
    db_session.add_all([walk, other_walk])
    await db_session.flush()
    session = await _finished_session(
        db_session,
        user,
        workout_with_exercise["workout"],
        datetime(2026, 3, 10, 10),
        [(walk, 900, {}), (other_walk, 600, {}), (walk, 900, {})],
    )
    result = await ProgressService(db_session).get_exercise_progress(
        user.id, exercise_id=walk.id, range_key="all"
    )

    assert result["metrics"] == ["duration"]
    (point,) = result["points"]
    assert point["session_id"] == session.id
    assert point["duration"] == 1800
    assert len(point["efforts"]) == 2
    assert {exercise.name for exercise in result["exercise_choices"]} == {
        "Treadmill walk",
        "Hill walk",
    }

    search = await client.get("/progress/exercises", params={"q": "walk"})
    assert search.status_code == 200
    for exercise in (walk, other_walk):
        assert search.text.count(f"/progress/exercises?exercise_id={exercise.id}&") == 1


@pytest.mark.asyncio
async def test_repeated_efforts_keep_prescription_order_with_a_missing_position(
    db_session, user, workout_with_exercise
):
    walk = Exercise(
        name="Repeated walk",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.WALKING,
    )
    db_session.add(walk)
    await db_session.flush()
    session = await _finished_session(
        db_session,
        user,
        workout_with_exercise["workout"],
        datetime(2026, 3, 10, 10),
        [(walk, 600, {}), (walk, 900, {})],
    )
    # The shorter walk was performed first but prescribed second.
    await db_session.refresh(session, ["cardio_results"])
    session.cardio_results.sort(key=lambda result: result.duration_seconds)
    second, first = map(dict, session.prescription)
    first["position"] = 1
    del second["position"]
    session.prescription = [first, second]
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id, exercise_id=walk.id, range_key="all"
    )
    efforts = result["points"][0]["efforts"]
    assert [effort["workout_exercise_id"] for effort in efforts] == [
        first["workout_exercise_id"],
        second["workout_exercise_id"],
    ]


@pytest.mark.asyncio
async def test_cardio_chart_uses_paired_rates_weighted_values_and_missing_gaps(
    db_session, user, workout_with_exercise
):
    bike = Exercise(
        name="Stationary bike",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.STATIONARY_CYCLING,
    )
    db_session.add(bike)
    await db_session.flush()
    workout = workout_with_exercise["workout"]
    await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [
            (bike, 600, {"distance": 2, "calories": 0, "power": 90, "heart_rate": 120}),
            (bike, 1200, {"distance": 7, "power": 150, "resistance": 0}),
            (bike, 900, {"resistance": 7, "heart_rate": 150}),
            (bike, 1800, {"distance": 0}),
        ],
    )
    await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [(bike, 900, {})],
    )
    result = await ProgressService(db_session).get_exercise_progress(
        user.id, exercise_id=bike.id, range_key="all"
    )

    assert result["metric"] == "speed"
    assert result["metric_unit"] == "km/h"
    first, second = result["points"]
    assert first["metric_display"] == "18 km/h"
    assert first["distance"] == 9
    assert first["pace"] == 200
    assert first["calories"] == 0
    assert first["power"] == 130
    assert first["resistance"] == 3
    assert first["heart_rate"] == 138
    assert second["metric_display"] == "—"
    assert second["calories"] is None
    assert second["speed"] is None
    assert "incline" not in result["metrics"]

    filtered = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=bike.id,
        range_key="custom",
        start_date=datetime(2026, 3, 11).date(),
        end_date=datetime(2026, 3, 11).date(),
        program_id=workout.program_id,
        workout_id=workout.id,
        metric="speed",
    )
    assert filtered["metrics"] == ["duration"]
    assert filtered["metric"] == "duration"


@pytest.mark.asyncio
async def test_cardio_records_use_individual_efforts_and_recalculate_after_deletion(
    db_session, user, workout_with_exercise
):
    walk = Exercise(
        name="Treadmill walk",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.TREADMILL,
    )
    db_session.add(walk)
    await db_session.flush()
    workout = workout_with_exercise["workout"]
    older_program = Program(user_id=user.id, name="Earlier program")
    db_session.add(older_program)
    await db_session.flush()
    older_workout = Workout(
        program_id=older_program.id, name="Earlier workout", day_number=1
    )
    db_session.add(older_workout)
    await db_session.flush()
    baseline = await _finished_session(
        db_session, user, older_workout, datetime(2026, 3, 10, 10), [(walk, 900, {})]
    )
    tied = await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [(walk, 900, {}), (walk, 900, {})],
    )
    winner = await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 12, 10),
        [(walk, 960, {}), (walk, 600, {})],
    )
    service = ProgressService(db_session)
    data = await service.get_personal_records(user.id, session_id=winner.id)
    assert set(data["by_session"]) == {winner.id}
    (record,) = data["recent_records"]
    assert (record["metric"], record["value"], record["previous_best"]) == (
        "duration",
        960,
        900,
    )
    assert data["for_session_occurrence"] == {
        winner.prescription[0]["workout_exercise_id"]: [record]
    }

    chart = await service.get_exercise_progress(
        user.id,
        exercise_id=walk.id,
        range_key="custom",
        start_date=datetime(2026, 3, 11).date(),
        end_date=datetime(2026, 3, 12).date(),
        program_id=workout.program_id,
        workout_id=workout.id,
    )
    first, second = chart["points"]
    assert first["session_id"] == tied.id and first["duration"] == 1800
    assert first["records"] == []
    assert second["duration"] == 1560 and second["records"] == [record]

    later = await _finished_session(
        db_session, user, workout, datetime(2026, 3, 13, 10), [(walk, 930, {})]
    )
    assert set((await service.get_personal_records(user.id))["by_session"]) == {
        winner.id
    }
    await db_session.delete(winner)
    await db_session.commit()
    (replacement,) = (await service.get_personal_records(user.id))["recent_records"]
    assert (replacement["session_id"], replacement["value"]) == (later.id, 930)
    await db_session.delete(later)
    await db_session.delete(baseline)
    await db_session.commit()
    assert (await service.get_personal_records(user.id))["recent_records"] == []


@pytest.mark.parametrize(
    ("activity", "distances", "milestones"),
    [
        (
            ActivityType.RUNNING,
            [1, 5, 10, 21.0975, 42.195],
            ["1 km", "5 km", "10 km", "21.0975 km", "42.195 km"],
        ),
        (
            ActivityType.CYCLING,
            [5, 10, 20, 40],
            ["5 km", "10 km", "20 km", "40 km"],
        ),
        (ActivityType.SWIMMING, [100, 400, 1000], ["100 m", "400 m", "1000 m"]),
        (
            ActivityType.ROWING,
            [500, 1000, 2000, 5000],
            ["500 m", "1000 m", "2000 m", "5000 m"],
        ),
    ],
)
@pytest.mark.asyncio
async def test_distance_milestones_require_exact_individual_distances_and_lower_times(
    db_session, user, workout_with_exercise, activity, distances, milestones
):
    exercise = Exercise(
        name="Milestone effort",
        exercise_type=ExerciseType.CARDIO,
        activity_type=activity,
    )
    db_session.add(exercise)
    await db_session.flush()
    workout = workout_with_exercise["workout"]
    for day, duration, offset, scale in (
        (10, 1000, 0, 1),
        (11, 1000, 0, 1),
        (12, 400, 0.00001, 1),
        (13, 300, 0, 0.5),
        (14, 500, 0, 1),
    ):
        final = await _finished_session(
            db_session,
            user,
            workout,
            datetime(2026, 3, day, 10),
            [
                (exercise, duration, {"distance": distance * scale + offset})
                for distance in (distances[:1] if scale == 0.5 else distances)
                for _ in range(2 if scale == 0.5 else 1)
            ],
        )
    data = await ProgressService(db_session).get_personal_records(user.id)
    milestone_records = [
        record
        for records in data["by_session"].values()
        for record in records
        if record["label"].startswith("Fastest ") and record["metric"] != "pace"
    ]
    assert [record["label"] for record in milestone_records] == [
        f"Fastest {milestone}" for milestone in milestones
    ]
    assert {record["session_id"] for record in milestone_records} == {final.id}
    assert {
        (record["value"], record["previous_best"], record["improvement"])
        for record in milestone_records
    } == {(500, 1000, 500)}


@pytest.mark.asyncio
async def test_cardio_records_keep_exercises_separate_and_use_snapshot_measurements(
    db_session, user, workout_with_exercise
):
    run, treadmill, swim, row = [
        Exercise(name=name, exercise_type=ExerciseType.CARDIO, activity_type=activity)
        for name, activity in (
            ("Outdoor run", ActivityType.RUNNING),
            ("Treadmill run", ActivityType.TREADMILL),
            ("Swim", ActivityType.SWIMMING),
            ("Row", ActivityType.ROWING),
        )
    ]
    db_session.add_all([run, treadmill, swim, row])
    await db_session.flush()
    workout = workout_with_exercise["workout"]
    await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [
            (run, 1200, {"distance": 5}),
            (swim, 150, {"distance": 100}),
            (row, 120, {"power": 0, "heart_rate": 140, "calories": 100}),
        ],
    )
    second = await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [
            (treadmill, 1000, {"distance": 5, "incline": 10}),
            (swim, 120, {"distance": 0.1}),
            (row, 120, {"power": 120, "heart_rate": 180, "calories": 200}),
        ],
    )
    second.prescription = [
        {**item, "measurement_units": {**item["measurement_units"], "distance": "km"}}
        if item["exercise_id"] == swim.id
        else item
        for item in second.prescription
    ]
    swim.activity_type = ActivityType.CYCLING
    await db_session.commit()
    bike = Exercise(
        name="Stationary bike",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.STATIONARY_CYCLING,
    )
    db_session.add(bike)
    await db_session.flush()
    await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 12, 10),
        [(bike, 37, {"distance": 0.3, "resistance": 0})],
    )
    third = await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 13, 10),
        [
            (run, 1000, {"distance": 5}),
            (treadmill, 1000, {"distance": 5, "incline": 20}),
            (bike, 111, {"distance": 0.9, "resistance": 10}),
        ],
    )
    service = ProgressService(db_session)
    data = await service.get_personal_records(user.id)
    second_records = data["by_session_exercise"][second.id]
    assert set(second_records) == {swim.id, row.id}
    assert {
        (record["metric"], record["value"], record["previous_best"], record["unit"])
        for record in second_records[swim.id]
    } == {
        ("pace", 120, 150, "s/100m"),
        ("speed", 3, 2.4, "km/h"),
        ("time_100", 120, 150, "s"),
    }
    (power,) = second_records[row.id]
    assert (power["metric"], power["value"], power["previous_best"]) == (
        "power",
        120,
        0,
    )
    third_records = data["by_session_exercise"][third.id]
    assert set(third_records) == {run.id, bike.id}
    assert {record["metric"] for record in third_records[run.id]} == {
        "pace",
        "speed",
        "time_5000",
    }
    assert {record["metric"] for record in third_records[bike.id]} == {
        "duration",
        "distance",
    }


@pytest.mark.asyncio
async def test_swim_efforts_after_plan_change_keep_original_units_across_progress(
    db_session, user, workout_with_exercise
):
    swim = Exercise(
        name="Pool swim",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.SWIMMING,
    )
    db_session.add(swim)
    await db_session.flush()
    workout = workout_with_exercise["workout"]
    await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [(swim, 180, {"distance": 150})],
    )
    repeated = await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [(swim, 110, {"distance": 0.1}), (swim, 100, {"distance": 100})],
    )
    first, second = repeated.prescription
    repeated.prescription = [
        {**first, "measurement_units": {"duration": "s", "distance": "km"}},
        second,
    ]
    unknown = await _finished_session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 12, 10),
        [(swim, 50, {"distance": 800})],
    )
    unknown.prescription = [
        {**unknown.prescription[0], "measurement_units": {"duration": "s"}}
    ]
    workout.is_archived = True
    swim.activity_type = ActivityType.CYCLING
    await db_session.commit()
    user_id, exercise_id, program_id = user.id, swim.id, workout.program_id
    repeated_id, unknown_id = repeated.id, unknown.id
    db_session.expunge_all()

    service = ProgressService(db_session)
    records = (await service.get_personal_records(user_id))["by_session_exercise"]
    assert unknown_id not in records
    assert {record["metric"] for record in records[repeated_id][exercise_id]} == {
        "pace",
        "speed",
        "time_100",
    }
    chart = await service.get_exercise_progress(
        user_id, exercise_id=exercise_id, range_key="all"
    )
    baseline, pair, missing = chart["points"]
    assert baseline["distance"] == 0.15
    assert (pair["distance"], pair["duration"], pair["speed"]) == (
        0.2,
        210,
        pytest.approx(3.4285714),
    )
    assert missing["duration"] == 50
    assert missing["distance"] is missing["speed"] is None
    for metric, expected in (("cardio_distance", 0.35), ("cardio_duration", 440 / 60)):
        weekly = await service.get_program_progress(
            user_id,
            program_id=program_id,
            metric=metric,
            range_key="custom",
            start_date=datetime(2026, 3, 9).date(),
            end_date=datetime(2026, 3, 15).date(),
            today=datetime(2026, 3, 15).date(),
        )
        assert weekly["points"][0]["value"] == pytest.approx(expected)
