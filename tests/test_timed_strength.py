import re

from tests.html_helpers import exercise_text
from tests.test_exercise_creation import exercise_form, find_exercises


async def test_separate_hold_prescription(client, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    form = exercise_form() | {"name": "Curl Hold", "strength_unit": "seconds"}
    assert (await client.post("/exercises", data=form)).status_code == 303
    item = (await find_exercises(client, "Curl Hold"))[0]
    target = dict(
        exercise_id=item["id"],
        sets=1,
        seconds=30,
        side="separate",
        load_kg=4.5,
        rest_seconds=20,
    )
    for invalid in [
        dict(seconds=0),
        dict(reps=10),
        dict(side="both"),
        dict(load_kg=-1),
    ]:
        assert (
            await client.post(url + "/exercises", data=target | invalid)
        ).status_code == 422
    assert (await client.post(url + "/exercises", data=target)).status_code == 303
    detail = (await client.get(url)).text
    assert "30 seconds Separate 4.5 kg 20s rest" in exercise_text(detail)
    session = (await client.post(url + "/start")).headers["location"]
    active = (await client.get(session)).text
    left, right = re.findall(r'data-set-url="([^"]+)"', active)[-2:]
    assert active.count('name="duration_seconds"') == 2
    for invalid in [
        {"reps_completed": 10},
        {"duration_seconds": "1.5"},
        {"duration_seconds": "0"},
    ]:
        assert (await client.post(left + "/log", data=invalid)).status_code == 422
    log = await client.post(left + "/log", data=dict(duration_seconds=25, weight_kg=10))
    assert log.status_code == 200 and "X-Exercise-Completion-Index" not in log.headers
    edit = await client.post(
        left + "/edit", data=dict(duration_seconds=33, weight_kg=10)
    )
    assert edit.json()["completed_at"] == log.json()["completed_at"]
    assert (await client.post(left + "/log", data=dict(duration_seconds=25))).json()[
        "duration_seconds"
    ] == 33
    assert "Partial" in (await client.get(session)).text
    assert (await client.post(session + "/finish")).status_code == 303
    assert "0 sets completed" in " ".join((await client.get("/sessions")).text.split())
    saved = " ".join((await client.get(session)).text.split())
    result = exercise_text(saved)
    assert "1 × 30 seconds 4.5 kg Separate 20s rest" in result
    assert "Set 1 Left 10 kg 33 seconds Set 1 Right Partial Missing —" in result
    assert (
        await client.post(right + "/log", data=dict(duration_seconds=10))
    ).status_code == 404
    assert "Cardio totals" not in saved and "Volume" not in saved
    assert "Left 33 seconds" in " ".join((await client.get(url)).text.split())
    progress = await client.get(
        "/progress?tab=exercises&range=all&exercise_id=" + item["id"]
    )
    assert "33 seconds" in " ".join(progress.text.split()) and "Left" in progress.text


async def test_plank_review_preserves_rep_history(
    client, db_session, workout_with_exercise
):
    from app.db.models import Exercise
    from app.services.exercise_revisions import official_id

    original = workout_with_exercise["workout_exercise"]
    old = workout_with_exercise["exercise"]
    old.name = "Plank (legacy reps)"
    old.is_archived = True
    timed = Exercise(
        name="Plank",
        id=official_id("Plank"),
        strength_unit="seconds",
        equipment=old.equipment,
        category=old.category,
    )
    db_session.add(timed)
    await db_session.commit()
    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    edit = url + "?edit_id=" + original.id
    assert "Review Plank target" not in (await client.get(edit)).text
    old.name = "Plank (legacy reps) 2"
    old.timed_replacement_id = timed.id
    await db_session.commit()
    history = (await client.post(url + "/start")).headers["location"]
    active = (await client.get(history)).text
    first = re.search(r'data-set-url="([^"]+)"', active)[1]
    await client.post(first + "/log", data={"reps_completed": 7})
    review = (await client.get(edit)).text
    assert "Review Plank target" in review and "Use seconds" in review
    assert (
        await client.post(
            url + "/exercises",
            data=dict(
                edit_id=original.id,
                exercise_id=timed.id,
                sets=1,
                seconds=25,
                side="left",
            ),
        )
    ).status_code == 303
    await client.post(history + "/finish")
    saved = " ".join((await client.get(history)).text.split())
    assert "7 reps" in saved and "25 seconds" not in saved
    fresh = (await client.post(url + "/start")).headers["location"]
    assert "25s · Left" in " ".join((await client.get(fresh)).text.split())


async def test_remember_partial_hold_across_target_edits(
    client, db_session, user, workout_with_exercise
):
    from app.services.progress import ProgressService

    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    anchor = workout_with_exercise["workout_exercise"].id
    form = exercise_form() | dict(name="Paused Curl", strength_unit="seconds")
    await client.post("/exercises", data=form)
    hold = (await find_exercises(client, "Paused Curl"))[0]
    target = dict(
        exercise_id=hold["id"], sets=1, seconds=15, load_kg=10, side="separate"
    )
    assert (
        await client.post(url + "/exercises", data=target | dict(alternative_to=anchor))
    ).status_code == 303

    async def start():
        return (await client.post(url + "/start")).headers["location"]

    session = await start()
    options = re.findall(
        r'name="option_id"\s+value="([^"]+)"', (await client.get(session)).text
    )
    first, second = options
    assert (
        await client.post(
            url + "/exercises",
            data=target | dict(edit_id=second, seconds=40, load_kg=15, side="right"),
        )
    ).status_code == 303
    assert (
        await client.post(session + "/choose", data=dict(option_id=second))
    ).status_code == 303
    active = " ".join((await client.get(session)).text.split())
    assert "15 seconds" in active and "10 kg" in active and "Separate" in active
    left, right = re.findall(r'data-set-url="([^"]+)"', active)
    assert (
        await client.post(right + "/log", data=dict(weight_kg=12, duration_seconds=16))
    ).status_code == 200
    assert (
        await client.post(
            session + "/choose", data=dict(option_id=first, previous_id=second)
        )
    ).status_code == 409
    await client.post(session + "/finish")
    progress = ProgressService(db_session)
    assert (
        await progress.get_program_progress(user.id, program_id=workout.program_id)
    )["total_sessions"] == 1
    skipped = await start()
    active = " ".join((await client.get(skipped)).text.split())
    assert "40 seconds" in active and "15 kg" in active and "Right" in active
    assert active.count('name="duration_seconds"') == 1
    assert 'name="reps_completed"' not in active and 'data-suggestion="12.0"' in active
    await client.post(skipped + "/finish")
    assert "Paused Curl" not in (await client.get(skipped)).text
    next_session = await start()
    only = re.findall(r'data-set-url="([^"]+)"', (await client.get(next_session)).text)
    assert len(only) == 1
    await client.post(only[0] + "/log", data=dict(duration_seconds=42, weight_kg=20))
    await client.post(next_session + "/finish")
    user_id, workout_id = user.id, workout.id
    db_session.expire_all()
    attempts = (await progress.get_workout_progress(user_id, workout_id))["attempts"]
    assert len(attempts) == 2 and "Targets changed" in attempts[1]["change_summary"]
    assert all(a["total_reps"] is None for a in attempts)
    assert all(a["values"]["volume"] is None for a in attempts)
    records = (await progress.get_personal_records(user_id))["recent_records"]
    assert {r["metric"]: r["previous_best"] for r in records} == {
        "longest": 16,
        "heaviest": 12,
        "at_target": 12,
    }
    assert [a["completed_sets"] for a in attempts] == [0, 1]
    page = (
        await client.get("/progress?tab=exercises&range=all&exercise_id=" + hold["id"])
    ).text
    assert "Weight record" not in page and "Estimated 1RM" not in page


async def test_official_timed_plank_and_two_sides(client, db_session):
    from app.db.models import OfficialProgram

    hold = dict(
        name="Side Plank",
        sets=1,
        seconds=20,
        side="separate",
        load_kg=3,
        rest_seconds=60,
    )
    official = OfficialProgram(
        id="holds",
        name="Holds",
        description="Core",
        progression="",
        workouts=[{"name": "Sides", "exercises": [hold]}],
    )
    db_session.add(official)
    await db_session.commit()
    url = "/discover/programs/holds"
    preview = " ".join((await client.get(url)).text.split())
    assert "20 seconds · 3 kg · Separate" in preview
    copy = (await client.post(url + "/follow")).headers["location"]
    workout = re.findall(
        f'href="({copy}/workouts/[a-f0-9-]+)"', (await client.get(copy)).text
    )[0]
    history = (await client.post(workout + "/start")).headers["location"]
    active = (await client.get(history)).text
    left, right = re.findall(r'data-set-url="([^"]+)"', active)
    await client.post(left + "/log", data=dict(duration_seconds=15))
    result = await client.post(right + "/log", data=dict(duration_seconds=25))
    assert result.headers["X-Exercise-Completion-Index"] == "0"
    await client.post(history + "/finish")
    assert "1 set · 0:40 hold" in " ".join((await client.get("/sessions")).text.split())
    page = " ".join((await client.get(history)).text.split())
    assert "15 seconds" in page and "25 seconds" in page and "Partial" not in page
    assert re.search(r">1</p> <p[^>]*>Sets", page)
    assert (await client.post(copy + "/archive")).status_code == 303
    official.revision += 1
    official.workouts = [
        {
            "name": "Sides",
            "exercises": [hold | dict(side="left", seconds=45, load_kg=5)],
        }
    ]
    await db_session.commit()
    review = " ".join((await client.post(copy + "/restore")).text.split())
    assert (
        "45 seconds" in review
        and "Left" in review
        and "5 kg" in review
        and "20 seconds" in review
    )


async def test_mixed_hold_keeps_rep_volume_estimate_and_cardio_minutes(
    client, db_session, user, workout_with_exercise
):
    from app.services.progress import ProgressService
    from tests.test_exercise_creation import cardio_form

    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    for form, target in [
        (
            exercise_form() | dict(name="Press Hold", strength_unit="seconds"),
            dict(sets=1, seconds=15),
        ),
        (cardio_form(), dict(distance=2)),
    ]:
        await client.post("/exercises", data=form)
        exercise = (await find_exercises(client, form["name"]))[0]
        assert (
            await client.post(
                url + "/exercises", data=target | dict(exercise_id=exercise["id"])
            )
        ).status_code == 303
    session = (await client.post(url + "/start")).headers["location"]
    active = (await client.get(session)).text
    first, _, hold = re.findall(r'data-set-url="([^"]+)"', active)
    cardio = re.search(r'data-cardio-url="([^"]+)"', active)[1]
    await client.post(first + "/log", data=dict(weight_kg=30, reps_completed=5))
    await client.post(hold + "/log", data=dict(weight_kg=100, duration_seconds=20))
    await client.post(cardio + "/log", data=dict(duration=600))
    await client.post(session + "/finish")
    progress = ProgressService(db_session)
    attempt = (await progress.get_workout_progress(user.id, workout.id))["attempts"][0]
    assert attempt["values"]["volume"] == 150
    assert attempt["values"]["cardio_duration"] == 10
    assert attempt["total_reps"] == 5 and attempt["completed_sets"] == 2
    lift = await progress.get_exercise_progress(
        user.id, exercise_id=workout_with_exercise["exercise"].id
    )
    assert lift["best_e1rm"] == 35


async def test_separate_rep_suggestions_are_private_and_follow_each_side(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    from app.db.models import User

    visitor = User(
        google_id="visitor",
        email="visitor@example.test",
        email_verified=True,
        name="Visitor",
    )
    db_session.add(visitor)
    await db_session.commit()
    login_as(anonymous_client, visitor.id)
    workout = workout_with_exercise["workout"]
    original = workout_with_exercise["workout_exercise"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    data = dict(
        edit_id=original.id,
        exercise_id=original.exercise_id,
        sets=1,
        reps=8,
        side="separate",
        load_kg=10,
    )
    assert (await client.post(url + "/exercises", data=data)).status_code == 303
    session = (await client.post(url + "/start")).headers["location"]
    left, right = re.findall(
        r'data-set-url="([^"]+)"', (await client.get(session)).text
    )
    assert (
        await anonymous_client.post(left + "/log", data=dict(reps_completed=9))
    ).status_code == 404
    assert (
        await client.post(left + "/log", data=dict(duration_seconds=15))
    ).status_code == 422
    for side, reps, kg in [(left, 7, 10), (right, 9, 12)]:
        assert (
            await client.post(
                side + "/log", data=dict(reps_completed=reps, weight_kg=kg)
            )
        ).status_code == 200
    await client.post(session + "/finish")
    again = (await client.post(url + "/start")).headers["location"]
    suggestions = re.findall(
        r'data-suggestion="([^"]+)"', (await client.get(again)).text
    )
    assert suggestions == ["10.0", "7", "12.0", "9"]


async def test_hold_timer_reviews_each_side(client, workout_with_exercise, monkeypatch):
    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    await client.post(
        "/exercises",
        data=exercise_form() | dict(name="Leg hold", strength_unit="seconds"),
    )
    hold = (await find_exercises(client, "Leg hold"))[0]
    await client.post(
        url + "/exercises",
        data=dict(exercise_id=hold["id"], sets=1, seconds=4, side="separate"),
    )
    session = (await client.post(url + "/start")).headers["location"]
    rep, *_, left, right = re.findall(
        r'data-set-url="([^"]+)"', (await client.get(session)).text
    )
    clock = 1_800_000_000_000
    monkeypatch.setattr("app.services.cardio_timers.time_ns", lambda: clock * 1_000_000)
    start = dict(action="start", revision=0)
    assert (await client.post(rep + "/timer", json=start)).status_code == 404
    response = await client.post(left + "/timer", json=start)
    assert response.status_code == 200
    (key,) = response.json()["timers"]
    clock += 8500
    switched = await client.post(right + "/timer", json=start | dict(preparation=0))
    assert switched.json()["timers"][key] == dict(
        state="paused", elapsed_ms=5500, revision=2
    )
    clock += 9000
    assert (
        await client.post(left + "/timer", json=dict(action="stop", revision=1))
    ).status_code == 409
    await client.post(left + "/timer", json=dict(action="resume", revision=2))
    clock += 1000
    review = dict(timer_occurrence=key, timer_revision=3, timer_choice="record")
    assert (await client.post(session + "/finish", data=review)).status_code == 409
    stopped = await client.post(left + "/timer", json=dict(action="stop", revision=3))
    assert stopped.json()["timers"][key]["elapsed_ms"] == 6500
    assert (
        await client.post(
            left + "/log", data=dict(duration_seconds=7, timer_revision=2)
        )
    ).status_code == 409
    saved = await client.post(
        left + "/log", data=dict(duration_seconds=6, timer_revision=4)
    )
    assert saved.json()["duration_seconds"] == 6
    assert (await client.post(left + "/timer", json=start)).status_code == 409
    assert (await client.post(session + "/finish")).status_code == 303
    assert "6 seconds" in " ".join((await client.get(session)).text.split())


async def test_private_hold_timer_switch(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    from app.db.models import User
    from tests.html_helpers import selection_id

    visitor = User(
        google_id="visitor",
        email="visitor@example.test",
        email_verified=True,
        name="Visitor",
    )
    db_session.add(visitor)
    await db_session.commit()
    login_as(anonymous_client, visitor.id)
    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    anchor = workout_with_exercise["workout_exercise"].id
    await client.post(
        "/exercises",
        data=exercise_form() | dict(name="Leg hold", strength_unit="seconds"),
    )
    hold = (await find_exercises(client, "Leg hold"))[0]
    await client.post(
        url + "/exercises",
        data=dict(exercise_id=hold["id"], sets=2, seconds=4, alternative_to=anchor),
    )
    session = (await client.post(url + "/start")).headers["location"]
    _, option = re.findall(
        r'name="option_id"\s+value="([^"]+)"', (await client.get(session)).text
    )
    await client.post(session + "/choose", data=dict(option_id=option))
    active = (await client.get(session)).text
    first, second = re.findall(r'data-set-url="([^"]+)"', active)
    selection = selection_id(active, option)
    start = dict(action="start", revision=0, selection_id=selection)
    assert (
        await anonymous_client.post(first + "/timer", json=start)
    ).status_code == 404
    for row in (first, second):
        assert (await client.post(row + "/timer", json=start)).status_code == 200
    switch = dict(option_id=anchor, previous_id=option, selection_id=selection)
    assert (await client.post(session + "/choose", data=switch)).status_code == 409
    assert (
        await client.post(session + "/choose", data=switch | dict(timer_revision=3))
    ).status_code == 303
    assert (await client.post(first + "/timer", json=start)).status_code == 404
    assert (await client.post(session + "/finish")).status_code == 303
