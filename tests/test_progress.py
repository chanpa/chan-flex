import re
from datetime import date, datetime, time, timedelta, timezone

import pytest
from freezegun import freeze_time
from sqlalchemy import event

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    ProgramRun,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import ActivityType, ExerciseType
from app.services.progress import ProgressService
from app.services.timezones import local_datetime
from tests.html_helpers import compact_html


@pytest.fixture
async def cardio_training(db_session, user, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    workout.is_archived = True
    cardio_occurrences = {}
    for position, unit, activity in (
        (1, "km", ActivityType.RUNNING),
        (2, "m", ActivityType.SWIMMING),
    ):
        occurrence = WorkoutExercise(
            workout_id=workout.id,
            exercise=Exercise(
                name=activity.value,
                exercise_type=ExerciseType.CARDIO,
                activity_type=activity,
            ),
            position=position,
            sets=None,
            reps=None,
            targets={"duration": 900},
        )
        db_session.add(occurrence)
        cardio_occurrences[unit] = occurrence
    await db_session.flush()
    sessions = []
    for finish, unit, duration, measurements in (
        (datetime(2026, 3, 8, 20), "km", 600, {"distance": 1, "calories": 0}),
        (datetime(2026, 3, 8, 23, 30), "m", 900, {"distance": 750, "calories": 50}),
        (datetime(2026, 3, 9, 10), "km", 300, {"distance": 2}),
        (None, "km", 1200, {"distance": 10, "calories": 500}),
    ):
        occurrence = cardio_occurrences[unit]
        session = WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=(finish or datetime(2026, 3, 9, 13)) - timedelta(hours=1),
            finished_at=finish,
            prescription=[
                {
                    "exercise_id": occurrence.exercise_id,
                    "workout_exercise_id": occurrence.id,
                    "exercise_type": "cardio",
                    "targets": {"duration": 900},
                    "measurement_units": {"distance": unit},
                }
            ],
        )
        db_session.add(session)
        await db_session.flush()
        db_session.add(
            CardioResult(
                session_id=session.id,
                workout_exercise_id=occurrence.id,
                duration_seconds=duration,
                measurements=measurements,
                completed_at=session.started_at,
            )
        )
        sessions.append(session)
    db_session.add(
        SessionSet(
            session_id=sessions[2].id,
            workout_exercise_id=workout_with_exercise["workout_exercise"].id,
            set_number=1,
            completed=True,
            weight_kg=30,
            reps_completed=5,
        )
    )
    await db_session.commit()
    return sessions


def test_progress_scales_keep_intervals_even_and_labels_readable():
    from app.services.progress_charts import bar_scale

    for peak, ticks in [
        (4, ["0", "1", "2", "3", "4"]),
        (5, ["0", "2", "4", "6"]),
        (11, ["0", "3", "6", "9", "12"]),
    ]:
        chart = bar_scale([None, 0, peak], "sessions")
        assert chart["chart_ticks"] == ticks
        assert chart["chart_top"] == int(ticks[-1])
    assert bar_scale([0.125], "cardio_distance")["chart_ticks"] == [
        "0",
        "0.04",
        "0.08",
        "0.12",
        "0.16",
    ]
    assert bar_scale([100_600.5], "volume")["chart_ticks"] == [
        "0",
        "30k",
        "60k",
        "90k",
        "120k",
    ]


async def test_large_fractional_volume_and_compact_cardio_totals(
    anonymous_client, login_as, db_session, user, workout_with_exercise, cardio_training
):
    """Large loads must keep their fractions across Overview and plan totals."""
    login_as(anonymous_client, user.id)
    db_session.add(
        SessionSet(
            session_id=cardio_training[2].id,
            workout_exercise_id=workout_with_exercise["workout_exercise"].id,
            set_number=2,
            completed=True,
            weight_kg=200.5,
            reps_completed=501,
        )
    )
    await db_session.refresh(cardio_training[2], ["cardio_results"])
    cardio = cardio_training[2].cardio_results[0]
    cardio.duration_seconds = 4317
    cardio.measurements = {"distance": 2, "calories": 1289}
    await db_session.commit()
    for path in ("/progress", "/progress/workouts", "/progress/programs"):
        page = await anonymous_client.get(path + "?range=all")
        assert page.status_code == 200
        html = compact_html(page.text)
        assert "100,600.5 kg" in html
        assert "1,339 kcal" in html
        if path == "/progress":
            assert "1h 37m" in html


@freeze_time("2026-03-19 10:00", real_asyncio=True)
async def test_short_sessions_keep_elapsed_time_and_fractional_loads_until_display(
    anonymous_client, login_as, db_session, user, workout_with_exercise
):
    login_as(anonymous_client, user.id)
    occurrence = workout_with_exercise["workout_exercise"]
    for day in (17, 18):
        start = datetime(2026, 3, day, 9)
        db_session.add(
            WorkoutSession(
                user_id=user.id,
                workout_id=occurrence.workout_id,
                started_at=start,
                finished_at=start + timedelta(seconds=45),
                sets=[
                    SessionSet(
                        workout_exercise_id=occurrence.id,
                        set_number=1,
                        completed=True,
                        reps_completed=1,
                        weight_kg=0.125,
                    )
                ],
            )
        )
    await db_session.commit()

    dashboard = compact_html((await anonymous_client.get("/")).text)
    week = dashboard.split('class="week-totals"')[1].split("</div>")[0]
    assert "2 min" in week
    assert "0.25 kg" in week
    for path, measure in (
        ("/progress", "duration"),
        ("/progress/workouts", "duration"),
        ("/progress/programs", "time"),
    ):
        day = await anonymous_client.get(
            f"{path}?range=custom&start=2026-03-18&end=2026-03-18&metric={measure}"
        )
        html = compact_html(day.text)
        assert 'aria-label="Training time · 45s"' in html
        for label in ("Training time", "Volume"):
            card = html.split(f'aria-label="{label} · ')[1].split("</article>")[0]
            assert "No change" in card
        assert ": 0:45</title>" in html
        assert "<td>0:45</td>" in html
        total = await anonymous_client.get(f"{path}?range=all&metric={measure}")
        summary = compact_html(total.text)
        assert 'aria-label="Training time · 2 min"' in summary
        assert 'aria-label="Volume · 0.25 kg"' in summary

        one_day = await anonymous_client.get(
            f"{path}?range=custom&start=2026-03-18&end=2026-03-18&metric=volume"
        )
        volume = compact_html(one_day.text)
        assert 'aria-label="Volume · 0.125 kg"' in volume
        assert ": 0.125 kg</title>" in volume
        assert "<td>0.125 kg</td>" in volume


@pytest.mark.parametrize(
    ("seconds", "weight", "elapsed_delta", "volume_delta"),
    [(51, 15, "+6.3%", "−6.3%"), (96, 176, "+100%", "+1,000%")],
)
async def test_progress_percentages_use_one_decimal_and_trim_trailing_zero(
    client,
    db_session,
    user,
    workout_with_exercise,
    seconds,
    weight,
    elapsed_delta,
    volume_delta,
):
    occurrence = workout_with_exercise["workout_exercise"]
    for day, duration, load in [(17, 48, 16), (18, seconds, weight)]:
        start = datetime(2026, 3, day, 9)
        db_session.add(
            WorkoutSession(
                user_id=user.id,
                workout_id=occurrence.workout_id,
                started_at=start,
                finished_at=start + timedelta(seconds=duration),
                sets=[
                    SessionSet(
                        workout_exercise_id=occurrence.id,
                        set_number=1,
                        completed=True,
                        reps_completed=1,
                        weight_kg=load,
                    )
                ],
            )
        )
    await db_session.commit()
    for path in ("/progress", "/progress/workouts", "/progress/programs"):
        page = await client.get(f"{path}?range=custom&start=2026-03-18&end=2026-03-18")
        html = compact_html(page.text)
        for label, change in (
            ("Training time", elapsed_delta),
            ("Volume", volume_delta),
        ):
            card = html.split(f'aria-label="{label} · ')[1].split("</article>")[0]
            assert change in card


async def test_overview_announces_a_cardio_duration_decrease_once(
    client, db_session, cardio_training
):
    await db_session.refresh(cardio_training[0], ["cardio_results"])
    cardio_training[0].cardio_results[0].duration_seconds = 1230
    await db_session.commit()

    response = await client.get(
        "/progress?range=custom&start=2026-03-09&end=2026-03-09"
    )
    assert "20:00 · −0:30 vs. 20:30" in compact_html(response.text)


async def test_plan_progress_opens_on_my_latest_qualifying_session(
    anonymous_client, login_as, db_session, user, workout_with_exercise, cardio_training
):
    earlier = WorkoutExercise(
        exercise=workout_with_exercise["exercise"],
        position=1,
        workout=Workout(name="Lifts", program=Program(name="Base", user=user)),
    )
    unused = Workout(name="Intervals", program=Program(name="Aerobic", user=user))
    other = User(google_id="another", email="another@example.test")
    # Put the Active Session on the older Workout.
    await db_session.delete(cardio_training[-1])
    db_session.add_all([earlier, unused, other])
    await db_session.flush()
    for owner, day, completed in (
        (user, 7, True),
        (user, 10, False),
        (other, 11, True),
        (user, None, True),
    ):
        db_session.add(
            WorkoutSession(
                user_id=owner.id,
                workout_id=earlier.workout_id,
                started_at=datetime(2026, 3, day or 12, 9),
                finished_at=datetime(2026, 3, day, 10) if day else None,
                sets=[
                    SessionSet(
                        workout_exercise_id=earlier.id,
                        set_number=1,
                        completed=completed,
                        reps_completed=5,
                        weight_kg=10,
                    )
                ],
            )
        )
    await db_session.commit()

    with freeze_time("2026-03-12 12:00", real_asyncio=True):
        login_as(anonymous_client, user.id)
        for kind, older, remaining, count in (
            ("workout", earlier.workout, unused, "3 qualifying attempts"),
            (
                "program",
                earlier.workout.program,
                unused.program,
                "3 qualifying sessions",
            ),
        ):
            current = workout_with_exercise[kind]
            path = f"/progress/{kind}s"
            response = await anonymous_client.get(path)
            assert response.status_code == 200
            page = compact_html(response.text)
            assert f'<h2 id="{kind}-progress-title">{current.name}</h2>' in page
            assert count in page
            assert 'id="chart-view"' in page
            picker = page.split('class="progress-options"')[1].split("</dialog>")[0]
            assert (
                picker.index(current.id)
                < picker.index(older.id)
                < picker.index(remaining.id)
            )
            explicit = await anonymous_client.get(
                path, params={f"{kind}_id": remaining.id}
            )
            assert (
                f'<h2 id="{kind}-progress-title">{remaining.name}</h2>'
                in compact_html(explicit.text)
            )
            assert "No qualifying Finished Sessions" in explicit.text


async def test_plan_progress_without_history(client, db_session, user):
    for kind in ("Workout", "Program"):
        page = await client.get(f"/progress/{kind.lower()}s")
        assert f"Create a {kind}" in page.text

    for name in ("Zumba", "Aerobics"):
        db_session.add(Workout(name=name, program=Program(name=name, user=user)))
    await db_session.commit()
    for kind in ("workout", "program"):
        page = await client.get(f"/progress/{kind}s")
        assert f'<h2 id="{kind}-progress-title">Aerobics</h2>' in compact_html(
            page.text
        )
        assert "No qualifying Finished Sessions" in page.text


@freeze_time("2026-03-19 10:00:00", real_asyncio=True)
async def test_progress_picker_shows_active_program_week(
    anonymous_client, login_as, db_session, user
):
    login_as(anonymous_client, user.id)
    plan = Program(user=user, name="Strength", duration_weeks=12)
    db_session.add(
        ProgramRun(program=plan, started_on=datetime(2026, 3, 1), paused_days=7)
    )
    await db_session.commit()
    page = await anonymous_client.get("/progress/programs")
    assert page.status_code == 200
    assert "Week 2 of 12" in " ".join(page.text.split())


@pytest.mark.parametrize("status", ["paused", "unfollowed", "archived"])
async def test_program_progress_prefers_a_followed_unpaused_program(
    db_session, user, workout_with_exercise, cardio_training, status
):
    recent = workout_with_exercise["program"]
    recent.is_archived = status == "archived"
    recent.following_paused = status == "unfollowed"
    if status == "paused":
        db_session.add(ProgramRun(program=recent, paused_on=date(2026, 3, 10)))
    current = Program(user=user, name="Strength")
    db_session.add(current)
    await db_session.commit()

    progress = await ProgressService(db_session).get_program_progress(user.id)
    assert progress["program"] == current
    assert progress["programs"] == [current, recent]


async def test_dashboard_leaves_old_sets_and_cardio_results_unloaded(
    anonymous_client, login_as, db_session, user, cardio_training
):
    old_mixed = cardio_training[2]
    # A new swim needs the earlier swim as a baseline, but not the old run.
    swim = cardio_training[1].prescription
    for day in (1, 2, 3, 4):
        recent = WorkoutSession(
            user_id=user.id,
            workout_id=old_mixed.workout_id,
            started_at=datetime(2028, 1, day, 9),
            finished_at=datetime(2028, 1, day, 10),
        )
        if day == 1:
            recent.prescription = swim
            recent.cardio_results = [
                CardioResult(
                    workout_exercise_id=swim[0]["workout_exercise_id"],
                    duration_seconds=1000,
                    measurements={},
                    completed_at=recent.finished_at,
                )
            ]
        db_session.add(recent)
    await db_session.commit()
    db_session.expunge_all()
    loaded = []

    @event.listens_for(db_session.sync_session, "loaded_as_persistent")
    def observe_details(session, row):
        if (
            isinstance(row, (SessionSet, CardioResult))
            and row.session_id == old_mixed.id
        ):
            loaded.append(type(row).__name__)

    with freeze_time("2028-01-04 15:00:00", real_asyncio=True):
        login_as(anonymous_client, user.id)
        dashboard = await anonymous_client.get("/")
    assert dashboard.status_code == 200
    assert "Tuesday, January 4, 2028: 0 sessions" in dashboard.text
    assert dashboard.text.count('class="history-star"') == 1
    assert loaded == []


async def test_dashboard_counts_records_from_a_single_completed_side(
    client, db_session, workout_with_exercise
):
    option = workout_with_exercise["workout_exercise"]
    option.side = "separate"
    option.sets = 1
    await db_session.commit()
    workout = workout_with_exercise["workout"]
    start = f"/programs/{workout.program_id}/workouts/{workout.id}/start"
    for reps in (4, 6):
        url = (await client.post(start)).headers["location"]
        session = (await client.get(url)).text
        left, _ = re.findall(r'data-set-url="([^"]+)"', session)
        assert (
            await client.post(left + "/log", data={"reps_completed": reps})
        ).is_success
        assert (await client.post(url + "/finish")).status_code == 303

    for path in ("/sessions", "/"):
        page = (await client.get(path)).text
        if path == "/":
            page = page.split('aria-label="Recent Sessions"')[1].split("</section>")[0]
        assert page.count('class="history-star"') == 1
        latest = page.split(f'href="{url}"', 1)[1].split("</a>", 1)[0]
        assert 'class="history-star"' in latest
        assert "0 sets completed" in latest


async def test_calendar_reads_only_qualifying_finishes_in_the_local_year(
    db_session, user, workout_with_exercise, cardio_training
):
    exercise = workout_with_exercise["workout_exercise"]
    other = User(google_id="another", email="another@example.test")
    other_exercise = WorkoutExercise(
        exercise_id=exercise.exercise_id,
        position=1,
        workout=Workout(name="Other", program=Program(name="Other", user=other)),
    )
    db_session.add(other_exercise)
    await db_session.flush()

    # Helsinki starts the first date at UTC+2 and ends the last date at UTC+3.
    first = datetime(2025, 3, 29, 22)
    end = datetime(2026, 3, 29, 21)
    tick = timedelta(microseconds=1)
    for finish, owner, occurrence, completed in (
        (first - tick, user, exercise, True),
        (first, user, exercise, True),
        (end - tick, user, exercise, True),
        (end, user, exercise, True),
        (datetime(2026, 3, 9, 12), user, exercise, False),
        (datetime(2026, 3, 9, 13), other, other_exercise, True),
    ):
        db_session.add(
            WorkoutSession(
                user_id=owner.id,
                workout_id=occurrence.workout_id,
                started_at=finish - timedelta(minutes=10),
                finished_at=finish,
                sets=[
                    SessionSet(
                        workout_exercise_id=occurrence.id,
                        set_number=1,
                        completed=completed,
                    )
                ],
            )
        )
    await db_session.commit()
    service = ProgressService(db_session)
    options = dict(today=date(2026, 3, 29), timezone_name="Europe/Helsinki")
    overview = await service.get_overview(user.id, **options)
    rows = []

    @event.listens_for(db_session.sync_session, "do_orm_execute")
    def capture_calendar_rows(state):
        result = state.invoke_statement().freeze()
        rows.extend(result())
        return result()

    calendar = await service.get_activity_calendar(user.id, **options)
    assert [count for _, count in calendar["weekly_trend"]] == [0, 0, 0, 0, 1, 2, 0, 1]
    assert sorted(rows) == [
        (first,),
        (datetime(2026, 3, 8, 20),),
        (datetime(2026, 3, 8, 23, 30),),
        (datetime(2026, 3, 9, 10),),
        (end - tick,),
    ]
    assert calendar["activity_days"] == overview["activity_days"]
    days = {day["date"]: day["count"] for day in calendar["activity_days"]}
    assert days[date(2025, 3, 30)] == days[date(2026, 3, 29)] == 1
    assert days[date(2026, 3, 8)] == 1
    assert days[date(2026, 3, 9)] == 2


async def test_cardio_sessions_count_once_on_local_finish_dates_and_disappear_on_delete(
    db_session, user, cardio_training
):
    filters = dict(
        range_key="custom",
        start_date=date(2026, 3, 9),
        end_date=date(2026, 3, 15),
        focus_start=date(2026, 3, 9),
        focus_end=date(2026, 3, 9),
        today=date(2026, 3, 15),
    )
    service = ProgressService(db_session)
    overview = await service.get_overview(
        user.id, timezone_name="Europe/Helsinki", **filters
    )
    assert overview["total_sessions"] == overview["buckets"][0]["count"] == 2
    assert overview["current_streak"] == overview["longest_streak"] == 2
    assert {row.id for row in overview["focus_sessions"]} == {
        row.id for row in cardio_training[1:3]
    }
    counts = {day["date"]: day["count"] for day in overview["activity_days"]}
    assert counts[date(2026, 3, 8)] == 1
    assert counts[date(2026, 3, 9)] == 2

    utc = await service.get_overview(user.id, timezone_name="UTC", **filters)
    assert utc["total_sessions"] == 1
    calendar = await service.get_activity_calendar(
        user.id, timezone_name="UTC", today=filters["today"]
    )
    assert calendar["activity_days"] == utc["activity_days"]
    counts = {day["date"]: day["count"] for day in calendar["activity_days"]}
    assert counts[date(2026, 3, 8)] == 2
    assert counts[date(2026, 3, 9)] == 1

    await db_session.delete(cardio_training[0])
    await db_session.delete(cardio_training[1])
    await db_session.commit()
    updated = await service.get_overview(
        user.id, timezone_name="Europe/Helsinki", **filters
    )
    assert updated["total_sessions"] == updated["current_streak"] == 1
    assert [row.id for row in updated["focus_sessions"]] == [cardio_training[2].id]


async def test_overview_compares_cardio_totals_without_changing_strength_volume(
    db_session, user, cardio_training
):
    service = ProgressService(db_session)
    overview = await service.get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 9),
        end_date=date(2026, 3, 15),
        today=date(2026, 3, 15),
    )
    statistics = {item["key"]: item for item in overview["statistics"]}
    assert statistics["duration"]["value"] == 120
    assert statistics["volume"]["value"] == 150
    assert statistics["volume"]["previous"] is None
    assert statistics["cardio_duration"]["value"] == 1200
    assert statistics["cardio_duration"]["change"] == 600
    assert statistics["cardio_distance"]["value"] == 2.75
    assert statistics["cardio_distance"]["change_percent"] == 175
    assert statistics["cardio_calories"]["value"] == 50
    assert statistics["cardio_calories"]["previous"] == 0
    assert statistics["cardio_calories"]["change"] == 50
    assert statistics["cardio_calories"]["change_percent"] is None

    await db_session.delete(cardio_training[1])
    await db_session.commit()
    overview = await service.get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 9),
        end_date=date(2026, 3, 15),
        today=date(2026, 3, 15),
    )
    calories = next(
        item for item in overview["statistics"] if item["key"] == "cardio_calories"
    )
    assert calories["value"] is calories["change"] is None
    assert calories["previous"] == 0


@pytest.mark.asyncio
async def test_overview_counts_only_owned_finished_sessions_with_a_completed_set(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    workout.is_archived = True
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
    (period,) = overview["buckets"]
    assert period["start"] == date(2026, 3, 2)
    assert period["end"] == date(2026, 3, 8)
    assert period["count"] == period["values"]["sessions"] == 1
    assert period["values"]["duration"] == 60
    assert period["values"]["sets"] == 1
    assert period["values"]["volume"] is None


async def test_daily_overview_measures_preserve_recorded_zeros_and_gaps(
    db_session, user, cardio_training
):
    overview = await ProgressService(db_session).get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 8),
        end_date=date(2026, 3, 10),
        bucket="daily",
        metric="cardio_calories",
        timezone_name="Europe/Helsinki",
    )
    assert overview["metric"] == "cardio_calories"
    days = overview["buckets"]
    assert all(day["start"] == day["end"] for day in days)
    values = [day["values"] for day in days]
    assert [row["sessions"] for row in values] == [1, 2, 0]
    assert [row["cardio_calories"] for row in values] == [0, 50, None]
    assert [row["volume"] for row in values] == [None, 150, 0]
    assert [row["cardio_distance"] for row in values] == [1, 2.75, None]
    assert overview["sparklines"]["sessions"] == [(0, 12), (34, 0), (68, 24)]
    assert overview["sparklines"]["volume"] == [None, (34, 0), (68, 24)]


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
    assert 'value="4w" selected' in compact_html(response.text)
    assert 'value="monthly" selected' in compact_html(response.text)
    assert "Finish a session with at least one logged set" in compact_html(
        response.text
    )
    assert 'hx-push-url="true"' not in compact_html(response.text)
    assert 'hx-target="#progress-view"' in compact_html(response.text)

    partial = await client.get(
        "/progress?range=4w&bucket=monthly", headers={"HX-Request": "true"}
    )
    assert partial.status_code == 200
    assert 'id="progress-view"' in compact_html(partial.text)
    assert "<html" not in compact_html(partial.text)


@pytest.mark.asyncio
async def test_progress_charts_reveal_each_period_value_on_pointer_hover(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=finished_at - timedelta(minutes=45),
        finished_at=finished_at,
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=occurrence.id,
            set_number=1,
            completed=True,
            weight_kg=50,
            reps_completed=5,
        )
    )
    await db_session.commit()

    weekly = await client.get("/progress?range=all&bucket=weekly")
    monthly = await client.get("/progress?range=all&bucket=monthly")
    program = await client.get(
        f"/progress?tab=programs&program_id={workout.program_id}&range=all"
    )
    workout_page = await client.get(
        f"/progress/workouts?workout_id={workout.id}&range=all&metric=volume"
    )

    assert weekly.status_code == monthly.status_code == 200
    assert program.status_code == workout_page.status_code == 200
    local_date = local_datetime(finished_at, user.timezone).date()
    week_start = local_date - timedelta(days=local_date.weekday())
    assert (
        f"<title>{week_start.strftime('%b %-d, %Y')}: 1 session</title>"
        in compact_html(weekly.text)
    )
    assert f"<title>{local_date.strftime('%B %Y')}: 1 session</title>" in compact_html(
        monthly.text
    )
    assert (
        f"<title>Week of {week_start.strftime('%b %-d, %Y')}: 1 session</title>"
        in compact_html(program.text)
    )
    assert (
        f"<title>{local_date.strftime('%b %-d, %Y')}: 250 kg</title>"
        in compact_html(workout_page.text)
    )


@pytest.mark.asyncio
async def test_all_history_range_includes_future_finished_sessions_in_every_view(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    today = date(2026, 3, 1)
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 3, 11),
        finished_at=datetime(2026, 3, 3, 12),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=occurrence.id,
            set_number=1,
            completed=True,
            weight_kg=50,
            reps_completed=5,
        )
    )
    await db_session.commit()

    service = ProgressService(db_session)
    overview = await service.get_overview(user.id, range_key="all", today=today)
    exercise = await service.get_exercise_progress(
        user.id,
        exercise_id=workout_with_exercise["exercise"].id,
        range_key="all",
        today=today,
    )
    program = await service.get_program_progress(
        user.id,
        program_id=workout.program_id,
        range_key="all",
        today=today,
    )
    workout_result = await service.get_workout_progress(
        user.id,
        workout_id=workout.id,
        range_key="all",
        today=today,
    )

    expected_end = date(2026, 3, 3)
    assert overview["end_date"] == expected_end
    assert exercise["end_date"] == expected_end
    assert program["end_date"] == expected_end
    assert workout_result["end_date"] == expected_end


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


@pytest.mark.asyncio
async def test_overview_includes_rolling_year_daily_activity_and_streaks(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    workout.is_archived = True
    # A two-session day counts twice. These weeks cross the calendar year.
    finished_days = [
        datetime(2025, 12, 29, 10),
        datetime(2026, 1, 5, 10),
        datetime(2026, 1, 12, 10),
        datetime(2026, 1, 21, 10),
        datetime(2026, 1, 21, 12),
        datetime(2026, 1, 20, 10),
    ]
    saved_sessions = []
    for finished_at in finished_days:
        session = WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=finished_at - timedelta(hours=1),
            finished_at=finished_at,
        )
        db_session.add(session)
        saved_sessions.append(session)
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
        range_key="4w",
        today=date(2026, 1, 21),
        timezone_name="Europe/Helsinki",
    )

    assert overview["activity_start"] == date(2025, 1, 22)
    days = {item["date"]: item["count"] for item in overview["activity_days"]}
    assert len(days) == 365
    assert days[date(2026, 1, 21)] == 2
    assert days[date(2026, 1, 20)] == 1
    assert days[date(2025, 12, 28)] == 0
    assert overview["average_sessions_per_week"] == 0.1
    assert overview["current_streak"] == 4
    assert overview["longest_streak"] == 4

    removed = saved_sessions[4]
    await db_session.delete(removed)
    await db_session.commit()
    after_delete = await ProgressService(db_session).get_overview(
        user.id, range_key="4w", today=date(2026, 1, 21)
    )
    updated_days = {
        item["date"]: item["count"] for item in after_delete["activity_days"]
    }
    assert updated_days[date(2026, 1, 21)] == 1


@pytest.mark.asyncio
async def test_daily_activity_uses_local_midnight_boundaries(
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
        timezone_name="Europe/Helsinki",
        today=date(2026, 3, 9),
    )

    counts = {item["date"]: item["count"] for item in overview["activity_days"]}
    assert counts[date(2026, 3, 8)] == 0
    assert counts[date(2026, 3, 9)] == 1


@pytest.mark.asyncio
async def test_daily_activity_drilldown_ignores_the_selected_frequency_range(
    client, db_session, user, workout_with_exercise
):
    local_now = local_datetime(datetime.now(timezone.utc), user.timezone)
    assert local_now is not None
    finished_date = local_now.date() - timedelta(days=150)
    finished_at = datetime.combine(finished_date, time(10))
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout_with_exercise["workout"].id,
        started_at=finished_at - timedelta(hours=1),
        finished_at=finished_at,
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=workout_with_exercise["workout_exercise"].id,
            set_number=1,
            completed=True,
        )
    )
    await db_session.commit()

    response = await client.get(
        "/progress",
        params={
            "range": "4w",
            "focus_start": finished_date.isoformat(),
            "focus_end": finished_date.isoformat(),
        },
    )

    assert response.status_code == 200
    assert f"Sessions on {finished_date.strftime('%b %-d, %Y')}" in response.text
    assert workout_with_exercise["workout"].name in response.text


@pytest.mark.asyncio
@pytest.mark.parametrize("paused", [False, True])
async def test_current_streak_survives_an_empty_ongoing_week(
    db_session, user, workout_with_exercise, paused
):
    workout = workout_with_exercise["workout"]
    exercise_row = workout_with_exercise["workout_exercise"]
    run = ProgramRun(program_id=workout.program_id, started_on=datetime(2026, 1, 5, 9))
    if paused:
        run.pause(date(2026, 1, 13))
    db_session.add(run)
    await db_session.flush()
    for finished_at in [datetime(2026, 1, 5, 10), datetime(2026, 1, 12, 10)]:
        session = WorkoutSession(
            user_id=user.id,
            program_run_id=run.id,
            workout_id=workout.id,
            started_at=finished_at - timedelta(hours=1),
            finished_at=finished_at,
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
        user.id, today=date(2026, 1, 20)
    )

    assert overview["current_streak"] == 2
    assert overview["longest_streak"] == 2


@pytest.mark.asyncio
async def test_overview_compares_selected_range_statistics_to_previous_equivalent_period(
    db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    sessions = [
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 3, 4, 10),
            finished_at=datetime(2026, 3, 4, 11),
        ),
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 3, 10, 10),
            finished_at=datetime(2026, 3, 10, 11),
        ),
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=datetime(2026, 3, 12, 10),
            finished_at=datetime(2026, 3, 12, 10, 30),
        ),
        WorkoutSession(
            user_id="someone-else",
            workout_id=workout.id,
            started_at=datetime(2026, 3, 11, 10),
            finished_at=datetime(2026, 3, 11, 11),
        ),
    ]
    db_session.add_all(sessions)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=sessions[0].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
                weight_kg=40,
                reps_completed=8,
            ),
            SessionSet(
                session_id=sessions[1].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
                weight_kg=50,
                reps_completed=8,
            ),
            SessionSet(
                session_id=sessions[2].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
            ),
            SessionSet(
                session_id=sessions[3].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
                weight_kg=500,
                reps_completed=8,
            ),
        ]
    )
    await db_session.commit()

    overview = await ProgressService(db_session).get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 9),
        end_date=date(2026, 3, 15),
        today=date(2026, 3, 15),
    )

    statistics = {item["key"]: item for item in overview["statistics"]}
    assert overview["comparisons_available"] is True
    assert statistics["sessions"] == {
        "key": "sessions",
        "label": "Finished sessions",
        "unit": "sessions",
        "value": 2,
        "previous": 1,
        "change": 1,
        "change_percent": 100,
    }
    assert statistics["volume"] == {
        "key": "volume",
        "label": "Training volume",
        "unit": "kg",
        "value": 400,
        "previous": 320,
        "change": 80,
        "change_percent": 25,
    }
    assert statistics["duration"] == {
        "key": "duration",
        "label": "Training time",
        "unit": "minutes",
        "value": 90,
        "previous": 60,
        "change": 30,
        "change_percent": 50,
    }
    assert statistics["records"] == {
        "key": "records",
        "label": "Personal records",
        "unit": "records",
        "value": 3,
        "previous": 0,
        "change": 3,
        "change_percent": None,
    }
    assert {
        record["metric"]: (
            record["session_id"],
            record["value"],
            record["previous_best"],
        )
        for record in overview["recent_records"]
    } == {
        "weight": (sessions[1].id, 50, 40),
        "volume": (sessions[1].id, 400, 320),
        "e1rm": (sessions[1].id, pytest.approx(63.333333), pytest.approx(50.666667)),
    }


@pytest.mark.asyncio
async def test_overview_omits_all_history_comparison_and_preserves_unknown_volume(
    db_session, user, workout_with_exercise
):
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout_with_exercise["workout"].id,
        started_at=datetime(2026, 3, 10, 10),
        finished_at=datetime(2026, 3, 10, 11),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=workout_with_exercise["workout_exercise"].id,
            set_number=1,
            completed=True,
        )
    )
    await db_session.commit()

    all_history = await ProgressService(db_session).get_overview(
        user.id, range_key="all", today=date(2026, 3, 15)
    )

    assert all_history["comparisons_available"] is False
    assert all(item["change"] is None for item in all_history["statistics"])

    custom = await ProgressService(db_session).get_overview(
        user.id,
        range_key="custom",
        start_date=date(2026, 3, 9),
        end_date=date(2026, 3, 15),
        today=date(2026, 3, 15),
    )
    volume = next(item for item in custom["statistics"] if item["key"] == "volume")
    assert volume["value"] is None
    assert volume["change"] is None
    assert volume["change_percent"] is None


async def test_partial_month_lists_only_contributing_sessions(
    db_session, user, cardio_training
):
    overview = await ProgressService(db_session).get_overview(
        user.id,
        timezone_name="Europe/Helsinki",
        range_key="custom",
        bucket="monthly",
        start_date=date(2026, 3, 9),
        end_date=date(2026, 3, 15),
        focus_start=date(2026, 3, 1),
        focus_end=date(2026, 3, 31),
        today=date(2026, 3, 31),
    )
    assert overview["buckets"][0]["count"] == 2
    assert {row.id for row in overview["focus_sessions"]} == {
        row.id for row in cardio_training[1:3]
    }


async def test_dashboard_training_week_matches_overview(
    anonymous_client, login_as, user, cardio_training
):
    with freeze_time("2026-03-09 15:00", real_asyncio=True) as clock:
        login_as(anonymous_client, user.id)
        for zone, total in (("Europe/Helsinki", 2), ("UTC", 1)):
            await anonymous_client.post("/settings/timezone", data={"timezone": zone})
            home = compact_html((await anonymous_client.get("/")).text)
            progress = (await anonymous_client.get("/progress")).text
            label = f"Monday, March 9, 2026: {total} session"
            assert label in progress
            assert f"Today, {label}" in home
            week = home.split('id="weekly-goal"')[1].split("</section>")[0]
            assert f"{total} of 4 sessions" in week
            assert "150 kg" in week
            for index, attempt in enumerate(cardio_training):
                assert (attempt.id in week) == (
                    index == 2 or (index == 1 and total == 2)
                )
        clock.tick(timedelta(days=7))
        assert "0 of 4 sessions" in (await anonymous_client.get("/")).text
