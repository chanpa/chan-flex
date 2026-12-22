import re
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.db.models import OfficialProgram, Program, ProgramRun


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


async def test_open_ended_completion_survives_closing_and_retries(
    client, workout_with_exercise
):
    path = f"/programs/{workout_with_exercise['program'].id}"
    complete = f"{path}/complete/new"
    assert complete in (await client.get(path)).text
    response = await client.post(complete)
    assert response.status_code == 303
    choice = (await client.get(path)).text
    assert "Completed" in choice
    assert "Run again" in choice
    assert "Find another Program" in choice
    assert "Done" in choice
    assert (await client.post(complete)).status_code == 303
    for _ in range(2):
        assert (await client.post(f"{path}/restore")).status_code == 303
    assert (await client.post(complete)).status_code == 409
    assert "Complete run" in (await client.get(path)).text


async def test_stop_after_completion_shows_latest_outcome(
    client, workout_with_exercise
):
    path = f"/programs/{workout_with_exercise['program'].id}"
    await client.post(f"{path}/complete/new")
    await client.post(f"{path}/restore")
    await client.post(f"{path}/archive")
    past = (await client.get("/programs/archived")).text
    assert "Programs I created" in past
    assert "Stopped early" in past
    assert "Completed" not in past


async def test_concurrent_start_blocks_completion(
    client, workout_with_exercise, race_posts
):
    path = f"/programs/{workout_with_exercise['program'].id}"
    start = f"{path}/workouts/{workout_with_exercise['workout'].id}/start"
    started, completion = await race_posts(start, f"{path}/complete/new")
    assert started.status_code == 303
    assert completion.status_code == 409
    assert "Finish or abandon" in completion.text


async def test_concurrent_completion_blocks_start(
    client, workout_with_exercise, race_posts
):
    path = f"/programs/{workout_with_exercise['program'].id}"
    start = f"{path}/workouts/{workout_with_exercise['workout'].id}/start"
    completion, started = await race_posts(f"{path}/complete/new", start)
    assert completion.status_code == 303
    assert started.status_code == 409
    assert "archived" in started.text
    assert "Completed" in (await client.get("/programs/archived")).text


@pytest.mark.parametrize("days, due", [(7, False), (13, False), (14, True), (70, True)])
async def test_two_week_completion_is_only_a_suggestion(
    client, db_session, user, workout_with_exercise, days, due
):
    program = workout_with_exercise["program"]
    program.duration_weeks = 2
    run = ProgramRun(
        program_id=program.id,
        started_on=datetime.now(UTC).replace(tzinfo=None) - timedelta(days=days + 3),
        paused_days=3,
    )
    db_session.add(run)
    await db_session.commit()
    path = f"/programs/{program.id}"
    detail = await client.get(path)
    assert ("Planned duration reached" in detail.text) == due
    start = await client.post(
        f"{path}/workouts/{workout_with_exercise['workout'].id}/start"
    )
    assert start.status_code == 303


@pytest.mark.parametrize("completed", [True, False])
def test_ending_paused_attempt_freezes_week_and_pause_length(completed):
    run = ProgramRun(
        started_on=datetime(2026, 1, 1),
        paused_on=datetime(2026, 1, 6).date(),
        paused_days=1,
    )
    run.end(datetime(2026, 1, 9, 23), "Europe/Helsinki", completed=completed)
    assert run.paused_days == 5
    assert run.paused_on is None
    assert run.week(datetime(2026, 7, 1).date(), "Europe/Helsinki") == 1


async def test_unavailable_adoption_leaves_personal_restart_eligible(
    client, workout_with_exercise, request_database, fail_commit, lose_redirect
):
    program_id = workout_with_exercise["program"].id
    path = f"/programs/{program_id}"
    assert (await client.post(f"{path}/complete/new")).status_code == 303
    choice = (await client.get(path)).text
    restart = re.search(r'action="([^"]+/restore\?[^"]+)"', choice).group(1)
    rejected = await client.post(restart, data={"choice": "adopt"})
    assert rejected.status_code == 409
    assert "Keep my plan" in rejected.text
    assert "Completed" in (await client.get(path)).text
    with fail_commit():
        await client.post(restart, data={"choice": "keep"})
    async with request_database() as reader:
        assert (await reader.get(Program, program_id)).is_archived
        [ended] = await reader.scalars(select(ProgramRun))
        assert ended.is_closed
    await lose_redirect(client, "POST", restart, data={"choice": "keep"})
    async with request_database() as reader:
        assert not (await reader.get(Program, program_id)).is_archived
        runs = await reader.scalars(select(ProgramRun))
        assert sorted(run.is_closed for run in runs) == [False, True]
    assert (await client.post(restart, data={"choice": "keep"})).status_code == 303
    assert "Complete run" in (await client.get(path)).text


async def test_restart_preserves_a_closed_run_without_an_end_date(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    program.is_archived = True
    legacy = ProgramRun(program_id=program.id, is_closed=True)
    db_session.add(legacy)
    await db_session.commit()
    assert (await client.post(f"/programs/{program.id}/restore")).status_code == 303
    runs = await db_session.scalars(
        select(ProgramRun).where(ProgramRun.program_id == program.id)
    )
    prior, current = sorted(runs, key=lambda run: not run.is_closed)
    assert prior.id == legacy.id and prior.ended_at is None
    assert not current.is_closed and current.started_on is None


async def test_old_restart_cannot_restore_a_later_archive(
    client, workout_with_exercise, race_posts
):

    path = f"/programs/{workout_with_exercise['program'].id}"
    await client.post(f"{path}/complete/new")
    choice = (await client.get(path)).text
    restart = re.search(r'action="([^"]+/restore\?[^"]+)"', choice).group(1)
    first, second = await race_posts(restart, restart)
    assert first.status_code == second.status_code == 303
    await client.post(f"{path}/archive")
    assert (await client.post(restart)).status_code == 409
    assert "Stopped early" in (await client.get("/programs/archived")).text


@pytest.mark.parametrize(
    "copy,action,restart",
    [
        (False, "archive", "restore"),
        (False, "following/stop", "following/start"),
        (True, "archive", "restore"),
    ],
)
async def test_old_stop_cannot_end_next_run(
    client, db_session, workout_with_exercise, copy, action, restart
):
    path = f"/programs/{workout_with_exercise['program'].id}"
    if copy:
        db_session.add(
            OfficialProgram(
                id="starter",
                name="Starter",
                description="",
                progression="",
                workouts=[],
            )
        )
        await db_session.commit()
        path = (await client.post("/discover/programs/starter/follow")).headers[
            "location"
        ]
        assert (await client.post(f"{path}/following/stop")).status_code == 409
    link = f'href="{path}"'
    detail = (await client.get(path)).text
    for attempt in ("new", "restarted"):
        url = re.search(rf'action="({path}/{action}[^"]*)"', detail)[1]
        assert ("expected_run=new" in url) == (attempt == "new")
        assert (await client.post(url)).status_code == 303
        assert link not in (await client.get("/programs")).text
        mine = (await client.get("/programs/mine")).text
        past = (await client.get("/programs/archived")).text
        assert (link in mine) == (action == "following/stop")
        assert (link in past) == (action == "archive")
        assert (await client.post(f"{path}/{restart}")).status_code == 303
        assert link in (await client.get("/programs")).text
        assert link not in (await client.get("/programs/archived")).text
        library = (await client.get("/programs/mine")).text
        assert link in library
        assert ("Catalog copy" in library) == copy
        assert "Following" in library
        assert "/run/pause" not in library
        detail = (await client.get(path)).text
        current = re.search(rf'action="({path}/complete/[^"]+)"', detail)[1]
        assert current != f"{path}/complete/new"
        assert url not in detail
        assert (await client.post(url)).status_code == 409
        assert current in (await client.get(path)).text
