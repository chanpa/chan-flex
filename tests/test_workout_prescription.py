import re

from app.db.models import Exercise, User, Workout
from app.db.models.exercise import Equipment, ExerciseCategory


def prescription(page):
    return [
        (int(position), name)
        for position, name in re.findall(
            r'>(\d+)</span\s*>.*?href="/exercises/[^"]+"[^>]*>([^<]+)</a',
            page.text,
            re.DOTALL,
        )
    ]


async def test_append_and_remove_keep_active_prescription_order(
    client, db_session, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    original = workout_with_exercise["workout_exercise"]
    original.position = 4
    second = Exercise(
        name="Second Movement",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    third = Exercise(
        name="Third Movement",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    db_session.add_all([second, third])
    await db_session.commit()
    workout_url = f"/programs/{program.id}/workouts/{workout.id}"
    delete_url = f"{workout_url}/exercises/{original.id}/delete"

    for movement_id in (second.id, third.id):
        added = await client.post(
            f"{workout_url}/exercises",
            data={"exercise_id": movement_id, "sets": 2, "reps": 8},
        )
        assert added.status_code == 303

    db_session.expire_all()
    page = await client.get(workout_url)
    assert prescription(page) == [
        (4, "Regression Exercise"),
        (5, "Second Movement"),
        (6, "Third Movement"),
    ]

    assert (await client.post(delete_url)).status_code == 303
    db_session.expire_all()
    page = await client.get(workout_url)
    assert prescription(page) == [(1, "Second Movement"), (2, "Third Movement")]
    assert (await client.post(delete_url)).status_code == 404


async def test_prescription_edits_respect_workout_and_owner(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    original = workout_with_exercise["workout_exercise"]
    visitor = User(
        google_id="prescription-visitor",
        email="visitor@example.test",
        email_verified=True,
        name="Visitor",
    )
    sibling = Workout(program_id=program.id, name="Sibling Workout", day_number=2)
    db_session.add_all([visitor, sibling])
    await db_session.commit()
    workout_url = f"/programs/{program.id}/workouts/{workout.id}"
    sibling_url = f"/programs/{program.id}/workouts/{sibling.id}"
    delete_path = f"/exercises/{original.id}/delete"

    assert (await client.post(sibling_url + delete_path)).status_code == 404

    login_as(anonymous_client, visitor.id)
    assert (await anonymous_client.post(workout_url + delete_path)).status_code == 404
    add = await anonymous_client.post(
        f"{workout_url}/exercises",
        data={"exercise_id": original.exercise_id, "sets": 1, "reps": 5},
    )
    assert add.status_code == 404

    db_session.expire_all()
    assert prescription(await client.get(workout_url)) == [(1, "Regression Exercise")]
    assert prescription(await client.get(sibling_url)) == []
