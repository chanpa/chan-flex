"""Install release Exercises inside the caller’s transaction."""

from sqlalchemy import select

from app.db.models import Exercise
from app.repositories.exercise_repo import ExerciseRepository


async def seed_exercises(session, exercises):
    repository = ExerciseRepository(session)
    installed = set(
        await session.scalars(
            select(Exercise.official_key).where(
                Exercise.official_key.is_not(None),
                Exercise.is_shared,
                ~Exercise.is_archived,
                Exercise.created_by.is_(None),
                Exercise.source_id.is_(None),
                Exercise.public_author.is_(None),
            )
        )
    )
    added = 0
    for row in exercises:
        key = row["official_key"]
        if key in installed:
            continue
        if await repository.create(row, user_id=None) is None:
            raise RuntimeError(
                f"Cannot install Official Exercise {key!r}. "
                f"Check its binding and reserved ID {row['id']} before retrying."
            )
        added += 1
    return added
