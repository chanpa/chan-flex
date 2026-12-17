import re
from datetime import UTC, datetime, timedelta

import pytest

from app.db.models import ProgramRun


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
    assert "Complete Run" in (await client.get(path)).text


async def test_stop_after_completion_shows_latest_outcome(
    client, workout_with_exercise
):
    path = f"/programs/{workout_with_exercise['program'].id}"
    await client.post(f"{path}/complete/new")
    await client.post(f"{path}/restore")
    await client.post(f"{path}/archive")
    past = (await client.get("/programs?archived=true")).text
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
    assert "Stopped early" in (await client.get("/programs?archived=true")).text


@pytest.mark.parametrize(
    "action,restart", [("archive", "restore"), ("following/stop", "following/start")]
)
async def test_old_stop_cannot_end_next_run(
    client, workout_with_exercise, action, restart
):
    path = f"/programs/{workout_with_exercise['program'].id}"
    detail = (await client.get(path)).text
    url = re.search(rf'action="({path}/{action}[^"]*)"', detail)[1]
    assert (await client.post(url)).status_code == 303
    assert (await client.post(f"{path}/{restart}")).status_code == 303
    assert (await client.post(url)).status_code == 409
    assert "Complete Run" in (await client.get(path)).text
