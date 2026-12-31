"""Production paths with conditional shared control, icon and feedback calls."""

from sqlalchemy import select

from app.db.models import SessionSet


async def test_invalid_picker_classification(client):
    response = await client.post(
        "/exercises?picker=1",
        data={"name": "Test", "exercise_type": "unknown", "strength_unit": "unknown"},
    )
    assert "Select a valid exercise type" in response.text
    assert "Select reps or seconds." in response.text
    assert "Workout draft" in response.text
    assert "Unable to save. Please retry." in response.text


async def test_unfollowed_program_with_unmatched_workout(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    program.following_paused = True
    program.equipment_setup = "bodyweight"
    await db_session.commit()
    url = f"/programs/{program.id}"
    detail = await client.get(url)
    assert "Not following" in detail.text and "Follow Program" in detail.text
    workout = await client.get(url + "/workouts/" + workout_with_exercise["workout"].id)
    assert "no confirmed fit" in workout.text


async def test_scheduled_unweighted_repeat(client, db_session, workout_with_exercise):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    program.schedule = {
        day: workout.id
        for day in "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
    }
    await db_session.commit()
    start = f"/programs/{program.id}/workouts/{workout.id}/start"
    session = (await client.post(start)).headers["location"]
    first = await db_session.scalar(
        select(SessionSet).where(SessionSet.set_number == 1)
    )
    response = await client.post(
        f"{session}/sets/{first.id}/log", data={"reps_completed": "8", "weight_kg": "0"}
    )
    assert response.status_code == 200, response.text
    assert (await client.post(session + "/finish")).status_code == 303
    assert "Completed today" in (await client.get("/")).text
    next_session = (await client.post(start)).headers["location"]
    assert "Rep target met last time." in (await client.get(next_session)).text
