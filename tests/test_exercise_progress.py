import re
from datetime import datetime

import pytest

from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseCategory
from app.services.progress import ProgressService
from tests.html_helpers import compact_html


async def _session(db_session, user, workout, finished_at, rows):
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=finished_at.replace(hour=9),
        finished_at=finished_at,
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=session.id,
                workout_exercise_id=workout_exercise.id,
                set_number=index,
                completed=completed,
                weight_kg=weight,
                reps_completed=reps,
            )
            for index, (workout_exercise, completed, weight, reps) in enumerate(rows, 1)
        ]
    )
    return session


@pytest.mark.asyncio
async def test_exercise_progress_combines_repeated_occurrences_per_session(
    client, db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    workout = workout_with_exercise["workout"]
    first_occurrence = workout_with_exercise["workout_exercise"]
    repeated_occurrence = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        position=2,
        sets=1,
        reps=5,
    )
    db_session.add(repeated_occurrence)
    await db_session.flush()
    session = await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [
            (first_occurrence, True, 100, 1),
            (repeated_occurrence, True, 80, 5),
            (repeated_occurrence, True, 90, 10),
            (first_occurrence, True, 200, 11),
            (first_occurrence, True, 120, 2),
            (first_occurrence, False, 180, 11),
        ],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="all",
        timezone_name="UTC",
        today=datetime(2026, 3, 10).date(),
    )

    assert result["exercise"].id == exercise.id
    assert result["session_count"] == 1
    assert result["best_weight"] == 200
    assert result["best_e1rm"] == pytest.approx(128)
    assert len(result["points"]) == 1
    point = result["points"][0]
    assert point["session_id"] == session.id
    assert point["date"] == datetime(2026, 3, 10).date()
    assert point["max_weight"] == 200
    assert point["max_reps"] == 11
    assert point["best_e1rm"] == pytest.approx(128)
    assert point["volume"] == 3840
    assert [
        (item["weight_kg"], item["reps"]) for item in result["points"][0]["sets"]
    ] == [(100, 1), (200, 11), (120, 2), (80, 5), (90, 10)]

    search = await client.get("/progress/exercises", params={"q": "Regression"})
    assert search.status_code == 200
    assert search.text.count(f"/progress/exercises?exercise_id={exercise.id}&") == 1


@pytest.mark.asyncio
async def test_epley_tie_with_a_single_does_not_earn_a_record(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    for day, weight, reps in ((1, 110, 1), (2, 100, 3), (3, 120, 11)):
        await _session(
            db_session,
            user,
            workout,
            datetime(2026, 3, day, 10),
            [(occurrence, True, weight, reps)],
        )
    await db_session.commit()

    progress = ProgressService(db_session)
    chart = await progress.get_exercise_progress(
        user.id, exercise_id=occurrence.exercise_id, range_key="all", metric="e1rm"
    )
    assert [point["best_e1rm"] for point in chart["points"]] == [110, 110, None]
    assert all(
        record["metric"] != "e1rm"
        for point in chart["points"]
        for record in point["records"]
    )
    overview = await progress.get_overview(user.id, range_key="all")
    assert all(record["metric"] != "e1rm" for record in overview["recent_records"])


@pytest.mark.asyncio
async def test_repeated_exercise_records_agree_with_overview_after_deleting_baseline(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    first = workout_with_exercise["workout_exercise"]
    repeated = WorkoutExercise(
        workout_id=workout.id, exercise_id=first.exercise_id, position=2
    )
    earlier = WorkoutExercise(
        workout=Workout(
            name="Earlier day", program=Program(name="Earlier plan", user_id=user.id)
        ),
        exercise_id=first.exercise_id,
        position=1,
    )
    db_session.add_all([earlier, repeated])
    await db_session.flush()
    baseline = await _session(
        db_session,
        user,
        earlier.workout,
        datetime(2026, 2, 1, 10),
        [(earlier, True, 100, 1)],
    )
    performance = await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [(first, True, 110, 1), (first, False, 200, 8), (repeated, True, 90, 10)],
    )
    await db_session.commit()
    day = performance.finished_at.date()
    dates = dict(range_key="custom", start_date=day, end_date=day)
    progress = ProgressService(db_session)
    values = {"weight": 110, "reps": 10, "e1rm": 120, "volume": 1010}

    async def check_views(expected_records):
        overview = await progress.get_overview(user.id, **dates)
        assert {
            record["metric"]: record["value"] for record in overview["recent_records"]
        } == expected_records
        for metric, key in (
            ("weight", "max_weight"),
            ("reps", "max_reps"),
            ("e1rm", "best_e1rm"),
            ("volume", "volume"),
        ):
            chart = await progress.get_exercise_progress(
                user.id,
                exercise_id=first.exercise_id,
                program_id=workout.program_id,
                workout_id=workout.id,
                metric=metric,
                **dates,
            )
            (point,) = chart["points"]
            assert chart["metric"] == metric
            assert point[key] == values[metric]
            assert point["session_id"] == performance.id
            assert {
                record["metric"]: record["value"] for record in point["records"]
            } == expected_records

    await check_views(values)
    deleted = await client.post(
        f"/sessions/{baseline.id}/delete", data={"intent": "delete_finished"}
    )
    assert deleted.status_code == 303
    await check_views({})


@pytest.mark.asyncio
async def test_history_search_excludes_later_additions_until_performed_and_finished(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [(workout_with_exercise["workout_exercise"], True, 50, 5)],
    )
    later = Exercise(
        name="Later press",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    db_session.add(later)
    await db_session.commit()
    path = f"/programs/{workout.program_id}/workouts/{workout.id}"
    added = await client.post(
        f"{path}/exercises", data={"exercise_id": later.id, "sets": 1, "reps": 5}
    )
    assert added.status_code == 303
    assert later.name in (await client.get(path)).text

    async def search():
        response = await client.get("/progress/exercises", params={"q": "Later"})
        assert response.status_code == 200
        return response.text

    assert "No Exercises match “Later”" in await search()
    started = await client.post(f"{path}/start")
    session_url = started.headers["location"]
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    assert "No Exercises match “Later”" in await search()

    started = await client.post(f"{path}/start")
    session_url = started.headers["location"]
    session = await client.get(session_url)
    for set_url in re.findall(r'data-set-url="([^"]+)"', session.text):
        logged = await client.post(
            f"{set_url}/log", data={"weight_kg": 30, "reps_completed": 5}
        )
        assert logged.status_code == 200
    assert "No Exercises match “Later”" in await search()
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    assert f"/progress/exercises?exercise_id={later.id}&" in await search()


@pytest.mark.asyncio
async def test_exercise_progress_keeps_zero_distinct_from_missing_and_filters_owner(
    db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [(occurrence, True, 0, 8)],
    )
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [(occurrence, True, None, 9)],
    )
    outsider = type(user)(
        google_id="other-progress-user", email="other-progress@example.test"
    )
    db_session.add(outsider)
    await db_session.flush()
    await _session(
        db_session,
        outsider,
        workout,
        datetime(2026, 3, 12, 10),
        [(occurrence, True, 200, 20)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="all",
        timezone_name="UTC",
        today=datetime(2026, 3, 12).date(),
    )

    assert result["session_count"] == 2
    assert result["points"][0]["max_weight"] == 0
    assert result["points"][0]["volume"] == 0
    assert result["points"][1]["max_weight"] is None
    assert result["points"][1]["volume"] is None
    assert result["best_weight"] == 0
    assert result["best_e1rm"] is None
    assert [record["metric"] for record in result["points"][1]["records"]] == ["reps"]


@pytest.mark.asyncio
async def test_bodyweight_exercise_has_reps_without_estimated_one_rep_max(
    db_session, user, workout_with_exercise
):
    bodyweight = Exercise(
        name="Bodyweight Progress Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BODYWEIGHT,
    )
    program = workout_with_exercise["program"]
    workout = Workout(program_id=program.id, name="Bodyweight Day")
    db_session.add_all([bodyweight, workout])
    await db_session.flush()
    occurrence = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=bodyweight.id,
        position=1,
        sets=1,
        reps=8,
    )
    db_session.add(occurrence)
    await db_session.flush()
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 10, 10),
        [(occurrence, True, 10, 8)],
    )
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 11, 10),
        [(occurrence, True, 12, 9)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=bodyweight.id,
        range_key="all",
        timezone_name="UTC",
        today=datetime(2026, 3, 11).date(),
    )

    assert result["default_metric"] == "reps"
    assert result["metrics"] == ["reps", "weight", "volume"]
    assert result["best_reps"] == 9
    assert result["best_weight"] == 12
    assert result["best_e1rm"] is None
    assert result["points"][0]["volume"] == 80
    assert {
        item["label"]: item["value"] for item in result["points"][1]["records"]
    } == {
        "Added weight": 12,
        "Reps": 9,
        "Training volume": 108,
    }


@pytest.mark.asyncio
async def test_personal_records_compare_lifetime_baselines_before_filters_and_recalculate_on_delete(
    db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 1, 10),
        [(occurrence, True, 100, 1)],
    )
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 2, 10),
        [(occurrence, True, 100, 1)],
    )
    record = await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 3, 10),
        [(occurrence, True, 110, 2)],
    )
    later = await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 4, 10),
        [(occurrence, True, 105, 1)],
    )
    other_user = type(user)(
        google_id="other-record-user", email="other-record@example.test"
    )
    db_session.add(other_user)
    await db_session.flush()
    await _session(
        db_session,
        other_user,
        workout,
        datetime(2026, 3, 5, 10),
        [(occurrence, True, 500, 20)],
    )
    await db_session.commit()

    progress = ProgressService(db_session)
    tied_result = await progress.get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="custom",
        start_date=datetime(2026, 3, 2).date(),
        end_date=datetime(2026, 3, 2).date(),
        timezone_name="UTC",
        today=datetime(2026, 3, 5).date(),
    )
    assert tied_result["points"][0]["records"] == []

    record_result = await progress.get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="custom",
        start_date=datetime(2026, 3, 3).date(),
        end_date=datetime(2026, 3, 3).date(),
        timezone_name="UTC",
        today=datetime(2026, 3, 5).date(),
    )
    earned = record_result["points"][0]["records"]
    assert {item["metric"] for item in earned} == {
        "weight",
        "reps",
        "e1rm",
        "volume",
    }
    assert {
        item["metric"]: (item["value"], item["previous_best"], item["improvement"])
        for item in earned
    } == {
        "weight": (110, 100, 10),
        "reps": (2, 1, 1),
        "e1rm": (
            pytest.approx(110 * (1 + 2 / 30)),
            100,
            pytest.approx(110 * (1 + 2 / 30) - 100),
        ),
        "volume": (220, 100, 120),
    }

    await db_session.delete(record)
    await db_session.commit()
    recalculated = await progress.get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="custom",
        start_date=datetime(2026, 3, 4).date(),
        end_date=datetime(2026, 3, 4).date(),
        timezone_name="UTC",
        today=datetime(2026, 3, 5).date(),
    )
    assert {item["metric"] for item in recalculated["points"][0]["records"]} == {
        "weight",
        "e1rm",
        "volume",
    }
    assert all(
        item["session_id"] == later.id for item in recalculated["points"][0]["records"]
    )


@pytest.mark.asyncio
async def test_missing_metric_does_not_establish_a_record_baseline(
    db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 1, 10),
        [(occurrence, True, None, 8)],
    )
    measured_baseline = await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 2, 10),
        [(occurrence, True, 0, 8)],
    )
    improved = await _session(
        db_session,
        user,
        workout,
        datetime(2026, 3, 3, 10),
        [(occurrence, True, 55, 8)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        range_key="all",
        timezone_name="UTC",
        today=datetime(2026, 3, 3).date(),
    )

    baseline_records = next(
        point["records"]
        for point in result["points"]
        if point["session_id"] == measured_baseline.id
    )
    improved_records = next(
        point["records"]
        for point in result["points"]
        if point["session_id"] == improved.id
    )
    assert baseline_records == []
    assert {item["metric"]: item["previous_best"] for item in improved_records} == {
        "weight": 0,
        "volume": 0,
    }


@pytest.mark.asyncio
async def test_exercise_progress_search_filters_archived_program_and_date_range(
    db_session, client, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    archived_program = workout_with_exercise["program"]
    archived_program.is_archived = True
    archived_workout = workout_with_exercise["workout"]
    archived_workout.is_archived = True
    archived_occurrence = workout_with_exercise["workout_exercise"]
    old_program = Program(user_id=user.id, name="Earlier Plan")
    db_session.add(old_program)
    await db_session.flush()
    old_workout = Workout(program_id=old_program.id, name="Earlier Day")
    db_session.add(old_workout)
    await db_session.flush()
    old_occurrence = WorkoutExercise(
        workout_id=old_workout.id,
        exercise_id=exercise.id,
        position=1,
    )
    db_session.add(old_occurrence)
    await db_session.flush()
    archived_session = await _session(
        db_session,
        user,
        archived_workout,
        datetime(2026, 3, 10, 10),
        [(archived_occurrence, True, 50, 5)],
    )
    await _session(
        db_session,
        user,
        old_workout,
        datetime(2026, 2, 10, 10),
        [(old_occurrence, True, 40, 4)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_exercise_progress(
        user.id,
        exercise_id=exercise.id,
        query="Regression",
        program_id=archived_program.id,
        workout_id=archived_workout.id,
        range_key="custom",
        start_date=datetime(2026, 3, 1).date(),
        end_date=datetime(2026, 3, 31).date(),
        timezone_name="UTC",
        today=datetime(2026, 3, 31).date(),
    )

    assert result["exercise"].id == exercise.id
    assert {option.id for option in result["programs"]} == {
        archived_program.id,
        old_program.id,
    }
    assert archived_workout.id in {option.id for option in result["workouts"]}
    assert result["program_id"] == archived_program.id
    assert result["workout_id"] == archived_workout.id
    assert result["session_count"] == 1
    assert result["points"][0]["session_id"] == archived_session.id

    page = await client.get(
        f"/progress?tab=exercises&exercise_id={exercise.id}&range=all"
    )
    assert page.status_code == 200
    assert "Exercise progression" in page.text
    assert "Heaviest weight" in page.text
    assert "/sessions/" in page.text
    assert "Recorded sets" in page.text


@pytest.mark.parametrize("load", [12.25, 12.125, 12.0625])
async def test_fractional_load_in_exercise_chart_and_record(
    client, db_session, user, workout_with_exercise, load
):
    movement = workout_with_exercise["workout_exercise"]
    for day, weight in enumerate((12, load), 1):
        latest = await _session(
            db_session,
            user,
            workout_with_exercise["workout"],
            datetime(2026, 3, day, 10),
            [(movement, True, weight, 5)],
        )
    await db_session.commit()
    path = f"/progress/exercises?range=all&exercise_id={movement.exercise_id}"
    chart = (await client.get(path + "&metric=weight")).text
    assert f"{load} kg · Personal record" in chart
    assert f"{load} kg. Personal record" in chart
    assert f"improved by {load - 12} kg" in chart
    volume = load * 5
    chart = (await client.get(path + "&metric=volume")).text
    assert f"{volume} kg · Personal record" in chart
    assert f"{volume} kg. Personal record" in chart

    overview = (await client.get("/progress?range=all")).text
    report = (await client.get(f"/sessions/{latest.id}")).text
    for html, section in [
        (chart, 'id="progress-awards"'),
        (overview, 'id="progress-awards"'),
        (report, 'class="panel report-records"'),
    ]:
        awards = compact_html(html.split(section)[1].split("</section>")[0])
        assert f"{load} kg" in awards
        assert f"+{load - 12} kg" in awards
        assert f"{volume} kg" in awards
        assert f"+{volume - 60} kg" in awards
    assert f"{volume} kg" in compact_html(
        report.split('class="panel report-records"')[0]
    )
    assert f"{volume + 60} kg" in compact_html(overview)
