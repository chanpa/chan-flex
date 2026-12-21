import re


def hidden(response, name):
    return re.search(rf'name="{name}"\s+value="([^"]+)"', response.text)[1]


async def test_review_only_applies_confirmed_current_targets(
    client, workout_with_exercise
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    option = workout_with_exercise["workout_exercise"]
    path = f"/programs/{program.id}/workouts/{workout.id}/targets"
    review = await client.get(path)
    assert review.status_code == 200
    assert "2 × 8 reps" in review.text
    data = {
        "revision": hidden(review, "revision"),
        f"{option.id}.reps": "10",
        f"{option.id}.load_kg": "5.25",
    }
    preview = await client.post(path, data=data)
    assert "2 × 10 reps" in preview.text and "5.25 kg" in preview.text
    assert "2 × 8 reps" in (await client.get(path)).text
    data["confirmation"] = hidden(preview, "confirmation")
    changed = data | {f"{option.id}.reps": "11"}
    assert (await client.post(path, data=changed)).status_code == 409
    assert (await client.post(path, data=data)).status_code == 303
    assert "2 × 10 reps" in (await client.get(path)).text
    assert (await client.post(path, data=data)).status_code == 409


async def test_mixed_targets_stay_on_one_placement(
    client, workout_with_exercise, db_session
):
    from app.db.models import Exercise, WorkoutExercise
    from app.db.models.exercise import ActivityType, ExerciseType

    workout = workout_with_exercise["workout"]
    workout_with_exercise["program"].progression = "Add a length."
    swim = Exercise(
        name="Swim",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.SWIMMING,
    )
    db_session.add(swim)
    await db_session.flush()
    row = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=swim.id,
        position=2,
        sets=None,
        reps=None,
        targets={"distance": 500},
    )
    db_session.add(row)
    await db_session.commit()
    collection = f"/programs/{workout.program_id}/workouts"
    source = (await client.post(f"{collection}/{workout.id}/save")).headers["location"]

    async def place():
        return (
            await client.post(
                collection + "/copy", data={"source_id": source.split("/")[-1]}
            )
        ).headers["location"]

    first, second = await place(), await place()
    path = first + "/targets"
    review = await client.get(path)
    assert "Add a length." in review.text and "500 m" in review.text
    data = {field: "" for field in re.findall(r'name="([\w-]+\.\w+)"', review.text)}

    def set_field(name, value):
        data[next(key for key in data if key.endswith("." + name))] = value

    data["revision"] = hidden(review, "revision")
    set_field("reps", "12")
    assert (await client.post(path, data=data)).status_code == 422
    assert "2 × 8 reps" in (await client.get(path)).text
    set_field("distance", "525")
    preview = await client.post(path, data=data)
    assert "525 m" in preview.text
    data["confirmation"] = hidden(preview, "confirmation")
    active = (await client.post(first + "/start")).headers["location"]
    assert (await client.post(path, data=data)).status_code == 303
    assert "500 m" in (await client.get(active)).text
    await client.post(active + "/finish")
    assert "500 m" in (await client.get(active)).text
    new = (await client.post(first + "/start")).headers["location"]
    assert "525 m" in (await client.get(new)).text
    for other in (source, second):
        assert "500 m" in (await client.get(other + "/targets")).text
    await client.post(new + "/abandon")
    await client.post(first + "/archive")
    assert (await client.post(path, data=data)).status_code == 409
    assert (await client.get(path)).status_code == 409
