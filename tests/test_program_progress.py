import re
from datetime import date, datetime, timedelta

import pytest
from app.db.models import (
    Program,
    ProgramRun,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.services.progress import ProgressService
from tests.html_helpers import link_query


async def _finished_session(
    db_session, user_id, workout, workout_exercise_id, finished_at, entries
):
    session = WorkoutSession(
        user_id=user_id,
        workout_id=workout.id,
        started_at=finished_at - timedelta(minutes=45),
        finished_at=finished_at,
    )
    db_session.add(session)
    await db_session.flush()
    for index, (completed, weight, reps) in enumerate(entries, start=1):
        db_session.add(
            SessionSet(
                session_id=session.id,
                workout_exercise_id=workout_exercise_id,
                set_number=index,
                completed=completed,
                weight_kg=weight,
                reps_completed=reps,
            )
        )
    return session


@pytest.mark.asyncio
async def test_program_progress_groups_owned_archived_program_workouts_by_local_week(
    db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    first_workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    second_workout = Workout(program_id=program.id, name="Second day", day_number=2)
    other_program = Program(user_id=user.id, name="Other plan")
    other_user = User(
        google_id="other-program-user",
        email="other-program-user@example.test",
        email_verified=True,
        name="Other lifter",
    )
    db_session.add_all([second_workout, other_program, other_user])
    await db_session.flush()
    other_workout = Workout(program_id=other_program.id, name="Other workout")
    db_session.add(other_workout)
    await db_session.flush()
    second_row = WorkoutExercise(
        workout_id=second_workout.id,
        exercise_id=exercise_row.exercise_id,
        position=1,
        sets=1,
        reps=10,
    )
    other_row = WorkoutExercise(
        workout_id=other_workout.id,
        exercise_id=exercise_row.exercise_id,
        position=1,
        sets=1,
        reps=10,
    )
    db_session.add_all([second_row, other_row])
    await db_session.flush()
    program.is_archived = True

    await _finished_session(
        db_session,
        user.id,
        first_workout,
        exercise_row.id,
        datetime(2026, 3, 2, 22, 30),
        [(True, 0, 10), (True, None, None), (False, 50, 8)],
    )
    await _finished_session(
        db_session,
        user.id,
        second_workout,
        second_row.id,
        datetime(2026, 3, 8, 20, 30),
        [(True, None, None)],
    )
    await _finished_session(
        db_session,
        user.id,
        first_workout,
        exercise_row.id,
        datetime(2026, 3, 9, 10),
        [(True, None, None)],
    )
    await _finished_session(
        db_session,
        user.id,
        other_workout,
        other_row.id,
        datetime(2026, 3, 10, 10),
        [(True, 20, 10)],
    )
    await _finished_session(
        db_session,
        other_user.id,
        first_workout,
        exercise_row.id,
        datetime(2026, 3, 11, 10),
        [(True, 40, 5)],
    )
    await db_session.commit()

    result = await ProgressService(db_session).get_program_progress(
        user.id,
        program_id=program.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 22),
        metric="volume",
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 22),
    )

    assert result["program"].id == program.id
    assert {item.id for item in result["programs"]} == {program.id, other_program.id}
    assert [point["start"] for point in result["points"]] == [
        date(2026, 3, 2),
        date(2026, 3, 9),
        date(2026, 3, 16),
    ]
    assert [point["value"] for point in result["points"]] == [0, None, 0]
    assert [point["session_count"] for point in result["points"]] == [2, 1, 0]
    assert result["total_sessions"] == 3
    assert result["unit"] == "kg"

    set_result = await ProgressService(db_session).get_program_progress(
        user.id,
        program_id=program.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 22),
        metric="sets",
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 22),
    )
    assert [point["value"] for point in set_result["points"]] == [3, 1, 0]

    time_result = await ProgressService(db_session).get_program_progress(
        user.id,
        program_id=program.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 22),
        metric="time",
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 22),
    )
    assert [point["value"] for point in time_result["points"]] == [90, 45, 0]


@pytest.mark.asyncio
async def test_program_progress_rejects_another_persons_program(
    client, db_session, user
):
    another_user = User(
        google_id="private-program-owner",
        email="private-program-owner@example.test",
        email_verified=True,
        name="Private owner",
    )
    db_session.add(another_user)
    await db_session.flush()
    private_program = Program(user_id=another_user.id, name="Private plan")
    own = Program(user_id=user.id, name="Own")
    sibling = Program(user_id=user.id, name="Sibling")
    private_run = ProgramRun(program=private_program)
    sibling_run = ProgramRun(program=sibling)
    db_session.add_all([own, private_run, sibling_run])
    await db_session.commit()

    response = await client.get(
        f"/progress?tab=programs&program_id={private_program.id}"
    )

    assert response.status_code == 404
    for program, run in [
        (private_program, private_run),
        (own, private_run),
        (own, sibling_run),
    ]:
        response = await client.get(
            f"/progress/programs?program_id={program.id}&run_id={run.id}"
        )
        assert response.status_code == 404
        assert "Private plan" not in response.text


@pytest.mark.asyncio
async def test_same_day_runs_share_a_local_week_until_filtered(
    client, db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    program.is_archived = True
    sessions = []
    for hour, weight in [(22, 20), (23, 30)]:
        finished = datetime(2026, 3, 8, hour, 55)
        run = ProgramRun(
            program_id=program.id,
            started_on=finished - timedelta(minutes=45),
            is_closed=True,
        )
        db_session.add(run)
        attempt = await _finished_session(
            db_session,
            user.id,
            workout_with_exercise["workout"],
            workout_with_exercise["workout_exercise"].id,
            finished,
            [(True, weight, 5), (False, 99, 2)],
        )
        attempt.program_run_id = run.id
        sessions.append(attempt)
    await db_session.commit()
    monday = date(2026, 3, 9)

    async def progress(**filters):
        return await ProgressService(db_session).get_program_progress(
            user.id,
            program_id=program.id,
            range_key="all",
            metric="volume",
            timezone_name="Europe/Helsinki",
            today=monday,
            focus_start=monday,
            focus_end=monday,
            **filters,
        )

    filters = {
        "program_id": program.id,
        "run_id": sessions[0].program_run_id,
        "range": "custom",
        "start": "2026-03-09",
        "end": "2026-03-15",
        "metric": "volume",
        "return_to": f"/programs/{program.id}",
    }
    page = await client.get("/progress", params=dict(filters, tab="programs"))
    links = re.findall(
        r'href="(/progress/programs\?[^"]*focus_start=[^"]*)"', page.text
    )
    # The chart, recent weeks and full table all use the same filtered link.
    assert len(links) == 3
    expected = dict(filters, focus_start="2026-03-09", focus_end="2026-03-15")
    for link in links:
        assert link_query(link) == {key: [value] for key, value in expected.items()}
    dialog = page.text.split('id="session-history"')[1].split("</dialog>")[0]
    assert re.findall(r'href="/sessions/([^"]+)"', dialog) == [sessions[0].id]

    # Moving into an empty week must retain the selected Run and return path.
    page = await client.get(
        "/progress/programs", params=dict(expected, end="2026-03-22")
    )
    panel = page.text.split('id="focused-sessions"')[1].split("</section>")[0]
    destination = re.search(
        r'aria-label="Next date"\s+data-destination="([^"]+)"', panel
    )
    assert link_query(destination[1]) == {
        key: [value]
        for key, value in dict(
            filters, end="2026-03-22", focus_start="2026-03-16", focus_end="2026-03-22"
        ).items()
    }
    assert sessions[1].id not in panel

    combined = await progress()
    assert combined["points"][0]["start"] == monday
    assert combined["points"][0]["value"] == 250
    for attempt, volume in zip(sessions, [100, 150], strict=True):
        selected = await progress(run_id=attempt.program_run_id)
        assert selected["points"][0]["value"] == volume
        assert selected["focus_sessions"] == [attempt]

    first = sessions[0]
    deleted = await client.post(
        f"/sessions/{first.id}/delete", data={"intent": "delete_finished"}
    )
    assert deleted.status_code == 303
    empty = await progress(run_id=first.program_run_id)
    assert empty["total_sessions"] == 0
    assert empty["runs"][0].started_on == datetime(2026, 3, 8, 22, 10)
    assert (await progress())["points"][0]["value"] == 150
