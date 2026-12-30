from datetime import datetime

import pytest
from freezegun import freeze_time
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.models import (
    CommunityProgram,
    Program,
    ProgramRun,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)


async def test_workout_archive_keeps_finished_session_readable(
    client, db_session, user, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    workout_path = f"/programs/{program.id}/workouts/{workout.id}"
    session = WorkoutSession(
        user_id=user.id, workout_id=workout.id, finished_at=datetime(2026, 12, 8)
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=workout_with_exercise["workout_exercise"].id,
            set_number=1,
            weight_kg=42.5,
            reps_completed=8,
            completed=True,
        )
    )
    await db_session.commit()
    session_path = f"/sessions/{session.id}"

    assert (await client.post(f"{workout_path}/archive")).status_code == 303
    planning = await client.get(f"/programs/{program.id}")
    assert workout.name not in planning.text
    assert f'action="{workout_path}/start"' not in (await client.get("/")).text
    assert (await client.post(f"{workout_path}/start")).status_code == 409

    history = await client.get(session_path)
    assert history.status_code == 200
    assert workout.name in history.text
    assert "42.5" in history.text
    assert (
        await client.post(f"{session_path}/delete", data={"intent": "delete_finished"})
    ).status_code == 303
    assert (await client.get(session_path)).status_code == 404


def breadcrumb(page):
    assert page.status_code == 200
    nav = page.text.split('aria-label="Breadcrumb"', 1)[1].split("</nav>", 1)[0]
    return " ".join(nav.split(">", 1)[1].split()).replace(" >", ">")


@pytest.mark.parametrize("view", ["mine", "archived"])
async def test_program_detail_breadcrumb(client, workout_with_exercise, view):
    program = workout_with_exercise["program"]
    path = f"/programs/{program.id}"
    if view == "archived":
        assert (await client.post(f"{path}/archive")).status_code == 303

    collection = (
        '/ <a href="/programs">Library</a> / '
        f'<a href="/programs/{view}">Programs</a> / '
    )
    assert breadcrumb(await client.get(path)) == (
        f'{collection}<span class="breadcrumb-active" aria-current="page">{program.name}</span>'
    )
    workout = workout_with_exercise["workout"]
    detail = await client.get(f"{path}/workouts/{workout.id}")
    assert breadcrumb(detail) == (
        f'{collection}<a href="{path}">{program.name}</a> / '
        f'<span class="breadcrumb-active" aria-current="page">{workout.name}</span>'
    )


async def test_library_workout_breadcrumb(client):
    created = await client.post("/workouts", data={"name": "Balance"})
    assert created.status_code == 303
    path = created.headers["location"]
    assert breadcrumb(await client.get(path)) == (
        '/ <a href="/programs">Library</a> / <a href="/workouts">Workouts</a> / '
        '<span class="breadcrumb-active" aria-current="page">Balance</span>'
    )


async def test_program_restore_keeps_independent_workout_archive(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    independent = Workout(program_id=program.id, name="Independent Workout")
    db_session.add(independent)
    await db_session.flush()
    db_session.add(
        WorkoutExercise(
            workout_id=independent.id,
            exercise_id=workout_with_exercise["exercise"].id,
            position=1,
            sets=1,
            reps=8,
        )
    )
    await db_session.commit()
    program_path = f"/programs/{program.id}"
    workout_path = f"{program_path}/workouts/{workout.id}"
    independent_path = f"{program_path}/workouts/{independent.id}"

    assert (await client.post(f"{independent_path}/archive")).status_code == 303
    started = await client.post(f"{workout_path}/start")
    session_path = started.headers["location"]
    assert (await client.post(f"{program_path}/archive")).status_code == 409
    assert program.name in (await client.get("/programs")).text
    assert (await client.post(f"{session_path}/finish")).status_code == 303
    assert (await client.post(f"{program_path}/archive")).status_code == 303
    assert program.name not in (await client.get("/programs")).text
    assert program.name not in (await client.get("/")).text
    assert program.name in (await client.get("/programs/archived")).text
    assert (await client.post(f"{workout_path}/start")).status_code == 409

    assert (await client.post(f"{program_path}/restore")).status_code == 303
    active = await client.get(program_path)
    assert workout.name in active.text
    assert independent.name not in active.text
    legacy = await client.get(f"{program_path}?archived_workouts=true")
    assert legacy.status_code == 308
    assert legacy.headers["location"] == f"{program_path}/workouts/archived"
    archives = await client.get(f"{program_path}/workouts/archived")
    assert independent.name in archives.text
    trail = breadcrumb(await client.get(independent_path))
    assert 'href="/programs/mine">Programs</a>' in trail
    assert f'href="{program_path}/workouts/archived"' in trail
    assert f'action="{workout_path}/start"' in (await client.get("/")).text
    assert (await client.post(f"{independent_path}/start")).status_code == 409
    assert (await client.post(f"{independent_path}/restore")).status_code == 303
    assert independent.name in (await client.get(program_path)).text
    assert (await client.post(f"{independent_path}/start")).status_code == 303


async def test_preview_restore_requires_a_personal_copy_of_the_visible_listing(
    client, db_session, user, login_as
):
    author = User(google_id="author", email="author@example.test")
    other = User(google_id="other", email="other@example.test")
    db_session.add_all([author, other])
    await db_session.flush()

    def publication():
        return CommunityProgram(
            author_id=author.id,
            display_name="Coach",
            name="Daily plan",
            description="",
            goals=["strength"],
            experience="beginner",
            weekly_frequency=[3, 3],
            snapshot={
                "name": "Daily plan",
                "description": "",
                "duration_weeks": None,
                "workouts": [],
            },
        )

    listing, second = publication(), publication()
    db_session.add_all([listing, second])
    await db_session.commit()
    preview = f"/discover/programs/{listing.id}"

    async def archive_copy(owner, source):
        client.cookies.clear()
        login_as(client, owner.id)
        copy = (await client.post(f"/discover/programs/{source.id}/follow")).headers[
            "location"
        ]
        assert (await client.post(f"{copy}/archive")).status_code == 303
        return copy

    theirs = await archive_copy(other, listing)
    unrelated = await archive_copy(user, second)
    mine = await archive_copy(user, listing)
    choices = (await client.get(preview)).text
    assert mine in choices
    form = {"listing_id": listing.id}
    for invalid in (theirs, unrelated):
        assert invalid not in choices
        assert (await client.post(f"{invalid}/restore", data=form)).status_code == 404

    listing.withdrawn = True
    await db_session.commit()
    assert (await client.get(preview)).status_code == 404
    assert (await client.post(f"{preview}/follow")).status_code == 404
    assert (await client.post(f"{mine}/restore", data=form)).status_code == 404
    past = (await client.get("/programs/archived")).text
    assert mine in past and unrelated in past
    assert (await client.post(f"{mine}/restore")).status_code == 303


async def test_created_program_can_stop_following_without_archiving(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    program_path = f"/programs/{program.id}"
    start_workout = f"{program_path}/workouts/{workout.id}/start"
    stop_following = f"{program_path}/following/stop"
    follow_again = f"{program_path}/following/start"

    started = await client.post(start_workout)
    assert started.status_code == 303
    session_path = started.headers["location"]
    assert (await client.post(stop_following)).status_code == 409
    assert (await client.post(f"{session_path}/finish")).status_code == 303
    for _ in range(2):
        assert (await client.post(stop_following)).status_code == 303

    assert program.name not in (await client.get("/programs")).text
    assert program.name not in (await client.get("/programs/archived")).text
    created = await client.get("/programs/mine")
    assert program.name in created.text
    assert "Unpublished" in created.text
    assert (await client.get(session_path)).status_code == 200
    assert (await client.post(start_workout)).status_code == 409
    assert (
        await client.post(f"{program_path}/workouts", data={"name": "Still editable"})
    ).status_code == 303

    for _ in range(2):
        assert (await client.post(follow_again)).status_code == 303
    assert program.name in (await client.get("/programs")).text
    runs = list(
        await db_session.scalars(
            select(ProgramRun).where(ProgramRun.program_id == program.id)
        )
    )
    assert sorted(run.is_closed for run in runs) == [False, True]


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.mark.parametrize(
    "setting,first,scheduled_day,rest_days,return_date",
    [
        ("rest", "archive", "Tuesday", 1, "Wednesday, 16 Dec 2026"),
        ("rest", "edit", "Tuesday", 2, "Thursday, 17 Dec 2026"),
        ("schedule", "archive", "Tuesday", 1, "Wednesday, 16 Dec 2026"),
        ("schedule", "edit", "Monday", 1, "Wednesday, 16 Dec 2026"),
    ],
)
async def test_restore_keeps_settings_saved_before_archive(
    client,
    db_session,
    workout_with_exercise,
    race_posts,
    login_as,
    setting,
    first,
    scheduled_day,
    rest_days,
    return_date,
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    program.schedule = {"Tuesday": workout.id}
    program.rest_days = 1
    await db_session.commit()
    url = f"/programs/{program.id}"
    edit = f"{url}/{setting}"
    archive = f"{url}/archive"
    data = {"Monday": workout.id} if setting == "schedule" else {"rest_days": "2"}

    if first == "archive":
        archived, edited = await race_posts(archive, edit, second_data=data)
        assert edited.status_code == 404
    else:
        edited, archived = await race_posts(edit, archive, first_data=data)
        assert edited.status_code == 303
    assert archived.status_code == 303

    invalid = {"Monday": "missing"} if setting == "schedule" else {"rest_days": "-1"}
    assert (await client.post(edit, data=invalid)).status_code == 404

    with freeze_time("2026-12-14 10:00", real_asyncio=True):
        client.cookies.clear()
        login_as(client, program.user_id)
        assert (await client.post(f"{url}/restore")).status_code == 303
        detail = (await client.get(url)).text
        assert f"{rest_days} rest day" in detail
        weekday = detail.split(f'name="{scheduled_day}"')[1].split("</select>")[0]
        assert f'value="{workout.id}" selected' in " ".join(weekday.split())

        started = await client.post(f"{url}/workouts/{workout.id}/start")
        session = started.headers["location"]
        assert (await client.post(f"{session}/finish")).status_code == 303
        dashboard = (await client.get("/")).text
        assert ("Today’s workout" in dashboard) == (scheduled_day == "Monday")
        assert return_date in dashboard


@pytest.mark.parametrize("plan", ["program", "workout"])
async def test_archive_conflict_and_failed_commit_keep_run_open(
    client, workout_with_exercise, request_database, fail_commit, lose_redirect, plan
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    url = f"/programs/{program.id}"
    day = f"{url}/workouts/{workout.id}"
    archive = f"{url if plan == 'program' else day}/archive"
    active = (await client.post(f"{day}/start")).headers["location"]

    async def check_state(archived):
        async with request_database() as reader:
            saved = await reader.get(Program, program.id)
            saved_day = await reader.get(Workout, workout.id)
            [run] = await reader.scalars(select(ProgramRun))
            assert saved.is_archived == (archived and plan == "program")
            assert saved_day.is_archived == (archived and plan == "workout")
            assert run.is_closed == saved.is_archived

    conflict = await client.post(archive)
    assert conflict.status_code == 409 and "Finish or abandon" in conflict.text
    await check_state(False)
    assert (await client.post(f"{active}/finish")).status_code == 303
    with fail_commit():
        await client.post(archive)
    await check_state(False)
    await lose_redirect(client, "POST", archive)
    await check_state(True)
    assert (await client.post(archive)).status_code == 303
    assert workout.name in (await client.get(active)).text


@pytest.mark.parametrize("plan", ["program", "workout"])
@pytest.mark.parametrize("first_operation", ["start", "archive"])
async def test_start_and_archive_respect_commit_order(
    client, db_session, workout_with_exercise, race_posts, plan, first_operation
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    program_path = f"/programs/{program.id}"
    workout_path = f"{program_path}/workouts/{workout.id}"
    plan_path = program_path if plan == "program" else workout_path
    start_url = f"{workout_path}/start"
    archive_url = f"{plan_path}/archive"
    sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)

    if first_operation == "start":
        started, archived = await race_posts(start_url, archive_url)
        assert started.status_code == 303
        assert archived.status_code == 409
        assert "Finish or abandon" in archived.text
        active_path = started.headers["location"]
        async with sessions() as verification:
            assert not (await verification.get(Program, program.id)).is_archived
            assert not (await verification.get(Workout, workout.id)).is_archived
        assert (await client.post(f"{active_path}/finish")).status_code == 303
        assert (await client.post(archive_url)).status_code == 303
        history = await client.get(active_path)
        assert history.status_code == 200
        assert workout.name in history.text
        assert (await client.post(start_url)).status_code == 409
    else:
        archived, started = await race_posts(archive_url, start_url)
        assert archived.status_code == 303
        assert started.status_code == 409
        assert "This workout is archived" in started.text
        async with sessions() as verification:
            if plan == "program":
                assert (await verification.get(Program, program.id)).is_archived
            else:
                assert (await verification.get(Workout, workout.id)).is_archived
            assert (
                await verification.scalar(
                    select(WorkoutSession.id).where(
                        WorkoutSession.workout_id == workout.id
                    )
                )
                is None
            )


async def test_saved_workout_restores_equipment_and_refuses_foreign_copy(
    client, db_session, workout_with_exercise, login_as
):
    exercise = workout_with_exercise["exercise"]
    exercise.requirements = ["barbell", "plates", "rack"]
    await db_session.commit()
    item = workout_with_exercise["workout"]
    original = f"/programs/{item.program_id}/workouts/{item.id}"
    source = (await client.post(original + "/save")).headers["location"]
    await client.post(source + "/archive")
    exercise.requirements = ["barbell", "plates"]
    await db_session.commit()
    await client.post(source + "/restore")
    assert "Barbell, Plates, Rack" in (await client.get(source)).text
    copy_form = {"source_id": source.split("/")[-1]}
    placement = (
        await client.post(f"/programs/{item.program_id}/workouts/copy", data=copy_form)
    ).headers["location"]
    assert "Barbell, Plates, Rack" in (await client.get(placement)).text
    other = User(google_id="visitor", email="visitor@test.com")
    db_session.add(other)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, other.id)
    program = (await client.post("/programs", data={"name": "Mine"})).headers[
        "location"
    ]
    assert (
        await client.post(program + "/workouts/copy", data=copy_form)
    ).status_code == 404
    assert (await client.post(original + "/save")).status_code == 404
    assert (await client.get(placement + "/review")).status_code == 404
    assert (await client.post(placement + "/adopt")).status_code == 404
