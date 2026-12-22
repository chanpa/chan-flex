import re
from datetime import datetime

import pytest
from sqlalchemy import event

from app.db.models import (
    CardioResult,
    Exercise,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, ExerciseType
from app.services.workout_history import WorkoutHistory


async def record_session(db_session, workout, user, *, start, finish, sets):
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, start, 10),
        finished_at=datetime(2026, 3, finish, 11) if finish else None,
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=session.id,
                workout_exercise_id=workout_exercise_id,
                set_number=index,
                completed=completed,
                weight_kg=weight,
                reps_completed=reps,
            )
            for index, (workout_exercise_id, completed, weight, reps) in enumerate(
                sets, 1
            )
        ]
    )
    return session


async def test_workout_progress_materializes_only_the_relevant_history(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    workout_exercise_id = workout_with_exercise["workout_exercise"].id
    other_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=workout_with_exercise["exercise"].id,
        position=2,
    )
    other_user = User(
        google_id="other-history-user", email="other-history@example.test"
    )
    db_session.add_all([other_exercise, other_user])
    await db_session.flush()

    for _ in range(50):
        await record_session(
            db_session,
            workout,
            user,
            start=1,
            finish=1,
            sets=[(workout_exercise_id, True, 30, 3)],
        )
        await record_session(
            db_session,
            workout,
            user,
            start=9,
            finish=9,
            sets=[
                (workout_exercise_id, False, 120, 99),
                (workout_exercise_id, True, 120, None),
            ],
        )
    await record_session(
        db_session,
        workout,
        user,
        start=2,
        finish=2,
        sets=[(other_exercise.id, True, None, 4)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=3,
        finish=3,
        sets=[(workout_exercise_id, True, 40, 4), (other_exercise.id, True, None, 6)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=4,
        finish=4,
        sets=[(workout_exercise_id, True, 50, 5), (workout_exercise_id, True, 50, 5)],
    )
    await record_session(
        db_session,
        workout,
        other_user,
        start=10,
        finish=10,
        sets=[(workout_exercise_id, True, 200, 20)],
    )
    await db_session.commit()
    await db_session.refresh(workout, ["exercises"])

    connection = await db_session.connection()
    raw_connection = await connection.get_raw_connection()
    sqlite = raw_connection.driver_connection
    rows_read = 0

    def count_row(cursor, row):
        nonlocal rows_read
        rows_read += 1
        return row

    original_factory = sqlite.row_factory
    sqlite.row_factory = count_row
    try:
        progress = await WorkoutHistory(db_session).workout_progress(workout, user.id)
    finally:
        sqlite.row_factory = original_factory

    assert progress[workout_exercise_id]["summary"] == "2 × 5 @ 50 kg"
    assert progress[workout_exercise_id]["comparison"]["items"] == [
        {"label": "Weight up 10 kg", "direction": "up"},
        {"label": "Reps up 6", "direction": "up"},
    ]
    assert progress[other_exercise.id]["summary"] == "1 × 6 reps"
    assert progress[other_exercise.id]["comparison"]["items"] == [
        {"label": "Reps up 2", "direction": "up"},
    ]
    # Five qualifying sets across four appearances, with room for related rows.
    assert 0 < rows_read <= 20


async def test_workout_detail_loads_only_selected_workout_prescriptions(
    client, anonymous_client, db_session, user, workout_with_exercise, login_as
):
    program = workout_with_exercise["program"]
    selected = workout_with_exercise["workout"]
    selected_exercise = workout_with_exercise["workout_exercise"]
    sibling = Workout(program_id=program.id, name="Sibling Workout", day_number=2)
    db_session.add(sibling)
    await db_session.flush()
    sibling_exercise = WorkoutExercise(
        workout_id=sibling.id,
        exercise_id=workout_with_exercise["exercise"].id,
        position=1,
        sets=9,
        reps=17,
        notes="Sibling-only prescription",
    )
    db_session.add(sibling_exercise)
    await record_session(
        db_session,
        selected,
        user,
        start=7,
        finish=7,
        sets=[(selected_exercise.id, True, 100.0625, 8)],
    )
    await db_session.commit()

    connection = await db_session.connection()
    prescription_reads = []

    def observe_prescription_read(conn, cursor, statement, parameters, context, many):
        normalized_statement = statement.lstrip().lower()
        if (
            "workout_exercises" in normalized_statement
            and normalized_statement.startswith("select")
        ):
            prescription_reads.append(parameters)

    event.listen(
        connection.sync_connection,
        "before_cursor_execute",
        observe_prescription_read,
    )
    try:
        response = await client.get(f"/programs/{program.id}/workouts/{selected.id}")
    finally:
        event.remove(
            connection.sync_connection,
            "before_cursor_execute",
            observe_prescription_read,
        )

    assert response.status_code == 200
    assert selected.name in response.text
    assert "Regression Exercise" in response.text
    assert "1 × 8 @ 100.0625 kg" in response.text
    assert "Sibling Workout" not in response.text
    assert "Sibling-only prescription" not in response.text
    assert prescription_reads
    read_parameters = repr(prescription_reads)
    assert selected.id in read_parameters
    assert sibling.id not in read_parameters

    other_user = User(google_id="other-detail-user", email="other-detail@example.test")
    db_session.add(other_user)
    await db_session.commit()
    login_as(anonymous_client, other_user.id)
    assert (
        await anonymous_client.get(f"/programs/{program.id}/workouts/{selected.id}")
    ).status_code == 404


@pytest.mark.parametrize(
    ("program_archived", "workout_archived", "expected_label", "available"),
    [
        (False, False, "Start workout", True),
        (False, True, "Archived Workout", False),
        (True, False, "Program archived", False),
        (True, True, "Archived Workout", False),
    ],
)
async def test_workout_detail_shows_archive_availability(
    client,
    db_session,
    workout_with_exercise,
    program_archived,
    workout_archived,
    expected_label,
    available,
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    program.is_archived = program_archived
    workout.is_archived = workout_archived
    await db_session.commit()

    response = await client.get(f"/programs/{program.id}/workouts/{workout.id}")

    assert response.status_code == 200
    assert expected_label in response.text
    start_action = f'action="/programs/{program.id}/workouts/{workout.id}/start"'
    assert (start_action in response.text) is available


async def test_history_pages_use_their_own_session_chronology(
    client, db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    workout_exercise_id = workout_with_exercise["workout_exercise"].id

    await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=9,
        sets=[(workout_exercise_id, True, 40, 4)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=5,
        finish=8,
        sets=[(workout_exercise_id, True, 60, 6)],
    )
    current = await record_session(
        db_session,
        workout,
        user,
        start=3,
        finish=10,
        sets=[(workout_exercise_id, True, 50, 5)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=2,
        finish=11,
        sets=[(workout_exercise_id, True, 90, 9)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=10,
        sets=[(workout_exercise_id, True, 120, 12)],
    )
    active = await record_session(
        db_session,
        workout,
        user,
        start=11,
        finish=None,
        sets=[(workout_exercise_id, False, None, None)],
    )
    await db_session.commit()

    session_detail = await client.get(f"/sessions/{current.id}")
    assert session_detail.status_code == 200
    assert "Weight up 10 kg" in session_detail.text
    assert "Reps up 1" in session_detail.text

    workout_detail = await client.get(f"/programs/{program.id}/workouts/{workout.id}")
    assert workout_detail.status_code == 200
    assert "Last · Mar 8" in workout_detail.text
    assert "1 × 6 @ 60 kg" in workout_detail.text
    assert "Weight up 10 kg" in workout_detail.text
    assert "Reps up 1" in workout_detail.text

    active_detail = await client.get(f"/sessions/{active.id}")
    assert active_detail.status_code == 200
    assert 'placeholder="90"' in active_detail.text
    assert 'placeholder="9"' in active_detail.text


async def test_weight_only_suggestion_stays_on_the_logged_set(
    client, workout_with_exercise
):
    item = workout_with_exercise
    start = f"/programs/{item['program'].id}/workouts/{item['workout'].id}/start"
    session = (await client.post(start)).headers["location"]
    page = await client.get(session)
    _, second = re.findall(r'data-set-url="([^"]+)"', page.text)
    logged = await client.post(
        f"{second}/log", data={"weight_kg": 75, "reps_completed": ""}
    )
    assert logged.status_code == 200
    assert (await client.post(f"{session}/finish")).status_code == 303

    next_session = await client.post(start, follow_redirects=True)
    assert re.findall(r'data-suggestion="([\d.]+)"', next_session.text) == [
        "8",
        "75.0",
        "8",
    ]


async def test_active_guides_show_bookmarks_only_for_available_shared_exercises_by_others(
    client, db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    workout = workout_with_exercise["workout"]
    for position, shared in enumerate((True, False), start=2):
        db_session.add(
            WorkoutExercise(
                workout_id=workout.id,
                position=position,
                sets=1,
                reps=5,
                exercise=Exercise(
                    name="My publication" if shared else "My private exercise",
                    created_by=user.id,
                    is_shared=shared,
                ),
            )
        )
    await db_session.commit()
    start = f"/programs/{workout.program_id}/workouts/{workout.id}/start"
    session = (await client.post(start)).headers["location"]
    assert (
        await client.post(f"/discover/exercises/{exercise.id}/save")
    ).status_code == 303
    active = await client.get(session)
    assert active.text.count('aria-label="Remove from Saved"') == 1
    assert "Save Exercise" not in active.text
    assert "My publication" in active.text and "My private exercise" in active.text

    exercise.is_archived = True
    await db_session.commit()
    resumed = await client.get(session)
    assert "Unavailable" in resumed.text
    assert (
        "Save Exercise" not in resumed.text and "Remove from Saved" not in resumed.text
    )


async def test_active_session_detail_assembles_suggestions_per_exercise_and_set(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    first = workout_with_exercise["workout_exercise"]
    second = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=workout_with_exercise["exercise"].id,
        position=2,
        sets=2,
        reps=7,
    )
    db_session.add(second)
    await db_session.flush()

    previous = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 1, 10),
        finished_at=datetime(2026, 3, 2, 11),
    )
    db_session.add(previous)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=previous.id,
                workout_exercise_id=exercise_id,
                set_number=set_number,
                completed=True,
                weight_kg=weight,
                reps_completed=reps,
            )
            for exercise_id, set_number, weight, reps in [
                (first.id, 1, 0, 0),
                (first.id, 2, 45, 6),
                (second.id, 1, 70, 9),
            ]
        ]
    )
    active = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        prescription=[
            {"workout_exercise_id": first.id, "sets": 2, "reps": 8},
            {"workout_exercise_id": second.id, "sets": 2, "reps": 7},
        ],
        started_at=datetime(2026, 3, 3, 10),
    )
    db_session.add(active)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=active.id,
                workout_exercise_id=exercise_id,
                set_number=set_number,
                completed=False,
                weight_kg=weight,
                reps_completed=reps,
            )
            for exercise_id, set_number, weight, reps in [
                (first.id, 1, 12, 3),
                (first.id, 2, None, None),
                (second.id, 1, None, None),
                (second.id, 2, None, None),
            ]
        ]
    )
    await db_session.commit()

    detail = await WorkoutHistory(db_session).session_detail(active.id, user.id)

    assert detail is not None
    assert [
        (card["workout_exercise_id"], card["target"]["reps"])
        for card in detail["cards"]
    ] == [(first.id, 8), (second.id, 7)]
    rows = {
        (row["set"].workout_exercise_id, row["set"].set_number): row
        for card in detail["cards"]
        for row in card["sets"]
    }
    first_set = rows[(first.id, 1)]
    assert first_set["set"].weight_kg == 12
    assert first_set["set"].reps_completed == 3
    assert first_set["suggested_weight"] == 0
    assert first_set["suggested_reps"] == 0
    assert rows[(first.id, 2)]["suggested_weight"] == 45
    assert rows[(first.id, 2)]["suggested_reps"] == 6
    assert rows[(second.id, 1)]["suggested_weight"] == 70
    assert rows[(second.id, 1)]["suggested_reps"] == 9
    assert rows[(second.id, 2)]["suggested_weight"] is None
    assert rows[(second.id, 2)]["suggested_reps"] == 7


@pytest.fixture
async def legacy_run(db_session, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    run = WorkoutExercise(
        workout_id=workout.id,
        exercise=Exercise(
            name="Legacy Run",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.RUNNING,
        ),
        position=2,
        sets=None,
        reps=None,
        targets={"distance": 8},
        measurement_units={"distance": "km"},
    )
    db_session.add(run)
    await db_session.flush()
    return run


@pytest.mark.parametrize("saved_order", [False, True])
async def test_resume_and_reorder_keep_recorded_cardio_without_a_prescription(
    client, db_session, user, workout_with_exercise, legacy_run, saved_order
):
    workout = workout_with_exercise["workout"]
    first = workout_with_exercise["workout_exercise"]
    second = WorkoutExercise(
        workout_id=workout.id, exercise_id=first.exercise_id, position=3, sets=1, reps=8
    )
    db_session.add(second)
    await db_session.flush()
    session = await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=None,
        sets=[(first.id, False, None, None), (second.id, False, None, None)],
    )
    occurrence_id = legacy_run.id
    if saved_order:
        session.exercise_order = [first.id, second.id, occurrence_id]
    db_session.add(
        CardioResult(
            session_id=session.id,
            workout_exercise_id=occurrence_id,
            duration_seconds=900,
            measurements={"distance": 2.5},
            notes="Warm-up",
            completed_at=datetime(2026, 3, 1, 10, 30),
        )
    )
    await db_session.commit()
    path = f"/programs/{workout.program_id}/workouts/{workout.id}"
    removed = await client.post(f"{path}/exercises/{occurrence_id}/delete")
    assert removed.status_code == 303
    url = f"/sessions/{session.id}"
    resumed = await client.get(url)
    assert resumed.status_code == 200
    cards = re.findall(r'data-exercise-id="([^"]+)"', resumed.text)
    assert cards[-1] == occurrence_id
    assert set(cards[:-1]) == {first.id, second.id}
    assert "Legacy Run" in resumed.text
    assert "Warm-up" in resumed.text
    assert "15:00" in resumed.text
    assert "<dd>2.5</dd>" in resumed.text
    assert "8 km" not in resumed.text
    assert "data-cardio-url" not in resumed.text
    assert "data-read-only-cardio" in resumed.text
    assert "data-saved-measurements=" in resumed.text
    assert "data-distance-unit=" not in resumed.text

    moved = await client.post(f"{url}/order", json={"exercise_ids": cards[::-1]})
    assert moved.status_code == 409
    order = [cards[1], cards[0], occurrence_id]
    saved = await client.post(f"{url}/order", json={"exercise_ids": order})
    assert saved.status_code == 200
    reloaded = await client.get(url)
    assert re.findall(r'data-exercise-id="([^"]+)"', reloaded.text) == order
    assert (await client.post(f"{url}/finish")).status_code == 303
    await db_session.refresh(session)
    assert session.prescription is None
    assert session.exercise_order == order
    assert session.is_finished
    history = await client.get(url)
    assert history.status_code == 200
    assert "Warm-up" in history.text
    assert "15:00" in history.text
    assert "<dd>2.5</dd>" in history.text


@pytest.mark.parametrize("partial_order", [False, True])
async def test_recorded_cardio_survives_removal_without_a_prescription(
    client, db_session, user, workout_with_exercise, legacy_run, partial_order
):
    workout = workout_with_exercise["workout"]
    strength_id = workout_with_exercise["workout_exercise"].id
    session = await record_session(
        db_session, workout, user, start=1, finish=1, sets=[(strength_id, True, 40, 4)]
    )
    order = [strength_id] if partial_order else None
    session.exercise_order = order
    db_session.add(
        CardioResult(
            session_id=session.id,
            workout_exercise_id=legacy_run.id,
            duration_seconds=720,
            measurements={"distance": 2},
            notes="Early effort",
            completed_at=session.finished_at,
        )
    )
    await db_session.commit()
    occurrence_id = legacy_run.id
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    assert (
        await client.post(f"{url}/exercises/{occurrence_id}/delete")
    ).status_code == 303
    retained = await db_session.get(
        WorkoutExercise, occurrence_id, populate_existing=True
    )
    assert retained is not None and retained.is_archived
    history = await client.get(f"/sessions/{session.id}")
    assert history.status_code == 200
    assert "Legacy Run" in history.text
    assert "Early effort" in history.text
    assert "12:00" in history.text
    assert "8 km" not in history.text
    assert "2 km" not in history.text
    await db_session.refresh(session)
    assert session.prescription is None
    assert session.exercise_order == order


async def test_history_keeps_bodyweight_and_removed_exercises_in_their_views(
    client, db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    workout_exercise_id = workout_with_exercise["workout_exercise"].id
    removed_id = "legacy-missing-workout-exercise"

    await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=1,
        sets=[(workout_exercise_id, True, 40, 4), (removed_id, True, 20, 3)],
    )
    bodyweight = await record_session(
        db_session,
        workout,
        user,
        start=2,
        finish=2,
        sets=[
            (workout_exercise_id, True, None, 7),
            (workout_exercise_id, False, 120, 99),
            (workout_exercise_id, True, 140, None),
            (removed_id, True, 25, 5),
        ],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=3,
        finish=3,
        sets=[
            (workout_exercise_id, False, 160, 99),
            (workout_exercise_id, True, 170, None),
        ],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=4,
        finish=None,
        sets=[(workout_exercise_id, True, 180, 99)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=5,
        finish=5,
        sets=[(removed_id, True, 30, 7)],
    )
    await db_session.commit()

    workout_detail = await client.get(f"/programs/{program.id}/workouts/{workout.id}")
    assert workout_detail.status_code == 200
    assert "Last · Mar 2" in workout_detail.text
    assert "1 × 7 reps" in workout_detail.text
    assert "Reps up 3" in workout_detail.text
    assert "Weight up" not in workout_detail.text
    assert "Weight down" not in workout_detail.text
    assert "Removed exercise" not in workout_detail.text

    session_detail = await client.get(f"/sessions/{bodyweight.id}")
    assert session_detail.status_code == 200
    assert "Reps up 3" in session_detail.text
    assert "Removed exercise" in session_detail.text
    assert "Weight up 5 kg" in session_detail.text
    assert "Reps up 2" in session_detail.text


async def test_workout_progress_follows_the_readded_workout_exercise(
    client, db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    original = workout_with_exercise["workout_exercise"]
    original.is_archived = True
    replacement = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=original.exercise_id,
        position=1,
    )
    db_session.add(replacement)
    await db_session.flush()
    await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=1,
        sets=[(original.id, True, 40, 4)],
    )
    await record_session(
        db_session,
        workout,
        user,
        start=2,
        finish=2,
        sets=[(replacement.id, True, 50, 5)],
    )
    await db_session.commit()

    workout_detail = await client.get(f"/programs/{program.id}/workouts/{workout.id}")
    assert workout_detail.status_code == 200
    assert "1 × 5 @ 50 kg" in workout_detail.text
    assert "Weight up" not in workout_detail.text
    assert "Reps up" not in workout_detail.text


async def test_finished_session_distinguishes_recorded_zero_from_missing_values(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    workout_exercise_id = workout_with_exercise["workout_exercise"].id
    removed_id = "legacy-missing-workout-exercise"

    await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=1,
        sets=[(removed_id, True, 5, 2)],
    )
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 2, 10),
        finished_at=datetime(2026, 3, 2, 11),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=session.id,
                workout_exercise_id=workout_exercise_id,
                set_number=1,
                completed=True,
                completed_at=datetime(2026, 3, 2, 10, 30),
                weight_kg=10,
            ),
            SessionSet(
                session_id=session.id,
                workout_exercise_id=workout_exercise_id,
                set_number=2,
                completed=False,
                reps_completed=3,
                notes="Stopped early",
            ),
            SessionSet(
                session_id=session.id,
                workout_exercise_id=removed_id,
                set_number=1,
                completed=True,
                completed_at=datetime(2026, 3, 2, 10, 15),
                weight_kg=0,
                reps_completed=0,
            ),
        ]
    )
    await db_session.commit()

    response = await client.get(f"/sessions/{session.id}")

    assert response.status_code == 200
    assert (await client.get("/sessions")).status_code == 200
    visible_text = " ".join(re.sub(r"<[^>]*>", " ", response.text).split())
    assert (
        "Removed exercise 1/1 sets Weight down 5 kg Reps down 2 vs prior Set 1 0 kg · 0 reps"
        in visible_text
    )
    assert (
        "Regression Exercise 1/2 sets Set 1 10 kg · — reps Set 2 — kg · 3 reps Stopped early —"
        in visible_text
    )
    assert visible_text.index("Removed exercise") < visible_text.index(
        "Regression Exercise"
    )


@pytest.mark.parametrize(
    ("weighted_sets", "completed_count", "reps", "volume_display"),
    [
        ([], 2, 10, None),
        ([(True, 0, 5), (True, 40, 0)], 4, 15, 0),
        ([(True, 3.5, 3)], 3, 13, 10.5),
        ([(True, 0.4, 1)], 3, 11, 0.4),
    ],
    ids=[
        "missing-volume-hidden",
        "zero-volume-visible",
        "fractional-volume",
        "small-volume-visible",
    ],
)
async def test_finished_session_summary_uses_recorded_values_on_completed_sets(
    client,
    db_session,
    user,
    workout_with_exercise,
    weighted_sets,
    completed_count,
    reps,
    volume_display,
):
    workout = workout_with_exercise["workout"]
    workout_exercise_id = workout_with_exercise["workout_exercise"].id
    sets = [
        (False, 99, 99),
        (True, None, 10),
        (True, 50, None),
        *weighted_sets,
    ]
    session = await record_session(
        db_session,
        workout,
        user,
        start=1,
        finish=1,
        sets=[(workout_exercise_id, *session_set) for session_set in sets],
    )
    await db_session.commit()

    response = await client.get(f"/sessions/{session.id}")

    assert response.status_code == 200
    assert re.search(rf">\s*{completed_count}\s*</p>\s*<p[^>]*>Sets</p>", response.text)
    assert re.search(rf">Total reps</p>\s*<p[^>]*>{reps}</p>", response.text)
    assert re.search(r">\s*1:00:00\s*</p>\s*<p[^>]*>Duration</p>", response.text)
    if volume_display is None:
        assert ">Volume</p>" not in response.text
    else:
        assert re.search(
            rf">\s*{volume_display} kg\s*</p>\s*<p[^>]*>Volume</p>", response.text
        )


async def test_mixed_session_cards_keep_each_occurrence_after_choice_and_reorder(
    client, db_session, user, workout_with_exercise, legacy_run
):
    workout = workout_with_exercise["workout"]
    first = workout_with_exercise["workout_exercise"]

    def repeat(position, reps, option_index=0):
        return WorkoutExercise(
            workout_id=workout.id,
            exercise_id=first.exercise_id,
            position=position,
            option_index=option_index,
            sets=1,
            reps=reps,
        )

    second = repeat(3, 5)
    pending = repeat(4, 17)
    chosen = repeat(4, 12, 1)
    db_session.add_all([second, pending, chosen])
    await db_session.flush()
    await record_session(
        db_session, workout, user, start=1, finish=1, sets=[(second.id, True, 45, 6)]
    )
    await db_session.commit()
    plan = f"/programs/{workout.program_id}/workouts/{workout.id}"
    url = (await client.post(f"{plan}/start")).headers["location"]
    active = (await client.get(url)).text
    assert re.findall(r'data-exercise-id="([^"]+)"', active) == [
        first.id,
        legacy_run.id,
        second.id,
        pending.id,
    ]
    _, heavy, run, light, choice = active.split("data-exercise-card")
    assert re.findall(r'data-suggestion="(\d+)"', heavy) == ["8", "8"]
    assert re.findall(r'data-suggestion="([\d.]+)"', light) == ["45.0", "6"]
    assert "8 km" in run and f'data-cardio-url="{url}/cardio/{legacy_run.id}"' in run
    assert "data-pending-choice" in choice and chosen.id in choice
    assert "data-set-url" not in run + choice
    assert "data-cardio-url" not in heavy + light + choice
    assert "data-pending-choice" not in heavy + light + run

    assert (
        await client.post(f"{url}/choose", data={"option_id": chosen.id})
    ).status_code == 303
    order = [second.id, legacy_run.id, chosen.id, first.id]
    assert (
        await client.post(f"{url}/order", json={"exercise_ids": order})
    ).status_code == 200
    resumed = (await client.get(url)).text
    assert re.findall(r'data-exercise-id="([^"]+)"', resumed) == order
    assert "data-pending-choice" not in resumed
    set_url = re.findall(r'data-set-url="([^"]+)"', resumed)[0]
    logged = await client.post(
        f"{set_url}/log",
        data={"weight_kg": 50, "reps_completed": 7, "notes": "Second lift"},
    )
    assert logged.status_code == 200
    assert (await client.post(f"{url}/finish")).status_code == 303
    chosen.reps = 21
    await db_session.commit()
    history = " ".join((await client.get(url)).text.split())
    assert re.findall(r'class="report-dose">.*?</svg>\s*(\d+ × \d+)', history) == [
        "1 × 12",
        "2 × 8",
        "1 × 5",
    ]
    assert history.index("8 km") < history.index("1 × 12")
    assert (
        history.index("1 × 5")
        < history.index("Reps up 1")
        < history.index("Second lift")
    )
    assert history.count("vs prior") == 1
    for control in (
        "data-cardio-url",
        "data-set-url",
        "data-order-url",
        "data-pending-choice",
    ):
        assert control not in history


async def test_history_keeps_older_attempts_searchable(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    first = await record_session(db_session, workout, user, start=1, finish=1, sets=[])
    first.notes = "Opening attempt"
    for day in range(2, 22):
        await record_session(db_session, workout, user, start=day, finish=day, sets=[])
    await db_session.commit()
    response = await client.get("/sessions")
    assert f"/sessions/{first.id}" in response.text
    assert "Opening attempt" in response.text


async def test_report_skips_empty_finishes(db_session, user, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    row = workout_with_exercise["workout_exercise"].id
    attempts = []
    for day, weight in enumerate((None, 50, None, 60), 1):
        attempts.append(
            await record_session(
                db_session,
                workout,
                user,
                start=day,
                finish=day,
                sets=[(row, weight is not None, weight, 10 if weight else None)],
            )
        )
    attempts[3].finished_at = datetime(2026, 3, 4, 10, 7, 16)
    await db_session.commit()
    history = WorkoutHistory(db_session)
    first = await history.session_detail(attempts[1].id, user.id)
    assert first["report"]["comparison"] is None
    latest = await history.session_detail(attempts[3].id, user.id)
    comparison = latest["report"]["comparison"]
    assert comparison["previous"].id == attempts[1].id
    assert comparison["changes"]["Training volume"] == "+100 kg"
    assert comparison["changes"]["Duration"] == "−53 min"


async def test_last_session_distinguishes_hold_and_cardio_times(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    hold = workout_with_exercise["workout_exercise"]
    run = WorkoutExercise(
        workout_id=workout.id,
        exercise=Exercise(
            name="Outdoor run",
            exercise_type=ExerciseType.CARDIO,
            activity_type=ActivityType.RUNNING,
        ),
        position=2,
        sets=None,
        reps=None,
        targets={"duration": 1440},
    )
    db_session.add(run)
    await db_session.flush()
    finish = datetime(2026, 3, 7, 10, 29)
    db_session.add(
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 3, 7, 10),
            finished_at=finish,
            prescription=[
                {
                    "exercise_id": hold.exercise_id,
                    "workout_exercise_id": hold.id,
                    "exercise_type": "strength",
                    "sets": 2,
                    "seconds": 30,
                },
                {
                    "exercise_id": run.exercise_id,
                    "workout_exercise_id": run.id,
                    "exercise_type": "cardio",
                    "targets": {"duration": 1440},
                    "measurement_units": {"distance": "km"},
                },
            ],
            sets=[
                SessionSet(
                    workout_exercise_id=hold.id,
                    set_number=number,
                    completed=True,
                    duration_seconds=seconds,
                )
                for number, seconds in enumerate([30, 36], 1)
            ],
            cardio_results=[
                CardioResult(
                    workout_exercise_id=run.id,
                    duration_seconds=1443,
                    measurements={"distance": 5, "calories": 331},
                    completed_at=finish,
                )
            ],
        )
    )
    await db_session.commit()
    detail = await client.get(f"/programs/{workout.program_id}/workouts/{workout.id}")
    assert detail.status_code == 200
    latest = detail.text.split("Last session")[1].split("</p>")[0].split("<p ")[-1]
    assert "29:00 · 2 sets · 1:06 hold · 24:03 cardio · 5 km · 331 kcal" in " ".join(
        latest.split()
    )
