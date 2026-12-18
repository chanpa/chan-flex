import asyncio
from datetime import datetime
from app.db.cli import AsyncSessionLocal
from app.db.models import (
    User,
    Program,
    Exercise,
    Workout,
    WorkoutExercise,
    WorkoutSession,
    SessionSet,
)
from app.db.models.exercise import Equipment, ExerciseCategory


async def seed():
    async with AsyncSessionLocal() as db:
        user = User(
            name="Playwright User",
            id="person",
            email="test@example.test",
            google_id="test",
        )
        program = Program(user=user, name="Plan")
        workout = Workout(program=program, name="Test day", day_number=1)
        exercise = Exercise(
            name="Bench",
            equipment=Equipment.BARBELL,
            category=ExerciseCategory.STRENGTH,
        )
        item = WorkoutExercise(
            workout=workout, exercise=exercise, position=1, sets=2, reps=8
        )
        for sid, weight, reps in [("active", 42.5, 7), ("finished", 50, 8)]:
            session = WorkoutSession(
                id=sid,
                user=user,
                workout=workout,
                started_at=datetime(2026, 1, 1),
                finished_at=datetime(2026, 1, 1, 1) if sid == "finished" else None,
            )
            db.add(
                SessionSet(
                    session=session,
                    workout_exercise=item,
                    set_number=1,
                    completed=True,
                    weight_kg=weight,
                    reps_completed=reps,
                )
            )
        await db.commit()


asyncio.run(seed())
