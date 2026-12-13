from datetime import date, datetime

import pytest

from app.db.models import SessionSet, WorkoutSession
from app.services.progress import ProgressService


@pytest.mark.asyncio
async def test_overview_counts_only_owned_finished_sessions_with_a_completed_set(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    qualifying = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 2, 10),
        finished_at=datetime(2026, 3, 2, 11),
    )
    empty_finished = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 3, 10),
        finished_at=datetime(2026, 3, 3, 11),
    )
    active = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 4, 10),
    )
    other_user = WorkoutSession(
        user_id="someone-else",
        workout_id=workout.id,
        started_at=datetime(2026, 3, 5, 10),
        finished_at=datetime(2026, 3, 5, 11),
    )
    db_session.add_all([qualifying, empty_finished, active, other_user])
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=qualifying.id,
                workout_exercise_id=exercise_row.id,
                set_number=1,
                completed=True,
            ),
            SessionSet(
                session_id=empty_finished.id,
                workout_exercise_id=exercise_row.id,
                set_number=1,
                completed=False,
            ),
            SessionSet(
                session_id=active.id,
                workout_exercise_id=exercise_row.id,
                set_number=1,
                completed=True,
            ),
            SessionSet(
                session_id=other_user.id,
                workout_exercise_id=exercise_row.id,
                set_number=1,
                completed=True,
            ),
        ]
    )
    await db_session.commit()

    overview = await ProgressService(db_session).get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 8),
        bucket="weekly",
        today=date(2026, 3, 8),
    )

    assert overview["total_sessions"] == 1
    assert overview["buckets"] == [
        {"start": date(2026, 3, 2), "end": date(2026, 3, 8), "count": 1}
    ]


@pytest.mark.asyncio
async def test_overview_fills_inactive_buckets_and_weekly_starts_monday(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 11, 10),
        finished_at=datetime(2026, 3, 11, 11),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=exercise_row.id,
            set_number=1,
            completed=True,
        )
    )
    await db_session.commit()

    overview = await ProgressService(db_session).get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 2),
        end_date=date(2026, 3, 22),
        bucket="weekly",
        today=date(2026, 3, 22),
    )

    assert [bucket["start"] for bucket in overview["buckets"]] == [
        date(2026, 3, 2),
        date(2026, 3, 9),
        date(2026, 3, 16),
    ]
    assert [bucket["count"] for bucket in overview["buckets"]] == [0, 1, 0]


@pytest.mark.asyncio
async def test_overview_buckets_finished_at_in_the_persons_local_date(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 8, 22),
        finished_at=datetime(2026, 3, 8, 23, 30),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=exercise_row.id,
            set_number=1,
            completed=True,
        )
    )
    await db_session.commit()

    overview = await ProgressService(db_session).get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 9),
        end_date=date(2026, 3, 15),
        bucket="weekly",
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 15),
    )

    assert overview["total_sessions"] == 1
    assert overview["buckets"][0]["count"] == 1


@pytest.mark.asyncio
async def test_progress_page_is_signed_in_and_keeps_filter_selection(client, app):
    response = await client.get("/progress?range=4w&bucket=monthly")

    assert response.status_code == 200
    assert 'href="/progress"' in response.text
    assert 'value="4w" selected' in response.text
    assert 'value="monthly" selected' in response.text
    assert "Finish a session with at least one logged set" in response.text
    assert 'hx-push-url="true"' in response.text
    assert 'hx-target="#progress-view"' in response.text

    partial = await client.get(
        "/progress?range=4w&bucket=monthly", headers={"HX-Request": "true"}
    )
    assert partial.status_code == 200
    assert 'id="progress-view"' in partial.text
    assert "<html" not in partial.text


@pytest.mark.asyncio
async def test_overview_default_periods_cover_three_months_and_monthly_zeros(
    db_session, user
):
    overview = await ProgressService(db_session).get_overview(
        user.id,
        bucket="monthly",
        today=date(2026, 3, 31),
    )

    assert overview["range_key"] == "3m"
    assert overview["start_date"] == date(2026, 1, 1)
    assert overview["end_date"] == date(2026, 3, 31)
    assert [bucket["start"] for bucket in overview["buckets"]] == [
        date(2026, 1, 1),
        date(2026, 2, 1),
        date(2026, 3, 1),
    ]
    assert [bucket["count"] for bucket in overview["buckets"]] == [0, 0, 0]
