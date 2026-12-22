import re
from datetime import datetime

import pytest
from freezegun import freeze_time

from app.db.models import (
    Program,
    ProgramRun,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from tests.html_helpers import compact_html


async def add_workout(db, program, name, day, exercise=None):
    workout = Workout(program_id=program.id, name=name, day_number=day)
    db.add(workout)
    await db.flush()
    if exercise:
        db.add(
            WorkoutExercise(workout_id=workout.id, exercise_id=exercise.id, position=1)
        )
    await db.commit()
    return workout


@pytest.mark.asyncio
async def test_dashboard_bookmark_keeps_active_session_and_next_workout(
    client, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    second = await add_workout(db_session, program, "Workout B", 2, items["exercise"])
    start = f"/programs/{program.id}/workouts/{first.id}/start"
    finished = (await client.post(start)).headers["location"]
    assert (await client.post(f"{finished}/finish")).status_code == 303
    active = (await client.post(start)).headers["location"]

    direct = await client.get("/")
    bookmarked = await client.get("/u/dash", follow_redirects=True)

    assert len(bookmarked.history) == 1
    assert bookmarked.url == direct.url
    for dashboard in (direct, bookmarked, await client.get("/programs")):
        assert dashboard.status_code == 200
        page = compact_html(dashboard.text)
        resume = f'href="{active}"'
        if dashboard.url.path == "/programs":
            assert f"Resume {first.name}" in page
        else:
            assert "Resume workout</a>" in page
        assert page.index(resume) < page.index("Followed Programs")
        suggestion = page.split(
            f'href="/programs/{program.id}/workouts/{second.id}"', 1
        )[1].split("</li>", 1)[0]
        assert "Workout B" in suggestion
        assert resume in suggestion and "Resume session" in suggestion
        assert f'aria-label="Resume session · {first.name}"' in suggestion


@pytest.mark.asyncio
async def test_dashboard_suggests_the_next_trainable_workout(
    client, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    await add_workout(db_session, program, "Empty Workout", 2)
    third = await add_workout(db_session, program, "Workout C", 3, items["exercise"])
    fourth = await add_workout(db_session, program, "Workout D", 4, items["exercise"])

    def workout_url(workout):
        return f"/programs/{program.id}/workouts/{workout.id}"

    async def expect_next(workout):
        dashboard = await client.get("/")
        assert f'aria-label="Start next workout: {workout.name}"' in dashboard.text
        for page in (dashboard, await client.get("/programs")):
            assert (
                re.search(r'action="([^"]+/start)"', page.text)[1]
                == f"{workout_url(workout)}/start"
            )

    await expect_next(first)
    started = await client.post(f"{workout_url(third)}/start")
    third_session = started.headers["location"]
    assert (await client.post(f"{third_session}/finish")).status_code == 303
    await expect_next(fourth)
    started = await client.post(f"{workout_url(fourth)}/start")
    fourth_session = started.headers["location"]
    assert (await client.post(f"{fourth_session}/finish")).status_code == 303
    await expect_next(first)
    assert (
        await client.post(
            f"{fourth_session}/delete", data={"intent": "delete_finished"}
        )
    ).status_code == 303
    await expect_next(fourth)


@pytest.mark.asyncio
async def test_dashboard_skips_archives_and_resets_the_suggestion_on_restore(
    client, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    second = await add_workout(db_session, program, "Workout B", 2, items["exercise"])
    third = await add_workout(db_session, program, "Workout C", 3, items["exercise"])
    fourth = await add_workout(db_session, program, "Workout D", 4, items["exercise"])
    program_url = f"/programs/{program.id}"
    started = await client.post(f"{program_url}/workouts/{second.id}/start")
    session_url = started.headers["location"]
    assert (await client.post(f"{session_url}/finish")).status_code == 303
    for workout in (second, third):
        assert (
            await client.post(f"{program_url}/workouts/{workout.id}/archive")
        ).status_code == 303

    dashboard = await client.get("/")
    assert f'aria-label="Start next workout: {fourth.name}"' in dashboard.text
    for workout in (second, third):
        assert f"{program_url}/workouts/{workout.id}/start" not in dashboard.text

    assert (await client.post(f"{program_url}/archive")).status_code == 303
    assert (await client.post(f"{program_url}/restore")).status_code == 303
    dashboard = await client.get("/")
    assert f'aria-label="Start next workout: {first.name}"' in dashboard.text
    assert (await client.get(session_url)).status_code == 200


@pytest.mark.asyncio
async def test_restart_keeps_yesterdays_activity_but_resets_next_workout(
    anonymous_client, login_as, db_session, user, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    second = await add_workout(db_session, program, "Workout B", 2, items["exercise"])
    untrained = Program(user_id=user.id, name="Aardvark")
    run = ProgramRun(program_id=program.id, started_on=datetime(2026, 3, 8, 22))
    db_session.add_all([run, untrained])
    await db_session.flush()
    db_session.add(
        WorkoutSession(
            user_id=user.id,
            program_run_id=run.id,
            workout_id=first.id,
            started_at=run.started_on,
            finished_at=datetime(2026, 3, 8, 23),
            sets=[
                SessionSet(
                    workout_exercise_id=items["workout_exercise"].id,
                    set_number=1,
                    completed=True,
                )
            ],
        )
    )
    await db_session.commit()
    url = f"/programs/{program.id}"
    with freeze_time("2026-03-10 10:00", real_asyncio=True):
        login_as(anonymous_client, user.id)
        before = await anonymous_client.get("/")
        assert f'aria-label="Start next workout: {second.name}"' in before.text
        assert (
            await anonymous_client.post(f"{url}/complete/{run.id}")
        ).status_code == 303
        assert (await anonymous_client.post(f"{url}/restore")).status_code == 303
        dashboard = (await anonymous_client.get("/")).text
    assert 'aria-label="Monday, March 9, 2026: 1 session' in dashboard
    assert f'aria-label="Start next workout: {first.name}"' in dashboard
    assert dashboard.index(f"dashboard-program-{program.id}") < dashboard.index(
        f"dashboard-program-{untrained.id}"
    )


@pytest.mark.asyncio
async def test_dashboard_orders_by_session_activity_and_finish_order(
    client, db_session, user, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    second = await add_workout(db_session, program, "Workout B", 2, items["exercise"])
    third = await add_workout(db_session, program, "Workout C", 3, items["exercise"])
    other = Program(user_id=user.id, name="Other")
    empty = [
        Program(id="untrained-b", user_id=user.id, name="Aardvark"),
        Program(id="untrained-a", user_id=user.id, name="Aardvark"),
        Program(id="untrained-z", user_id=user.id, name="Zebra"),
    ]
    db_session.add_all([other, *empty])
    await db_session.commit()
    other_workout = await add_workout(
        db_session, other, "Other Workout", 1, items["exercise"]
    )
    run = ProgramRun(program_id=program.id)
    other_run = ProgramRun(program_id=other.id)
    db_session.add_all([run, other_run])
    await db_session.flush()
    db_session.add_all(
        [
            WorkoutSession(
                user_id=user.id,
                program_run_id=(other_run.id if workout == other_workout else run.id),
                workout_id=workout.id,
                started_at=datetime(2026, 1, start),
                finished_at=datetime(2026, 1, finish),
            )
            for workout, start, finish in (
                (second, 1, 5),
                (first, 3, 4),
                (other_workout, 3, 4),
            )
        ]
    )
    other.updated_at = datetime(2030, 1, 1)
    await db_session.commit()

    async def expect_order(active_session=None):
        for path in ("/", "/programs"):
            page = (await client.get(path)).text
            if active_session:
                next_row = page.split(
                    f'href="/programs/{program.id}/workouts/{third.id}"', 1
                )[1].split("</li>", 1)[0]
                assert third.name in next_row
                assert f'href="{active_session}"' in next_row
            else:
                assert f'aria-label="Start next workout: {third.name}"' in page
            cards = [
                page.index(f'aria-labelledby="dashboard-program-{item}"')
                for item in (
                    program.id,
                    other.id,
                    "untrained-a",
                    "untrained-b",
                    "untrained-z",
                )
            ]
            assert cards == sorted(cards)

    await expect_order()
    placement = f"/programs/{other.id}/workouts/{other_workout.id}"
    saved = (await client.post(placement + "/save")).headers["location"]
    active = (await client.post(saved + "/start")).headers["location"]
    await expect_order(active)
    assert (await client.post(active + "/finish")).status_code == 303
    await expect_order()


@pytest.mark.asyncio
async def test_pause_guards_only_affected_training_and_keeps_rotation(
    client, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    second = await add_workout(db_session, program, "Next B", 2, items["exercise"])
    url = f"/programs/{program.id}"
    workout = f"{url}/workouts/{items['workout'].id}"
    session = (await client.post(f"{workout}/start")).headers["location"]
    assert (await client.post(f"{url}/run/pause")).status_code == 409
    await client.post(f"{session}/finish")
    pause = await client.post(f"{url}/run/pause", params={"return_to": url})
    assert pause.headers["location"] == url
    assert (await client.post(f"{workout}/start")).status_code == 409
    assert f"{workout}/start" not in (await client.get(workout)).text
    assert f"{workout}/start" not in (await client.get(url)).text
    suggestion = f'aria-label="Start next workout: {second.name}"'
    assert suggestion not in (await client.get("/")).text
    resume = await client.post(f"{url}/run/resume", params={"return_to": "//evil.test"})
    assert resume.headers["location"] == "/programs"
    assert suggestion in (await client.get("/")).text
    other = Program(user_id=program.user_id, name="Other")
    db_session.add(other)
    await db_session.flush()
    extra = await add_workout(db_session, other, "Extra", 1, items["exercise"])
    assert (
        await client.post(f"/programs/{other.id}/workouts/{extra.id}/start")
    ).status_code == 303
    assert (await client.post(f"{url}/run/pause")).status_code == 303


@pytest.mark.asyncio
async def test_provisional_week_on_open_and_planned_program(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    program = item["program"]
    url = f"/programs/{program.id}"
    start = f"{url}/workouts/{item['workout'].id}/start"
    assert "Ready to start" in compact_html((await client.get(url)).text)
    attempt = (await client.post(start)).headers["location"]
    assert "Week 1 (provisional)" in compact_html((await client.get(url)).text)
    await client.post(f"{attempt}/abandon")
    assert "Ready to start" in compact_html((await client.get(url)).text)
    program.duration_weeks = 12
    await db_session.commit()
    session = (await client.post(start)).headers["location"]
    assert "Week 1 of 12 (provisional)" in compact_html((await client.get(url)).text)
    await client.post(f"{session}/finish")
    await client.post(f"{session}/delete", data={"intent": "delete_finished"})
    detail = compact_html((await client.get(url)).text)
    assert "Week 1 of 12" in detail and "provisional" not in detail


@pytest.mark.asyncio
async def test_schedule_recurs_on_local_weekdays_without_catch_up(
    client, db_session, user, workout_with_exercise, monkeypatch
):
    items = workout_with_exercise
    program = items["program"]
    first = items["workout"]
    second = await add_workout(db_session, program, "Workout B", 2, items["exercise"])
    third = await add_workout(db_session, program, "Workout C", 3, items["exercise"])
    user.timezone = "Europe/Helsinki"
    await db_session.commit()
    url = f"/programs/{program.id}"
    assert "Today’s workout" not in (await client.get("/")).text
    saved = await client.post(
        f"{url}/schedule", data={"Monday": first.id, "Thursday": first.id}
    )
    assert saved.status_code == 303

    class Clock(datetime):
        @classmethod
        def now(cls, tz):
            return instant.astimezone(tz)

    monkeypatch.setattr("app.services.timezones.datetime", Clock)
    instant = datetime.fromisoformat("2026-12-13T23:00:00Z")
    monday = (await client.get("/")).text
    assert "Today’s workout" in monday
    assert monday.count(f"{url}/workouts/{first.id}/start") == 1
    assert f'aria-label="Start next workout: {first.name}"' in monday
    instant = datetime.fromisoformat("2026-12-14T23:00:00Z")
    assert "Today’s workout" not in (await client.get("/")).text
    started = await client.post(f"{url}/workouts/{second.id}/start")
    assert (
        await client.post(started.headers["location"] + "/finish")
    ).status_code == 303
    instant = datetime.fromisoformat("2026-12-16T23:00:00Z")
    thursday = (await client.get("/")).text
    assert "Today’s workout" in thursday
    assert f'aria-label="Start next workout: {third.name}"' in thursday
    assert f"{url}/workouts/{first.id}/start" in thursday
    assert (await client.post(f"{url}/run/pause")).status_code == 303
    assert "Today’s workout" not in (await client.get("/")).text
    assert "Weekly schedule" not in (await client.get(url)).text
    assert (await client.post(f"{url}/run/resume")).status_code == 303
    assert "Today’s workout" in (await client.get("/")).text
    assert (await client.post(f"{url}/workouts/{first.id}/archive")).status_code == 303
    assert "Today’s workout" not in (await client.get("/")).text


@pytest.mark.asyncio
async def test_foreign_program_settings_check_access_before_validation(
    client, db_session
):
    owner = User(name="Owner", email="owner@example.test", google_id="owner")
    program = Program(user=owner, name="Private")
    db_session.add(program)
    await db_session.commit()
    url = f"/programs/{program.id}"
    rest = await client.post(f"{url}/rest", data={"rest_days": "-1"})
    schedule = await client.post(f"{url}/schedule", data={"Monday": "missing"})
    assert rest.status_code == schedule.status_code == 404


@pytest.mark.asyncio
async def test_another_programs_workout_cannot_replace_the_schedule(
    client, db_session, workout_with_exercise, user
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    other = Program(user_id=user.id, name="Other")
    db_session.add(other)
    await db_session.flush()
    outside = await add_workout(db_session, other, "Other Workout", 1)

    url = f"/programs/{program.id}"
    saved = await client.post(f"{url}/schedule", data={"Monday": workout.id})
    assert saved.status_code == 303
    rejected = await client.post(f"{url}/schedule", data={"Monday": outside.id})
    assert rejected.status_code == 422
    detail = compact_html((await client.get(url)).text)
    assert f'value="{workout.id}" selected' in detail


@pytest.mark.asyncio
async def test_personal_rest_days(client, workout_with_exercise):
    url = f"/programs/{workout_with_exercise['program'].id}"
    for value, status, saved in (
        ("2", 303, "2"),
        ("-1", 422, "2"),
        ("1.5", 422, "2"),
        ("abc", 422, "2"),
        ("1000000", 422, "2"),
        ("0", 303, "0"),
        ("", 303, ""),
    ):
        result = await client.post(f"{url}/rest", data={"rest_days": value})
        assert result.status_code == status
        detail = (await client.get(url)).text
        rest_input = detail.split('name="rest_days"')[1].split(">")[0]
        assert f'value="{saved}"' in rest_input
        assert (
            f"{saved} rest days" if saved not in ("0", "") else "No rest delay"
        ) in detail


@pytest.mark.asyncio
async def test_rest_counts_full_local_days_in_this_run(
    client, db_session, user, workout_with_exercise, monkeypatch
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    program.schedule = {"Wednesday": workout.id}
    program.rest_days = 2
    user.timezone = "Europe/Helsinki"
    run = ProgramRun(program_id=program.id, started_on=datetime(2026, 12, 13, 22))
    db_session.add(run)
    await db_session.flush()
    db_session.add(
        WorkoutSession(
            user_id=user.id,
            program_run_id=run.id,
            workout_id=workout.id,
            started_at=datetime(2026, 12, 13, 22),
            finished_at=datetime(2026, 12, 13, 23),
        )
    )
    await db_session.commit()

    class Clock(datetime):
        @classmethod
        def now(cls, tz):
            return instant.astimezone(tz)

    monkeypatch.setattr("app.services.timezones.datetime", Clock)
    instant = datetime.fromisoformat("2026-12-16T21:59:00Z")
    advice = "Thursday, 17 Dec 2026"
    dashboard = (await client.get("/")).text
    assert advice in dashboard
    assert "Today’s workout" in dashboard
    url = f"/programs/{program.id}"
    start = f"{url}/workouts/{workout.id}/start"
    assert dashboard.count(start) == 1
    early = await client.post(start)
    assert (
        await client.post(early.headers["location"] + "/abandon")
    ).status_code == 303
    assert advice in (await client.get("/")).text
    instant = datetime.fromisoformat("2026-12-16T22:00:00Z")
    assert advice not in (await client.get("/")).text
    instant = datetime.fromisoformat("2026-12-16T21:59:00Z")
    assert (await client.post(url + "/archive")).status_code == 303
    assert (await client.post(url + "/restore")).status_code == 303
    assert advice not in (await client.get("/")).text


@pytest.mark.asyncio
async def test_run_controls_across_dashboard_program_and_saved_workout(
    client, workout_with_exercise
):
    items = workout_with_exercise
    program = f"/programs/{items['program'].id}"
    workout = f"{program}/workouts/{items['workout'].id}"
    start = f"{workout}/start"

    async def expect_controls(label, *, can_start, action=None):
        for path in ("/", program, workout):
            response = await client.get(path)
            assert response.status_code == 200
            page = compact_html(response.text)
            if path == "/" and "provisional" in label:
                assert f'href="{session}"' in page and "Resume session" in page
                assert f'action="{start}"' not in page
            else:
                assert (f'action="{start}"' in page) == can_start
            if path == workout and action != "resume":
                assert label not in page
                assert f"{program}/run/" not in page
            else:
                assert (
                    label.removeprefix("In progress · ") if path != workout else label
                ) in page
                for control in ("pause", "resume"):
                    assert (f"{program}/run/{control}" in page) == (control == action)

    await expect_controls("Ready to start", can_start=True)
    session = (await client.post(start)).headers["location"]
    await expect_controls("Week 1 (provisional)", can_start=True)
    assert (await client.post(f"{session}/finish")).status_code == 303
    await expect_controls("In progress · Week 1", can_start=True, action="pause")
    assert (await client.post(f"{program}/run/pause")).status_code == 303
    stale = await client.post(start)
    assert stale.status_code == 409
    assert "Resume this Program" in stale.text
    assert "dashboard-active-title" not in (await client.get("/")).text
    await expect_controls("Paused · Week 1", can_start=False, action="resume")


@pytest.mark.asyncio
async def test_empty_and_archived_workouts_have_no_start_across_views(
    client, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    url = f"/programs/{program.id}"
    empty = await add_workout(db_session, program, "Empty", 2)
    saved = f"{url}/workouts/{items['workout'].id}"

    async def expect_no_start(workout, program_page):
        for path in ("/", program_page, workout):
            response = await client.get(path)
            assert response.status_code == 200
            assert f"{workout}/start" not in response.text

    await expect_no_start(f"{url}/workouts/{empty.id}", url)
    assert (await client.post(f"{saved}/archive")).status_code == 303
    await expect_no_start(saved, f"{url}/workouts/archived")
    assert (await client.post(f"{saved}/restore")).status_code == 303
    assert (await client.post(f"{url}/archive")).status_code == 303
    await expect_no_start(saved, url)
    assert f"dashboard-program-{program.id}" not in (await client.get("/")).text
    assert (await client.post(f"{saved}/start")).status_code == 409


@pytest.mark.asyncio
async def test_manual_supplementary_start_keeps_captured_role(
    client, login_as, user, db_session, workout_with_exercise
):
    items = workout_with_exercise
    program = items["program"]
    url = f"/programs/{program.id}"
    optional = f"{url}/workouts/{items['workout'].id}"
    lift = await add_workout(db_session, program, "Lift", 2, items["exercise"])
    await add_workout(db_session, program, "Next lift", 3, items["exercise"])
    regular = f"{url}/workouts/{lift.id}/start"
    assert (
        await client.post(url + "/schedule", data={"Monday": items["workout"].id})
    ).status_code == 303

    async def classify(role):
        response = await client.post(
            optional + "/edit", data={"name": "Stretch", "role": role}
        )
        assert response.status_code == 303

    await classify("supplementary")
    assert 'aria-label="Start next workout: Lift"' in (await client.get("/")).text
    assert (
        await client.post(url + "/schedule", data={"Monday": items["workout"].id})
    ).status_code == 422
    with freeze_time("2026-12-13 12:00", real_asyncio=True) as clock:
        client.cookies.clear()
        login_as(client, user.id)
        session = (await client.post(optional + "/start")).headers["location"]
        assert (await client.post(regular)).status_code == 409
        active = (await client.get(session)).text
        set_url = re.search(r'data-set-url="([^"]+)"', active)[1]
        await client.post(
            set_url + "/log", data={"reps_completed": "6", "weight_kg": "20"}
        )
        await classify("regular")
        assert f'value="{items["workout"].id}" selected' not in compact_html(
            (await client.get(url)).text
        )
        assert (await client.post(session + "/finish")).status_code == 303
        assert "Supplementary" in (await client.get(session)).text
        assert "Ready to start" in (await client.get(url)).text
        await classify("supplementary")
        clock.move_to("2026-12-16 12:00")
        attempt = (await client.post(regular)).headers["location"]
        assert "Week 1 (provisional)" in compact_html((await client.get(url)).text)
        await client.post(attempt + "/abandon")
        assert "Ready to start" in (await client.get(url)).text
        await client.post(url + "/rest", data={"rest_days": "2"})
        clock.move_to("2026-12-16 19:00")
        retry = (await client.post(regular)).headers["location"]
        clock.move_to("2026-12-17 08:00")
        assert (await client.post(retry + "/finish")).status_code == 303
        clock.move_to("2026-12-18 08:00")
        extra = (await client.post(optional + "/start")).headers["location"]
        assert (await client.post(extra + "/finish")).status_code == 303
        dashboard = (await client.get("/")).text
        assert "Sunday, 20 Dec 2026" in dashboard
        assert 'aria-label="Start next workout: Next lift"' in dashboard
        await client.post(retry + "/delete", data={"intent": "delete_finished"})
        assert "Sunday, 20 Dec 2026" not in (await client.get("/")).text
        progress = (
            await client.get("/progress/programs", params={"program_id": program.id})
        ).text
        assert "Run 1 · Dec 16, 2026" in compact_html(progress)
        assert "1 session. View sessions" in progress
        assert 'href="/progress?range=1y"' in dashboard
        calendar = (await client.get("/progress?range=1y")).text
        assert "Sunday, December 13, 2026: 1 session" in calendar


async def test_optional_run_activity_and_access(
    client, user, anonymous_client, login_as, db_session, workout_with_exercise
):
    items = workout_with_exercise
    url = f"/programs/{items['program'].id}"
    placement = f"{url}/workouts/{items['workout'].id}"
    edit = {"name": "Optional", "role": "supplementary"}
    await client.post(placement + "/edit", data=edit)
    other = User(name="Viewer", email="viewer@example.test", google_id="viewer")
    db_session.add(other)
    await db_session.commit()
    with freeze_time("2026-12-13 21:00", real_asyncio=True):
        client.cookies.clear()
        login_as(client, user.id)
        login_as(anonymous_client, other.id)
        for _ in range(2):
            session = (await client.post(placement + "/start")).headers["location"]
            active = (await client.get(session)).text
            assert "Supplementary Workout" in active
            set_url = re.search(r'data-set-url="([^"]+)"', active)[1]
            await client.post(
                set_url + "/log", data={"reps_completed": "6", "weight_kg": "20"}
            )
            assert (await client.post(session + "/finish")).status_code == 303
        dashboard = (await client.get("/")).text
        assert "Start next workout:" not in dashboard
        current = (await client.get("/programs")).text
        assert "Start next workout:" not in current
        assert f'action="{placement}/start"' in current
        assert "Sunday, December 13, 2026: 2 sessions" in dashboard
        progress = (
            await client.get(
                "/progress/programs", params={"program_id": items["program"].id}
            )
        ).text
        assert "Run 1 · Dec 13, 2026" in compact_html(progress)
        assert "2 sessions. View sessions" in progress
        assert (await anonymous_client.get(session)).status_code == 404
        assert session not in (await anonymous_client.get("/sessions")).text
        assert (await client.post(url + "/run/pause")).status_code == 303
        assert (await client.post(placement + "/start")).status_code == 409
        await client.post(url + "/run/resume")
        await client.post(url + "/archive")
        assert (await client.post(placement + "/edit", data=edit)).status_code == 409
        assert (await client.post(placement + "/start")).status_code == 409
        assert (await client.post(url + "/restore")).status_code == 303
        restored = (await client.get("/")).text
        assert "Start next workout:" not in restored and "Start Optional" in restored
        assert "Supplementary Workout" in (await client.get(session)).text
