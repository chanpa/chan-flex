import re

from freezegun import freeze_time

from app.db.models import Exercise, User
from app.db.models.exercise import ActivityType, ExerciseType
from tests.html_helpers import compact_html


async def test_standalone_progress_across_local_weeks(
    anonymous_client, login_as, user, db_session, workout_with_exercise
):
    client = anonymous_client
    run = Exercise(
        name="Track run",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.RUNNING,
    )
    workout_with_exercise["program"].rest_days = 2
    db_session.add(run)
    await db_session.commit()
    workout = workout_with_exercise["workout"]
    placement = f"/programs/{workout.program_id}/workouts/{workout.id}"

    async def train(path, weight, duration):
        url = (await client.post(path + "/start")).headers["location"]
        active = (await client.get(url)).text
        if weight == 35:
            assert 'data-suggestion="30' in active
        lift = re.search(r'data-set-url="([^"]+)"', active)[1]
        cardio = re.search(r'data-cardio-url="([^"]+)"', active)[1]
        assert (
            await client.post(
                lift + "/log", data={"weight_kg": weight, "reps_completed": 5}
            )
        ).is_success
        assert (
            await client.post(
                cardio + "/log", data={"duration": duration, "distance": 1}
            )
        ).is_success
        dashboard = compact_html((await client.get("/")).text)
        assert "2 efforts saved" in dashboard and 'value="2" max="3"' in dashboard
        assert re.search(
            rf'href="{url}"><svg[^>]*>.*?</svg>Resume workout</a>', dashboard
        )
        current = compact_html((await client.get("/programs")).text)
        assert f'class="resume" href="{url}"' in current
        assert f"Resume {workout.name}" in current and "data-started=" in current
        assert (await client.post(url + "/finish")).status_code == 303
        return url

    with freeze_time("2026-03-08 20:00", real_asyncio=True) as clock:
        login_as(client, user.id)
        assert (
            await client.post(
                placement + "/exercises", data={"exercise_id": run.id, "distance": 1}
            )
        ).status_code == 303
        source = (await client.post(placement + "/save")).headers["location"]
        baseline = await train(placement, 20, 600)
        clock.tick(3600)
        first = await train(source, 25, 550)
        clock.tick(3600)
        second = await train(source, 30, 500)
        clock.tick(3600)
        last = await train(source, 35, 450)
        assert (await client.post(source + "/archive")).status_code == 303
        overview = compact_html((await client.get("/progress")).text)
        assert "Weight record: 35 kg" in overview
        assert "4 qualifying sessions" in overview
        assert "Monday, March 9, 2026: 2 sessions" in overview
        dashboard = (await client.get("/")).text
        assert 'href="/progress?range=1y"' in dashboard
        assert "Sunday, March 8, 2026: 2 sessions" in overview
        assert "Wednesday, 11 Mar 2026" in dashboard
        program = await client.get(
            f"/progress/programs?program_id={workout.program_id}"
        )
        assert "1 qualifying session" in compact_html(program.text)
        assert overview.count(">2 weeks<") == 2
        for exercise in (run, workout_with_exercise["exercise"]):
            progress = f"/progress/exercises?exercise_id={exercise.id}"
            chart = (await client.get(progress)).text
            for attempt in (baseline, first, second, last):
                assert attempt in chart
            filtered = (
                await client.get(progress + "&workout_id=" + source.split("/")[-1])
            ).text
            assert last in filtered and baseline not in filtered
        detail = compact_html((await client.get(last)).text)
        assert f'href="{source}"' in detail
        assert "Fastest 1 km: 450 s" in detail and "Weight: 35 kg" in detail
        assert (
            await client.post(last + "/delete", data={"intent": "delete_finished"})
        ).status_code == 303
        assert (await client.get(last)).status_code == 404
        assert "3 qualifying sessions" in compact_html(
            (await client.get("/progress")).text
        )


async def test_private_standalone_resume_and_archived_workout_history(
    client, db_session, login_as, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    placement = f"/programs/{workout.program_id}/workouts/{workout.id}"
    source = (await client.post(placement + "/save")).headers["location"]
    workout_id = source.split("/")[-1]
    start = source + "/start"
    abandoned = (await client.post(start)).headers["location"]
    assert (await client.post(abandoned + "/abandon")).status_code == 303
    assert (await client.get(abandoned)).status_code == 404
    session = (await client.post(start)).headers["location"]
    assert (await client.post(source + "/archive")).status_code == 409
    active = (await client.get(session)).text
    lift = re.search(r'data-set-url="([^"]+)"', active)[1]
    saved = await client.post(
        lift + "/log", data={"weight_kg": 35, "reps_completed": 7}
    )
    assert saved.json()["weight_kg"] == 35
    assert (
        await client.post(lift + "/log", data={"weight_kg": 50})
    ).json() == saved.json()
    assert (
        await client.post(
            source + "/exercises",
            data={
                "exercise_id": workout_with_exercise["exercise"].id,
                "sets": 3,
                "reps": 5,
            },
        )
    ).status_code == 303
    assert (await client.post(start)).headers["location"] == session
    resumed = (await client.get(session)).text
    assert resumed.count("data-set-url=") == 2
    assert 'value="35.0"' in resumed or 'value="35"' in resumed
    assert (
        await client.post(session + "/finish", data={"notes": "Private training"})
    ).status_code == 303
    assert (
        await client.post(session + "/finish", data={"notes": "Retry"})
    ).status_code == 303
    assert (await client.post(source + "/archive")).status_code == 303
    assert (await client.post(start)).status_code == 409
    assert "Private training" in (await client.get(session)).text
    assert session in (await client.get("/sessions")).text
    assert "View Workout Progress" in (await client.get(source)).text
    progress = f"/progress/workouts?workout_id={workout_id}&return_to={source}"
    history = (await client.get(progress)).text
    assert session in history and f'href="{source}"' in history
    other = User(google_id="other", email="other@test.com")
    db_session.add(other)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, other.id)
    assert (await client.post(start)).status_code == 404
    assert (await client.get(session)).status_code == 404
    assert (
        await client.post(session + "/delete", data={"intent": "delete_finished"})
    ).status_code == 404
    assert session not in (await client.get(progress)).text
    assert session not in (await client.get("/sessions")).text
