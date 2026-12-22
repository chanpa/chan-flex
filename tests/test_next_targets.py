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


async def test_next_targets_labels_alternatives_and_compacts_loads(
    client, workout_with_exercise, db_session
):
    from app.db.models import Exercise, WorkoutExercise

    workout = workout_with_exercise["workout"]
    workout_with_exercise["workout_exercise"].load_kg = 70
    db_session.add_all(
        [
            WorkoutExercise(
                workout_id=workout.id,
                exercise=Exercise(name="Dumbbell Bench Press"),
                position=1,
                option_index=1,
                sets=3,
                reps=10,
                load_kg=24.125,
            ),
            WorkoutExercise(
                workout_id=workout.id,
                exercise=Exercise(name="Barbell Row"),
                position=2,
                sets=3,
                reps=8,
                load_kg=50,
            ),
        ]
    )
    await db_session.commit()
    path = f"/programs/{workout.program_id}/workouts/{workout.id}/targets"
    page = await client.get(path)
    summaries = [
        " ".join(re.sub("<[^>]+>", " ", text).split())
        for text in re.findall(r"<summary>(.*?)</summary>", page.text, re.S)
    ]
    assert summaries == [
        "Regression Exercise Position 1 2 × 8 reps · 70 kg",
        "Dumbbell Bench Press Position 1 3 × 10 reps · 24.125 kg",
        "Barbell Row 3 × 8 reps · 50 kg",
    ]
    weights = re.findall(r'name="[^"]+\.load_kg"\s+value="([^"]*)"', page.text)
    assert weights == ["70", "24.125", "50"]


async def test_next_targets_compare_saved_cardio_per_occurrence(
    client, workout_with_exercise, db_session
):
    from app.db.models import Exercise, WorkoutExercise
    from app.db.models.exercise import ActivityType, ExerciseType

    workout = workout_with_exercise["workout"]
    run = Exercise(
        name="Run",
        exercise_type=ExerciseType.CARDIO,
        activity_type=ActivityType.RUNNING,
    )
    targets = [
        ({"duration": 1500, "distance": 5}, {"distance": "km"}),
        ({"duration": 1200, "distance": 2}, {"distance": "km"}),
        ({"distance": 3}, {}),
        ({"distance": 5}, {"distance": "m"}),
        ({"duration": 600, "heart_rate": 130}, {"heart_rate": "bpm"}),
    ]
    runs = [
        WorkoutExercise(
            workout_id=workout.id,
            exercise=run,
            position=i,
            sets=None,
            reps=None,
            targets=values,
            measurement_units=units,
        )
        for i, (values, units) in enumerate(targets, 2)
    ]
    db_session.add_all(runs)
    await db_session.commit()
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    session = (await client.post(url + "/start")).headers["location"]
    page = await client.get(session)
    efforts = re.findall(r'data-cardio-url="([^"]+)"', page.text)
    assert len(efforts) == len(runs)
    for path, distance in zip(efforts, ["5", "2.5", "4", "5", "3"], strict=True):
        saved = await client.post(
            path + "/log",
            data={"duration": "24:03", "distance": distance, "heart_rate": "152"},
        )
        assert saved.status_code == 200
    assert (await client.post(session + "/finish")).status_code == 303
    runs[0].targets = {"duration": 1200, "distance": 5}
    await db_session.commit()
    page = await client.get(url + "/targets")
    rows = [
        " ".join(re.sub("<[^>]+>", " ", row).split())
        for row in page.text.split('class="targets-entry"')[2:]
    ]
    assert len(rows) == len(runs)
    assert "Run Position 2 20 min · 5 km" in rows[0]
    assert "25 min · 5 km Below target" in rows[0]
    assert "24:03 · 5 km · 152 bpm" in rows[0] and "4:49 min/km" in rows[0]
    assert "20 min · 2 km Target met" in rows[1]
    assert "24:03 · 2.5 km · 152 bpm" in rows[1]
    assert "Distance 3 (unit unknown)" in rows[2]
    assert "5 m" in rows[3]
    assert "10 min · 130 bpm" in rows[4]
    assert page.text.count('data-status="Target met"') == 1
    assert page.text.count('data-status="Below target"') == 1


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
    invalid = await client.post(path, data=data)
    assert invalid.status_code == 422
    assert "Enter a duration, a distance, or both." in invalid.text
    assert "2 × 12 reps" in invalid.text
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
