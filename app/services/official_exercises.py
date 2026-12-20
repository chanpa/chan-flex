"""Install release Exercises inside the caller’s transaction."""

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Exercise
from app.db.models.exercise import ExerciseMuscle, ExerciseType
from app.repositories.exercise_repo import ExerciseRepository
from app.services.activity_types import exercise_supported_measurements


async def _correct(session, exercise, row):
    activity = row.get("activity_type")
    try:
        compatible = (
            exercise.exercise_type == row.get("exercise_type", ExerciseType.STRENGTH)
            and exercise.strength_unit == row.get("strength_unit", "reps")
            and exercise.activity_type == activity
            and exercise_supported_measurements(
                activity, exercise.supported_measurements
            )
            == exercise_supported_measurements(
                activity, row.get("supported_measurements")
            )
        )
    except ValueError:
        compatible = False
    if not compatible:
        raise RuntimeError(
            f"Incompatible type, activity or measurement for Official Exercise "
            f"{exercise.official_key!r} ({exercise.id}). Use a distinct key for a new movement or measurement."
        )

    for field in (
        "name",
        "category",
        "equipment",
        "requirements",
        "description",
        "instructions",
        "video_url",
    ):
        setattr(exercise, field, row.get(field))

    desired = {m["muscle"]: m["role"] for m in row["muscles"]}
    for assignment in exercise.muscles:
        if assignment.muscle in desired:
            assignment.role = desired.pop(assignment.muscle)
        else:
            await session.delete(assignment)
    for muscle, role in desired.items():
        exercise.muscles.append(ExerciseMuscle(muscle=muscle, role=role))


async def seed_exercises(session, exercises, *, additive=False):
    repository = ExerciseRepository(session)
    result = await session.scalars(
        select(Exercise)
        .options(selectinload(Exercise.muscles))
        .where(
            Exercise.official_key.is_not(None),
            Exercise.is_shared,
            ~Exercise.is_archived,
            Exercise.created_by.is_(None),
            Exercise.source_id.is_(None),
            Exercise.public_author.is_(None),
        )
    )
    installed = {exercise.official_key: exercise for exercise in result}
    added = 0
    for row in exercises:
        key = row["official_key"]
        if key in installed:
            if not additive:
                await _correct(session, installed[key], row)
            continue
        if await repository.create(row, user_id=None) is None:
            raise RuntimeError(
                f"Cannot install Official Exercise {key!r}. "
                f"Check its binding and reserved ID {row['id']} before retrying."
            )
        added += 1
    return added
