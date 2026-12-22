import re

import pytest

from app.db.models import Exercise, WorkoutExercise
from app.db.models.exercise import ActivityType, ExerciseType
from tests.html_helpers import compact_html, selection_id


@pytest.mark.asyncio
@pytest.mark.parametrize("walking_duration, changes", [(600, 2), (1200, 1)])
async def test_progress_tracks_performed_alternatives_across_plan_edits(
    client, db_session, workout_with_exercise, walking_duration, changes
):
    item = workout_with_exercise
    workout = item["workout"]
    original = item["workout_exercise"]
    path = f"/programs/{item['program'].id}/workouts/{workout.id}"
    press = Exercise(
        name="Seated press",
        category=item["exercise"].category,
        equipment=item["exercise"].equipment,
    )
    ride = Exercise(
        name="Bike",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.CYCLING,
    )
    walk = Exercise(
        name="Walk",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.WALKING,
    )
    db_session.add_all([press, ride, walk])
    await db_session.flush()
    seated = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=press.id,
        position=1,
        option_index=1,
        sets=1,
        reps=6,
    )
    cycling = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=ride.id,
        position=2,
        targets={"duration": 1200},
    )
    walking = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=walk.id,
        position=2,
        option_index=1,
        targets={"duration": walking_duration},
    )
    original.sets = 1
    original.reps = 6
    db_session.add_all([seated, cycling, walking])
    await db_session.commit()

    def selection(page, option):
        return selection_id(page.text, option.id)

    async def start(strength, cardio, previous=(None, None)):
        response = await client.post(f"{path}/start")
        assert response.status_code == 303
        url = response.headers["location"]
        pending = await client.get(url)
        assert pending.text.count("data-set-url=") == int(previous[0] is not None)
        for option, prior in zip((strength, cardio), previous, strict=True):
            data = {"option_id": option.id}
            if prior:
                assert f'id="exercise-{prior.id}"' in pending.text
                data["previous_id"] = prior.id
                data["selection_id"] = selection(pending, prior)
            chosen = await client.post(f"{url}/choose", data=data)
            assert chosen.status_code == 303
        return url

    async def finish(url, weight, cardio, seconds, discarded=None):
        page = await client.get(url)
        for set_url in re.findall(r'data-set-url="([^"]+)"', page.text):
            logged = await client.post(
                f"{set_url}/log", data={"weight_kg": weight, "reps_completed": 6}
            )
            assert logged.status_code == 200
        saved = await client.post(
            f"{url}/cardio/{cardio.id}/log",
            data={"duration": seconds, "selection_id": selection(page, cardio)},
        )
        assert saved.status_code == 200
        if discarded:
            endpoint = f"{url}/cardio/{cardio.id}"
            stale = {"selection_id": discarded, "duration": 10}
            for action in ("log", "edit"):
                assert (
                    await client.post(f"{endpoint}/{action}", data=stale)
                ).status_code == 409
            correction = {
                "duration": seconds,
                "selection_id": selection(await client.get(url), cardio),
                "notes": "Corrected",
            }
            assert (
                await client.post(f"{endpoint}/edit", data=correction)
            ).status_code == 200
        other = walking if cardio == cycling else cycling
        assert (
            await client.post(
                f"{url}/choose",
                data={
                    "option_id": other.id,
                    "previous_id": cardio.id,
                    "selection_id": selection(page, cardio),
                },
            )
        ).status_code == 409
        assert (await client.post(f"{url}/finish")).status_code == 303
        return compact_html((await client.get(url)).text)

    first = await start(seated, cycling)
    edit = await client.post(
        f"{path}/exercises",
        data={
            "exercise_id": press.id,
            "edit_id": seated.id,
            "sets": 1,
            "reps": 11,
        },
    )
    assert edit.status_code == 303
    resumed = await client.get(first)
    assert 'data-suggestion="6"' in resumed.text
    assert (
        await client.post(f"{first}/cardio/{walking.id}/log", data={"duration": 600})
    ).status_code == 404
    discarded = selection(resumed, cycling)
    timer = f"{first}/cardio/{cycling.id}/timer"
    assert (
        await client.post(
            timer, json={"action": "start", "revision": 0, "selection_id": discarded}
        )
    ).status_code == 200
    switch = {
        "selection_id": discarded,
        "option_id": walking.id,
        "previous_id": cycling.id,
    }
    assert (await client.post(f"{first}/choose", data=switch)).status_code == 409
    switch["timer_revision"] = 1
    assert (await client.post(f"{first}/choose", data=switch)).status_code == 303
    assert (
        await client.post(f"{first}/cardio/{cycling.id}/log", data={"duration": 10})
    ).status_code == 404
    assert (
        await client.post(
            f"{first}/choose",
            data={
                "option_id": cycling.id,
                "previous_id": walking.id,
                "selection_id": selection(await client.get(first), walking),
            },
        )
    ).status_code == 303
    assert (
        await client.post(
            timer,
            json={
                "action": "start",
                "revision": 0,
                "selection_id": selection((await client.get(first)), cycling),
            },
        )
    ).status_code == 200
    stale = await client.post(
        f"{first}/cardio/{cycling.id}/log",
        data={"duration": 10, "selection_id": discarded},
    )
    assert stale.status_code == 409
    pause = {"action": "pause", "revision": 1, "selection_id": discarded}
    conflict = await client.post(timer, json=pause)
    assert conflict.status_code == 409
    current = conflict.json()["timers"][cycling.id]
    assert current["state"] == "running"
    assert current["revision"] == 1
    assert (await client.post(f"{first}/choose", data=switch)).status_code == 409
    confirm = {
        "timer_occurrence": cycling.id,
        "timer_choice": "discard",
        "timer_revision": 1,
        "selection_id": discarded,
    }
    assert (await client.post(f"{first}/finish", data=confirm)).status_code == 409
    assert (await client.post(f"{first}/finish")).status_code == 409
    history = await finish(first, 20, cycling, 1140, discarded)
    assert "Corrected" in history
    assert "1 × 6" in history and "Skipped" not in history
    assert "Regression Exercise" not in history

    choices = await client.get("/progress/exercises", params={"q": ""})
    assert choices.status_code == 200
    for performed in (press, ride):
        assert f"/progress/exercises?exercise_id={performed.id}&" in choices.text
    for unchosen in (item["exercise"], walk):
        search = await client.get("/progress/exercises", params={"q": unchosen.name})
        assert search.status_code == 200
        assert f"No Exercises match “{unchosen.name}”" in search.text

    untouched = (await client.post(f"{path}/start")).headers["location"]
    active = await client.get(untouched)
    assert 'data-suggestion="20' in active.text
    assert f"/cardio/{cycling.id}" in active.text
    assert (await client.post(f"{untouched}/finish")).status_code == 303
    blank = (await client.get(untouched)).text
    assert (
        "Seated press" not in blank and "Bike" not in blank and "Skipped" not in blank
    )
    second = await start(original, walking, (seated, cycling))
    other = await finish(second, 50, walking, 540)
    assert "Seated press" not in other
    third = await start(seated, cycling, (original, walking))
    improved = await finish(third, 25, cycling, 1260)
    assert "1 × 11" in improved
    assert "previous best" in improved and "20 kg" in improved
    assert "1 × 6" in compact_html((await client.get(first)).text)
    press_chart = await client.get(
        "/progress/exercises", params={"exercise_id": press.id, "range": "all"}
    )
    chart = compact_html(press_chart.text)
    assert "Weight record: 25 kg" in chart
    assert "Training volume record: 150 kg" in chart
    assert first in chart and third in chart
    assert second not in chart
    progress = await client.get(
        "/progress/workouts",
        params={"workout_id": workout.id, "metric": "cardio_duration"},
    )
    assert progress.text.count("Exercises changed") == 2
    assert "Rest instructions changed" not in progress.text
    assert progress.text.count("Targets changed") == changes
    for duration in ["19:00", "9:00", "21:00"]:
        assert f"<td>{duration}</td>" in progress.text
