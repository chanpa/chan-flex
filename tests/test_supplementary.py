import re

from freezegun import freeze_time

from app.db.models import User


async def optional(client, workout):
    path = f"/programs/{workout.program_id}/workouts/{workout.id}"
    assert (
        await client.post(
            path + "/edit", data={"name": workout.name, "role": "supplementary"}
        )
    ).status_code == 303
    return path


async def save(client, path, **data):
    response = await client.post(path + "/reminder", data=data)
    assert response.status_code == 303, response.text


async def log_first_set(client, session):
    url = re.search(r'data-set-url="([^"]+)"', (await client.get(session)).text)[1]
    assert (
        await client.post(url + "/log", data={"reps_completed": "6", "weight_kg": "20"})
    ).is_success


async def finish(client, path, empty=False):
    session = (await client.post(path + "/start")).headers["location"]
    if not empty:
        await log_first_set(client, session)
    assert (await client.post(session + "/finish")).status_code == 303
    return session


async def test_private_and_recommended_schedule_summaries(
    client, workout_with_exercise
):
    path = await optional(client, workout_with_exercise["workout"])

    async def summaries():
        detail = await client.get(path)
        assert detail.status_code == 200
        return detail.text.split("Suggested schedule")

    await save(client, path, mode="count", every=1, scope="all", placement="after")
    await save(client, path, action="recommend", mode="count", every=4)
    private, public = await summaries()
    assert (
        "After each regular workout across all followed Programs · After Regular Workout"
        in private
    )
    assert "<small>Every 4 regular workouts</small>" in public
    assert 'name="scope"' not in public and 'name="first"' not in public

    await save(client, path, mode="days", every=1)
    await save(client, path, action="recommend", mode="weeks", every=1)
    private, public = await summaries()
    assert "<small>Every day</small>" in private
    assert "<small>Every week</small>" in public

    await save(
        client, path, action="recommend", mode="days", every=3, placement="after"
    )
    await save(client, path, action="disable")
    private, public = await summaries()
    assert "<small>Manual only</small>" in private
    assert "Every 3 days · After Regular Workout" in public


async def test_interval_across_midnight_and_clock_change(
    anonymous_client, login_as, user, workout_with_exercise
):
    client = anonymous_client
    with freeze_time("2026-03-23 13:00", real_asyncio=True) as clock:
        login_as(client, user.id)
        path = await optional(client, workout_with_exercise["workout"])
        assert "Due " not in (await client.get("/")).text
        await save(client, path, mode="days", every=3)
        assert "Due 2026-03-23" in (await client.get("/")).text
        await finish(client, path)
        assert "Due 2026-03-26" in (await client.get("/")).text
        clock.move_to("2026-03-28 21:59")
        await finish(client, path, empty=True)
        assert "Due 2026-03-26" in (await client.get("/")).text
        await finish(client, path)
        assert "Due 2026-03-31" in (await client.get("/")).text
        clock.move_to("2026-03-28 22:01")
        early = await finish(client, path)
        assert "Due 2026-04-01" in (await client.get("/")).text
        await client.post(early + "/delete", data={"intent": "delete_finished"})
        assert "Due 2026-03-31" in (await client.get("/")).text


async def test_fixed_dates_actions_and_restart(
    anonymous_client, login_as, user, workout_with_exercise
):
    client = anonymous_client
    with freeze_time("2026-03-23 13:00", real_asyncio=True) as clock:
        login_as(client, user.id)
        path = await optional(client, workout_with_exercise["workout"])
        plan = path.split("/workouts")[0]
        await save(client, path, mode="weeks", every=2, first="2026-04-04")
        assert "Due 2026-04-04" in (await client.get("/")).text
        await finish(client, path)
        assert "Due 2026-04-06" in (await client.get("/")).text
        clock.tick(1)
        await save(
            client,
            path,
            mode="weekdays",
            weekday=["Tuesday", "Saturday"],
            placement="after",
        )
        assert "Due 2026-03-24" in (await client.get("/")).text
        clock.move_to("2026-03-25")
        await finish(client, path)
        assert "Due 2026-03-28" in (await client.get("/")).text
        clock.move_to("2026-03-28")
        await save(client, path, action="tomorrow")
        assert "Due 2026-03-29" in (await client.get("/")).text
        await save(client, path, action="snooze", until="2026-04-02")
        await client.post(plan + "/archive")
        assert "Due " not in (await client.get("/")).text
        assert (
            await client.post(path + "/reminder", data={"action": "reset"})
        ).status_code == 409
        await client.post(plan + "/restore")
        assert "Due 2026-04-02" in (await client.get("/")).text
        clock.move_to("2026-04-02")
        await save(client, path, action="skip")
        assert "Due 2026-04-04" in (await client.get("/")).text
        await finish(client, path, empty=True)
        await client.post(plan + "/run/pause")
        clock.move_to("2026-05-01")
        client.cookies.clear()
        login_as(client, user.id)
        assert "Due " not in (await client.get("/")).text
        await client.post(plan + "/run/resume")
        page = (await client.get("/")).text
        assert page.count("Due ") == 1 and "Due 2026-04-04" in page
        assert re.search(r'value="after"\s+selected', (await client.get(path)).text)
        await save(client, path, action="reset")
        assert not re.search(r'value="after"\s+selected', (await client.get(path)).text)
        assert "Due 2026-05-02" in (await client.get("/")).text
        await save(client, path, action="disable")
        assert "Supplementary reminders" not in (await client.get("/")).text


async def test_count_sources_partial_and_standalone(
    anonymous_client, login_as, user, db_session, workout_with_exercise
):
    client = anonymous_client
    items = workout_with_exercise
    items["workout_exercise"].side = "separate"
    await db_session.commit()
    with freeze_time("2026-03-23 13:00", real_asyncio=True) as clock:
        login_as(client, user.id)
        plan = f"/programs/{items['program'].id}"
        regular = f"{plan}/workouts/{items['workout'].id}"
        source = (await client.post(regular + "/save")).headers["location"]
        other = (await client.post("/programs", data={"name": "Travel"})).headers[
            "location"
        ]

        async def copy(url):
            path = (
                await client.post(
                    url + "/workouts/copy", data={"source_id": source.split("/")[-1]}
                )
            ).headers["location"]
            await client.post(
                path + "/edit", data={"role": "supplementary", "name": "Extra"}
            )
            await save(client, path, mode="count", every=1)
            return path

        same = await copy(plan)
        all_plans = await copy(other)
        chooser = (await client.get(source)).text
        assert same + "/start" in chooser and all_plans + "/start" in chooser
        assert source + "/start" in chooser
        independent = await finish(client, source)
        assert "Standalone Session" in (await client.get(independent)).text
        assert "Ready to start" in (await client.get(plan)).text
        await finish(client, regular, empty=True)
        assert "Due " not in (await client.get("/")).text
        clock.tick(1)
        partial = await finish(client, regular)
        assert "Partial" in (await client.get(partial)).text
        assert (await client.get("/")).text.count("Due 2026-03-23") == 2
        clock.tick(1)
        await finish(client, same)
        assert (await client.get("/")).text.count("Due 2026-03-23") == 1
        await save(client, all_plans, action="skip")
        assert "Due " not in (await client.get("/")).text
        await save(
            client,
            same,
            mode="count",
            every=1,
            scope="selected",
            program=other.split("/")[-1],
        )
        clock.tick(1)
        await finish(client, regular)
        assert (await client.get("/")).text.count("Due 2026-03-23") == 1
        await client.post(other + "/archive")
        await client.post(other + "/restore")
        assert (await client.get("/")).text.count("Due 2026-03-23") == 1
        await save(client, all_plans, action="reset")
        assert "Due " not in (await client.get("/")).text
        await client.post(
            all_plans + "/edit", data={"role": "regular", "name": "Travel lift"}
        )
        clock.tick(1)
        selected = await finish(client, all_plans)
        assert "Due 2026-03-23" in (await client.get("/")).text
        await save(client, same, action="tomorrow")
        await client.post(selected + "/delete", data={"intent": "delete_finished"})
        assert "Due " not in (await client.get("/")).text
        assert (await client.post(source + "/archive")).status_code == 303
        archived = await client.get(source)
        assert archived.status_code == 200
        assert "Restore Workout" in archived.text
        assert source + "/start" not in archived.text
        assert same + "/start" not in archived.text


async def test_oldest_first_manual_archive_and_no_invented_history(
    anonymous_client, login_as, user, workout_with_exercise
):
    client = anonymous_client
    with freeze_time("2026-03-23 13:00", real_asyncio=True) as clock:
        login_as(client, user.id)
        first = await optional(client, workout_with_exercise["workout"])
        source = (await client.post(first + "/save")).headers["location"]
        other = (await client.post("/programs", data={"name": "Away"})).headers[
            "location"
        ]
        second = (
            await client.post(
                other + "/workouts/copy", data={"source_id": source.split("/")[-1]}
            )
        ).headers["location"]
        await client.post(
            second + "/edit", data={"name": "Another", "role": "supplementary"}
        )
        await save(client, first, mode="days", every=3, first="2026-03-25")
        await save(client, second, mode="days", every=3)
        clock.move_to("2026-03-27")
        page = (await client.get("/")).text
        assert page.index("Due 2026-03-23") < page.index("Due 2026-03-25")
        assert page.count(first + "/start") == page.count(second + "/start") == 1
        await save(client, first, action="skip")
        await save(client, second, action="tomorrow")
        await client.post(second + "/archive")
        assert (
            await client.post(second + "/reminder", data={"action": "reset"})
        ).status_code == 409
        assert second + "/start" not in (await client.get("/")).text
        await client.post(second + "/restore")
        assert "Due 2026-03-28" in (await client.get("/")).text
        await save(client, first, mode="manual")
        assert first + "/start" in (await client.get("/")).text
        assert not re.search(
            r'href="/sessions/[a-f0-9-]+"', (await client.get("/sessions")).text
        )


async def test_same_name_reminders_credit_selected_day(
    anonymous_client, login_as, user, workout_with_exercise
):
    client = anonymous_client
    with freeze_time("2026-03-23 13:00", real_asyncio=True):
        login_as(client, user.id)
        program = workout_with_exercise["program"]
        plan = f"/programs/{program.id}"
        regular = f"{plan}/workouts/{workout_with_exercise['workout'].id}"
        source = (await client.post(regular + "/save")).headers["location"]
        paths = []
        for _ in range(2):
            path = (
                await client.post(
                    plan + "/workouts/copy", data={"source_id": source.split("/")[-1]}
                )
            ).headers["location"]
            await client.post(
                path + "/edit", data={"role": "supplementary", "name": "Extra"}
            )
            paths.append(path)
            await save(client, path, mode="days", every=3)
        page = " ".join((await client.get("/")).text.split())
        assert page.count(f'aria-label="{program.name} · Extra"') == 2
        assert page.count(f'aria-label="Start Extra in {program.name}"') == 2
        await finish(client, paths[1])
        dashboard = (await client.get("/")).text
        reminders = dashboard.split('aria-label="Supplementary reminders"')[1].split(
            "</section>"
        )[0]
        due, upcoming = reminders.split("Upcoming (")
        for section, target in zip((due, upcoming), paths, strict=True):
            assert f'href="{target}"' in section
            assert f'action="{target}/start"' in section
            assert "Extra · Day" not in section
        assert "Due 2026-03-26" in upcoming


async def test_private_visit_keeps_selected_day_across_retry(
    client, workout_with_exercise, db_session, anonymous_client, login_as
):
    workout = workout_with_exercise["workout"]
    plan = f"/programs/{workout.program_id}"
    regular = f"{plan}/workouts/{workout.id}"
    source = (await client.post(regular + "/save")).headers["location"]
    extra = (
        await client.post(
            plan + "/workouts/copy", data={"source_id": source.split("/")[-1]}
        )
    ).headers["location"]
    await client.post(
        extra + "/edit", data={"role": "supplementary", "name": "Mobility"}
    )
    await save(client, extra, mode="days", every=3)
    detail = await client.get(regular)
    assert (
        "Pair workouts" in detail.text
        and f'data-visit="{regular}/visit"' in detail.text
    )
    response = await client.post(
        regular + "/visit", data={extra.split("/")[-1]: "before"}
    )
    assert response.status_code == 303
    session = response.headers["location"]
    assert (await client.post(extra + "/start")).headers["location"] == session
    assert (await client.post(regular + "/start")).status_code == 409

    async def handoff(page):
        return re.search(
            r'action="(/visits/[^"]+/start)"', (await client.get(page)).text
        )[1]

    await client.post(session + "/abandon")
    retry = await handoff("/")
    other = User(google_id="second", email="second@example.org", name="Other")
    db_session.add(other)
    await db_session.commit()
    login_as(anonymous_client, other.id)
    assert retry not in (await anonymous_client.get("/")).text
    for target in (retry, retry.replace("/start", "/end")):
        assert (await anonymous_client.post(target)).status_code == 409
    assert (
        await anonymous_client.post(
            regular + "/visit", data={extra.split("/")[-1]: "after"}
        )
    ).status_code == 409
    second = (await client.post(retry)).headers["location"]
    assert (await client.post(retry)).headers["location"] == second
    assert second != session
    assert (await client.post(extra + "/start")).headers["location"] == second
    await client.post(second + "/finish")
    assert (await client.post(retry)).status_code == 409
    advance = await handoff(second)
    assert await handoff("/") == advance
    started = (await client.post(advance)).headers["location"]
    assert (await client.post(regular + "/start")).headers["location"] == started
    await client.post(started + "/finish")
    assert "/visits/" not in (await client.get("/")).text
    assert 'value="before" selected' in " ".join((await client.get(extra)).text.split())


async def test_visible_workout_numbers_and_roles(client, workout_with_exercise):
    plan = "/programs/" + workout_with_exercise["program"].id
    collection = plan + "/workouts"
    assert 'name="role"' in (await client.get(collection + "/new")).text
    middle = (await client.post(collection, data={"name": "Middle"})).headers[
        "location"
    ]
    assert (await client.post(middle + "/archive")).status_code == 303
    assert (await client.post(collection, data={"name": "Next"})).status_code == 303
    extra = (
        await client.post(
            collection, data={"name": "Mobility", "role": "supplementary"}
        )
    ).headers["location"]
    assert "Supplementary Workout" in (await client.get(extra)).text

    async def numbers():
        html = (await client.get(plan)).text
        return re.findall(r"data-workout-number[^>]*\s*>\s*(\d+)", html)

    assert await numbers() == ["01", "02"]
    assert (await client.post(middle + "/restore")).status_code == 303
    assert await numbers() == ["01", "02", "03"]
    assert (
        await client.post(collection, data={"name": "Bad", "role": "other"})
    ).status_code == 422


async def test_program_week_marks_only_logged_scheduled_workouts(
    anonymous_client, login_as, user, workout_with_exercise
):
    client = anonymous_client
    with freeze_time("2026-03-23 13:00", real_asyncio=True):
        login_as(client, user.id)
        workout = workout_with_exercise["workout"]
        program = f"/programs/{workout.program_id}"
        path = f"{program}/workouts/{workout.id}"
        scheduled = await client.post(
            program + "/schedule", data={"Monday": workout.id, "Tuesday": workout.id}
        )
        assert scheduled.status_code == 303
        await finish(client, path, empty=True)
        assert "Monday, completed" not in (await client.get(program)).text
        session = await finish(client, path)
        detail = (await client.get(program)).text
        assert "Monday, completed" in detail
        assert "Tuesday, completed" not in detail
        other = await client.post(program + "/workouts", data={"name": "Other day"})
        other_id = other.headers["location"].rsplit("/", 1)[-1]
        await client.post(program + "/schedule", data={"Monday": other_id})
        assert "Monday, completed" not in (await client.get(program)).text
        await client.post(program + "/schedule", data={"Monday": workout.id})
        assert "Monday, completed" in (await client.get(program)).text
        await client.post(session + "/delete", data={"intent": "delete_finished"})
        assert "Monday, completed" not in (await client.get(program)).text


async def test_remove_to_library(client, workout_with_exercise, db_session):
    workout = workout_with_exercise["workout"]
    program = workout_with_exercise["program"]
    plan = "/programs/" + program.id
    path = plan + "/workouts/" + workout.id
    library = "/workouts/" + workout.id
    program.schedule = {"mon": workout.id}
    await db_session.commit()
    assert "Remove from Program" in (await client.get(path)).text
    session = (await client.post(path + "/start")).headers["location"]
    assert (await client.post(path + "/remove")).status_code == 409
    await log_first_set(client, session)
    assert (await client.post(session + "/finish")).status_code == 303
    assert (await client.post(path + "/remove")).status_code == 303
    assert (await client.get(path)).status_code == 404
    assert "Regression Exercise" in (await client.get(library)).text
    assert "Regression Workout" in (await client.get(session)).text
    progress = await client.get("/progress/programs", params={"program_id": program.id})
    assert "1 session. View sessions" in progress.text
    workout_id = workout.id
    await db_session.refresh(program)
    assert not program.schedule
    assert (
        "Regression Workout" not in (await client.get(plan + "/workouts/archived")).text
    )
    copy = await client.post(
        plan + "/workouts/copy", data={"source_id": workout_id, "role": "supplementary"}
    )
    assert "Supplementary Workout" in (await client.get(copy.headers["location"])).text


async def test_remove_scheduled_supplementary(
    client, workout_with_exercise, db_session
):
    workout = workout_with_exercise["workout"]
    path = await optional(client, workout)
    await save(client, path, mode="days", every=3)
    await db_session.refresh(workout)
    assert workout.reminder
    assert (await client.post(path + "/remove")).status_code == 303
    await db_session.refresh(workout)
    assert workout.reminder is None
    assert workout.role is None
    assert not workout.is_archived
