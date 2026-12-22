import asyncio
import re
from datetime import timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.models import (
    Exercise,
    Program,
    ProgramRun,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseMuscle, MuscleGroup, MuscleRole
from app.dependencies import get_db
from tests.html_helpers import compact_html, selection_id


def start_path(program, workout):
    return f"/programs/{program.id}/workouts/{workout.id}/start"


@pytest.mark.asyncio
async def test_new_session_belongs_to_a_provisional_program_run(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    response = await client.post(start_path(item["program"], item["workout"]))

    assert response.status_code == 303
    session = await db_session.get(
        WorkoutSession, response.headers["location"].split("/")[-1]
    )
    run = await db_session.get(ProgramRun, session.program_run_id)
    assert run.program_id == item["program"].id
    assert run.started_on is None
    assert run.provisional_started_at == session.started_at


@pytest.mark.asyncio
async def test_abandoning_first_attempt_resets_provisional_start(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    started = await client.post(start_path(item["program"], item["workout"]))
    session_id = started.headers["location"].split("/")[-1]
    session = await db_session.get(WorkoutSession, session_id)
    run = await db_session.get(ProgramRun, session.program_run_id)
    assert run.provisional_started_at == session.started_at

    assert (await client.post(f"/sessions/{session_id}/abandon")).status_code == 303
    await db_session.refresh(run)
    assert run.started_on is None
    assert run.provisional_started_at is None


@pytest.mark.asyncio
async def test_finish_retry_and_last_session_deletion_retain_established_run_date(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    start = start_path(item["program"], item["workout"])
    first_url = (await client.post(start)).headers["location"]
    first = await db_session.get(WorkoutSession, first_url.split("/")[-1])
    run = await db_session.get(ProgramRun, first.program_run_id)
    # Simulate a week between attempts even on databases with second precision.
    first.started_at -= timedelta(days=7)
    run.provisional_started_at = first.started_at
    await db_session.commit()
    assert (await client.post(f"{first_url}/abandon")).status_code == 303
    detail = await client.get(f"/programs/{item['program'].id}")
    assert "Ready to start" in compact_html(detail.text)

    started = await client.post(start)
    session_url = started.headers["location"]
    session = await db_session.get(WorkoutSession, session_url.split("/")[-1])
    assert session.program_run_id == run.id
    began_at = session.started_at
    await db_session.refresh(run)
    assert run.provisional_started_at == began_at

    assert (
        await client.post(f"{session_url}/finish", data={"notes": "kept"})
    ).status_code == 303
    await db_session.refresh(run)
    assert run.started_on == began_at
    assert run.provisional_started_at is None
    assert (
        await client.post(f"{session_url}/finish", data={"notes": "retry"})
    ).status_code == 303
    assert (
        await client.post(f"{session_url}/delete", data={"intent": "delete_finished"})
    ).status_code == 303
    await db_session.refresh(run)
    assert run.started_on == began_at
    progress = await client.get(
        f"/progress/programs?program_id={item['program'].id}&run_id={run.id}"
    )
    local_start = began_at.replace(tzinfo=ZoneInfo("UTC")).astimezone(
        ZoneInfo("Europe/Helsinki")
    )
    assert f"Run 1 · {local_start:%b %-d, %Y}" in compact_html(progress.text)


@pytest.mark.asyncio
async def test_later_abandonment_preserves_established_start_date(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    first = await client.post(start_path(item["program"], item["workout"]))
    first_url = first.headers["location"]
    first_session = await db_session.get(WorkoutSession, first_url.split("/")[-1])
    run = await db_session.get(ProgramRun, first_session.program_run_id)
    established_start = first_session.started_at
    assert (await client.post(f"{first_url}/finish")).status_code == 303

    deleted = await client.post(
        f"{first_url}/delete", data={"intent": "delete_finished"}
    )
    assert deleted.status_code == 303

    second = await client.post(start_path(item["program"], item["workout"]))
    second_url = second.headers["location"]
    assert (await client.post(f"{second_url}/abandon")).status_code == 303
    await db_session.refresh(run)
    assert run.started_on == established_start
    assert run.provisional_started_at is None


@pytest.mark.asyncio
async def test_starting_same_workout_resumes_active_session(
    client, workout_with_exercise
):
    path = start_path(
        workout_with_exercise["program"], workout_with_exercise["workout"]
    )
    started = await client.post(path)
    resumed = await client.post(path)

    assert started.status_code == resumed.status_code == 303
    assert started.headers["location"] == resumed.headers["location"]


@pytest.mark.asyncio
async def test_starting_another_workout_offers_to_resume_across_programs(
    client, db_session, user, workout_with_exercise
):
    first = workout_with_exercise
    program, workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Second Workout"
    )
    started = await client.post(start_path(first["program"], first["workout"]))
    blocked = await client.post(start_path(program, workout))

    assert blocked.status_code == 409
    assert "Regression Workout" in blocked.text
    assert f'href="{started.headers["location"]}"' in blocked.text
    assert "Resume" in blocked.text


async def add_workout(db, user_id, exercise_id, name):
    program = Program(user_id=user_id, name=f"{name} Program")
    db.add(program)
    await db.flush()
    workout = Workout(program_id=program.id, name=name, day_number=1)
    db.add(workout)
    await db.flush()
    db.add(
        WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise_id,
            position=1,
            sets=1,
            reps=8,
        )
    )
    await db.commit()
    return program, workout


@pytest.mark.asyncio
async def test_existing_active_sessions_can_each_be_resolved(
    client, db_session, user, workout_with_exercise
):
    first = workout_with_exercise
    second_program, second_workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Second Workout"
    )
    third_program, third_workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Third Workout"
    )
    first_session = WorkoutSession(user_id=user.id, workout_id=first["workout"].id)
    second_session = WorkoutSession(user_id=user.id, workout_id=second_workout.id)
    db_session.add_all([first_session, second_session])
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=first_session.id,
            workout_exercise_id=first["workout_exercise"].id,
            set_number=1,
            weight_kg=42.5,
            reps_completed=8,
            completed=True,
        )
    )
    await db_session.commit()

    first_location = f"/sessions/{first_session.id}"
    second_location = f"/sessions/{second_session.id}"
    third_start = start_path(third_program, third_workout)
    assert (await client.post(start_path(first["program"], first["workout"]))).headers[
        "location"
    ] == first_location
    assert (await client.post(start_path(second_program, second_workout))).headers[
        "location"
    ] == second_location

    blocked = await client.post(third_start)
    assert blocked.status_code == 409
    assert f'href="{first_location}"' in blocked.text
    assert f'href="{second_location}"' in blocked.text

    assert (await client.post(f"{first_location}/finish")).status_code == 303
    assert (await client.post(third_start)).status_code == 409

    assert (
        await client.post(
            f"{second_location}/delete", data={"intent": "delete_finished"}
        )
    ).status_code == 409
    assert (await client.post(f"{second_location}/abandon")).status_code == 303
    assert (await client.get(second_location)).status_code == 404
    assert (await client.post(third_start)).status_code == 303
    await db_session.refresh(first_session)
    finished = await client.get(first_location)
    assert finished.status_code == 200
    assert "42.5" in finished.text


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


def concurrent_requests(db_session):
    sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)
    requests_ready = asyncio.Barrier(2)

    async def concurrent_db():
        async with sessions() as session, session.begin():
            await session.connection()
            await asyncio.wait_for(requests_ready.wait(), timeout=5)
            yield session

    return concurrent_db


@pytest.mark.asyncio
async def test_simultaneous_choices_create_work_once(
    app, client, db_session, monkeypatch, workout_with_exercise
):
    item = workout_with_exercise
    other = WorkoutExercise(
        workout_id=item["workout"].id,
        exercise_id=item["exercise"].id,
        position=1,
        option_index=1,
        sets=3,
        reps=12,
    )
    db_session.add(other)
    await db_session.commit()
    started = await client.post(start_path(item["program"], item["workout"]))
    url = started.headers["location"]
    first = item["workout_exercise"]
    with monkeypatch.context() as patch:
        patch.setitem(app.dependency_overrides, get_db, concurrent_requests(db_session))
        responses = await asyncio.gather(
            client.post(f"{url}/choose", data={"option_id": first.id}),
            client.post(f"{url}/choose", data={"option_id": other.id}),
        )
    assert sorted(response.status_code for response in responses) == [303, 409]
    active = await client.get(url)
    assert active.text.count("data-set-url=") == (
        2 if responses[0].status_code == 303 else 3
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("library", [False, True])
async def test_simultaneous_starts_create_at_most_one_active_session(
    library, app, client, db_session, monkeypatch, user, workout_with_exercise
):
    first = workout_with_exercise
    second_program, second_workout = await add_workout(
        db_session, user.id, first["exercise"].id, "Second Workout"
    )
    second_start = start_path(second_program, second_workout)
    if library:
        saved = await client.post(second_start.removesuffix("/start") + "/save")
        second_start = saved.headers["location"] + "/start"
    concurrent_db = concurrent_requests(db_session)
    with monkeypatch.context() as patch:
        patch.setitem(app.dependency_overrides, get_db, concurrent_db)
        first_response, second_response = await asyncio.gather(
            client.post(start_path(first["program"], first["workout"])),
            client.post(second_start),
        )

    responses = sorted((first_response, second_response), key=lambda r: r.status_code)
    started, blocked = responses
    assert started.status_code == 303
    assert blocked.status_code == 409
    assert f'href="{started.headers["location"]}"' in blocked.text
    history = await client.get("/sessions")
    assert history.text.count("In Progress") == 1


@pytest.mark.asyncio
async def test_choose_from_original_options_after_start_and_finish_without_choosing(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    path = start_path(item["program"], item["workout"])
    first = item["workout_exercise"]
    other = WorkoutExercise(
        workout_id=item["workout"].id,
        exercise_id=item["exercise"].id,
        position=1,
        option_index=1,
        sets=3,
        reps=12,
        notes="Slow tempo",
    )
    db_session.add(other)
    await db_session.commit()

    started = await client.post(path)
    assert started.status_code == 303
    url = started.headers["location"]
    assert "data-set-url=" not in (await client.get(url)).text
    other.reps = 15
    await db_session.commit()
    remove = f"{path.removesuffix('/start')}/exercises/{other.id}/delete"
    assert (await client.post(remove)).status_code == 303
    await db_session.refresh(other)
    assert other.is_archived
    assert (await client.post(path)).headers["location"] == url
    pending = await client.get(url)
    assert f'value="{other.id}"' in pending.text

    async def choose(option_id):
        return await client.post(f"{url}/choose", data={"option_id": option_id})

    async def switch(previous, option, page):
        return await client.post(
            f"{url}/choose",
            data={
                "previous_id": previous.id,
                "option_id": option.id,
                "selection_id": selection_id(page, previous.id),
            },
        )

    assert (await choose("unknown")).status_code == 409
    assert (await choose(other.id)).status_code == 303
    assert (await choose(first.id)).status_code == 409
    assert (await choose(other.id)).status_code == 409
    initial = (await client.get(url)).text
    stale = re.search(r'data-set-url="([^"]+)"', initial)[1]
    assert (await switch(other, first, initial)).status_code == 303
    assert (await switch(other, first, initial)).status_code == 409
    assert (await switch(first, other, (await client.get(url)).text)).status_code == 303
    assert (await switch(other, first, initial)).status_code == 409
    assert (await client.post(f"{stale}/log")).status_code == 404
    active = await client.get(url)
    assert item["exercise"].name in active.text
    assert "Slow tempo" in active.text
    assert f'id="exercise-{other.id}"' in active.text
    assert f'id="exercise-{first.id}"' not in active.text
    set_urls = re.findall(r'data-set-url="([^"]+)"', active.text)
    assert len(set_urls) == 3
    logged = await client.post(
        f"{set_urls[0]}/log", data={"reps_completed": 10, "notes": "Chosen effort"}
    )
    assert logged.status_code == 200
    assert (await switch(other, first, active.text)).status_code == 409
    assert (await client.post(f"{url}/finish")).status_code == 303
    history = await client.get(url)
    assert item["exercise"].name in history.text
    assert "Chosen effort" in history.text
    assert "3 × 12" in compact_html(history.text)
    assert "2 × 8" not in compact_html(history.text)

    other.is_archived = False
    await db_session.commit()
    later = await client.post(path)
    later_url = later.headers["location"]
    assert (await client.post(f"{later_url}/finish")).status_code == 303
    assert (
        await client.post(f"{later_url}/choose", data={"option_id": first.id})
    ).status_code == 409
    finished = await client.get(later_url)
    assert "Regression Exercise" not in finished.text
    assert "Skipped" not in finished.text
    assert "3 × 12" in compact_html((await client.get(url)).text)


@pytest.mark.asyncio
async def test_legacy_session_never_suggests_current_plan_reps(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    started = await client.post(start_path(item["program"], item["workout"]))
    url = started.headers["location"]
    session = await db_session.get(WorkoutSession, url.split("/")[-1])
    session.prescription = None
    item["workout_exercise"].reps = 17
    await db_session.commit()
    page = await client.get(url)
    assert 'data-suggestion="17"' not in page.text
    assert "prescribed" not in page.text
    plan = start_path(item["program"], item["workout"]).removesuffix("/start")
    row = item["workout_exercise"]
    assert (await client.post(f"{plan}/exercises/{row.id}/delete")).status_code == 303
    assert (await client.post(f"{url}/finish")).status_code == 303
    await db_session.refresh(session)
    assert session.prescription is None
    history = await client.get(url)
    assert item["exercise"].name in history.text
    assert "Target ·" not in history.text


@pytest.mark.asyncio
async def test_single_performance_does_not_choose_for_a_new_group(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    path = start_path(item["program"], item["workout"])
    url = (await client.post(path)).headers["location"]
    set_url = re.search(r'data-set-url="([^"]+)"', (await client.get(url)).text)[1]
    assert (
        await client.post(f"{set_url}/log", data={"weight_kg": 12})
    ).status_code == 200
    assert (await client.post(f"{url}/finish")).status_code == 303
    row = item["workout_exercise"]
    db_session.add(
        WorkoutExercise(
            workout_id=row.workout_id,
            exercise_id=row.exercise_id,
            position=1,
            option_index=1,
            sets=2,
            reps=8,
        )
    )
    await db_session.commit()
    later = (await client.post(path)).headers["location"]
    page = (await client.get(later)).text
    assert "data-pending-choice" in page
    assert "data-set-url=" not in page


@pytest.mark.asyncio
@pytest.mark.parametrize("reset", ["remove", "replace"])
async def test_remembered_occurrence_survives_moves_skips_and_abandonment_until_reset(
    client, db_session, workout_with_exercise, reset
):
    item = workout_with_exercise
    path = start_path(item["program"], item["workout"])
    plan = path.removesuffix("/start")
    first = item["workout_exercise"]

    def repeat(position, index):
        return WorkoutExercise(
            workout_id=first.workout_id,
            exercise_id=first.exercise_id,
            position=position,
            option_index=index,
            sets=1,
            reps=9,
        )

    latest, spare, same, other = repeat(1, 1), repeat(1, 2), repeat(2, 0), repeat(2, 1)
    db_session.add_all([latest, spare, same, other])
    await db_session.commit()

    async def start():
        url = (await client.post(path)).headers["location"]
        return url, (await client.get(url)).text

    async def attempt(option, previous=None, *, log=True, abandon=False):
        url, page = await start()
        data = {"option_id": option.id}
        if previous:
            assert f'id="exercise-{previous.id}"' in page
            assert (
                page.count("data-switch-choice") == 1
                and page.count("data-pending-choice") == 1
            )
            data["previous_id"] = previous.id
            data["selection_id"] = selection_id(page, previous.id)
        assert (await client.post(f"{url}/choose", data=data)).status_code == 303
        if log:
            set_url = re.search(
                r'data-set-url="([^"]+)"', (await client.get(url)).text
            )[1]
            assert (
                await client.post(f"{set_url}/log", data={"weight_kg": 12})
            ).status_code == 200
        action = "abandon" if abandon else "finish"
        assert (await client.post(f"{url}/{action}")).status_code == 303

    await attempt(first)
    await attempt(latest, first)
    await attempt(spare, latest, log=False)
    await attempt(first, latest, abandon=True)
    option_url = f"{plan}/exercises/{latest.id}"
    assert (await client.post(f"{option_url}/move/down")).status_code == 303
    edit = {
        "exercise_id": first.exercise_id,
        "edit_id": latest.id,
        "sets": 4,
        "reps": 13,
    }
    assert (await client.post(f"{plan}/exercises", data=edit)).status_code == 303
    url, page = await start()
    assert re.findall(r'data-exercise-id="([^"]+)"', page) == [same.id, latest.id]
    assert page.count("data-set-url=") == 4
    assert (await client.post(f"{url}/abandon")).status_code == 303
    if reset == "remove":
        assert (await client.post(f"{option_url}/delete")).status_code == 303
    else:
        exercise = item["exercise"]
        replacement = Exercise(
            name="Replacement", category=exercise.category, equipment=exercise.equipment
        )
        db_session.add(replacement)
        await db_session.commit()
        edit["exercise_id"] = replacement.id
        assert (await client.post(f"{plan}/exercises", data=edit)).status_code == 303
    _, page = await start()
    assert page.count("data-pending-choice") == 2
    assert "data-set-url=" not in page


async def test_setup_defaults_resume_switch_and_remember_only_compatible_work(
    client, db_session, workout_with_exercise
):
    item = workout_with_exercise
    path = start_path(item["program"], item["workout"])
    settings = f"/programs/{item['program'].id}/setup"
    first = item["workout_exercise"]
    options = [
        WorkoutExercise(
            workout_id=first.workout_id,
            exercise=Exercise(
                name=name,
                category=item["exercise"].category,
                equipment=Equipment.DUMBBELL,
                requirements=items,
                muscles=[
                    ExerciseMuscle(
                        muscle=MuscleGroup.BICEPS
                        if name == "Curl"
                        else MuscleGroup.CHEST,
                        role=MuscleRole.PRIMARY,
                    )
                ],
            ),
            position=1,
            option_index=index,
            sets=1,
            reps=9,
        )
        for index, (name, items) in enumerate(
            [
                ("Unknown", None),
                ("Press", ["dumbbell", "bench"]),
                ("Curl", ["dumbbell"]),
            ],
            1,
        )
    ]
    db_session.add_all(options)
    await db_session.commit()
    unknown, press, curl = options
    await client.post(settings, data={"setup": "barbell"})
    manual = (await client.post(path)).headers["location"]
    assert "data-pending-choice" in (await client.get(manual)).text
    await client.post(manual + "/abandon")
    item["exercise"].requirements = ["barbell", "plates"]
    await db_session.commit()

    async def start(expected):
        url = (await client.post(path)).headers["location"]
        page = (await client.get(url)).text
        assert re.findall(r'data-exercise-id="([^"]+)"', page) == [expected.id]
        return url, page

    async def dumbbell_preview():
        html = compact_html((await client.get(settings.removesuffix("/setup"))).text)
        return html.split('data-setup="dumbbell"')[1].split('data-setup="bodyweight"')[
            0
        ]

    await client.post(settings, data={"setup": "dumbbell"})
    assert "<b>Press</b>" in await dumbbell_preview()
    detail = path.removesuffix("/start")
    preview = compact_html((await client.get(detail)).text)
    assert 'href="/static/anatomy.svg#chest" style="fill: #ef4444"' in preview
    assert 'href="/static/anatomy.svg#biceps" style="fill: #ffffff"' in preview
    url, page = await start(press)
    assert unknown.id in page and first.id in page
    assert (
        await client.post(
            url + "/choose",
            data={
                "option_id": curl.id,
                "previous_id": press.id,
                "selection_id": selection_id(page, press.id),
            },
        )
    ).status_code == 303
    _, page = await start(curl)
    set_url = re.search(r'data-set-url="([^"]+)"', page)[1]
    await client.post(set_url + "/log", data={"weight_kg": 12})
    await client.post(settings, data={"setup": "barbell"})
    assert (await start(curl))[0] == url
    await client.post(url + "/finish")
    url, page = await start(first)
    assert 'placeholder="12"' not in page
    await client.post(url + "/finish")
    history = await client.get(url)
    assert history.status_code == 200
    assert "Regression Exercise" not in history.text and "Skipped" not in history.text
    await client.post(settings, data={"setup": "dumbbell"})
    assert "<b>Curl</b>" in await dumbbell_preview()
    preview = compact_html((await client.get(detail)).text)
    assert 'href="/static/anatomy.svg#chest" style="fill: #ffffff"' in preview
    assert 'href="/static/anatomy.svg#biceps" style="fill: #ef4444"' in preview
    _, page = await start(curl)
    assert 'placeholder="12"' in page
