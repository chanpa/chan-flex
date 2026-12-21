import base64
import json

from itsdangerous import TimestampSigner
from playwright.async_api import expect
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Exercise, Program, User, Workout, WorkoutExercise
from app.db.models.exercise import ExerciseMuscle
from app.exercise_catalog import DEFAULT_EXERCISES


def prepare_workout(database_url, name, *, personal=False, positions=()):
    engine = create_engine(database_url)
    with Session(engine) as db:
        author = db.query(User).filter_by(email="playwright@example.test").one()
        follower = User(
            google_id=name,
            email=f"follower-{name.replace(' ', '-')}@example.test",
            email_verified=True,
            name="Follower",
        )
        db.add(follower)
        db.flush()
        program = Program(user_id=follower.id if personal else author.id, name=name)
        workout = Workout(program=program, name="Press squat and move", day_number=1)
        db.add(workout)
        existing = {row.name for row in db.query(Exercise)}
        for definition in DEFAULT_EXERCISES:
            if definition["name"] not in existing:
                db.add(
                    Exercise(
                        muscles=[
                            ExerciseMuscle(**muscle) for muscle in definition["muscles"]
                        ],
                        **{
                            key: definition.get(key)
                            for key in (
                                "name",
                                "equipment",
                                "instructions",
                                "activity_type",
                                "exercise_type",
                                "strength_unit",
                                "category",
                            )
                            if key in definition
                        },
                    )
                )
        for position, options in enumerate(positions, start=1):
            for index, (label, prescription) in enumerate(options.items()):
                exercise = db.query(Exercise).filter_by(name=label).one()
                db.add(
                    WorkoutExercise(
                        workout=workout,
                        exercise=exercise,
                        position=position,
                        option_index=index,
                        **prescription,
                    )
                )
        db.commit()
        cookie = (
            TimestampSigner("playwright-test-secret")
            .sign(base64.b64encode(json.dumps({"user_id": follower.id}).encode()))
            .decode()
        )
        ids = program.id, workout.id
    engine.dispose()
    return *ids, cookie


async def expect_prescription(page, name):
    toggle = page.locator("[data-workout-exercise-id]").get_by_label(
        f"Details for {name}", exact=True
    )
    await toggle.click()
    await expect(
        page.get_by_role("button", name=f"Remove {name}", exact=True)
    ).to_be_visible()
    await toggle.click()
