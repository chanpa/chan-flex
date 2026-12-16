from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Exercise, OfficialProgram, Program, Workout, WorkoutExercise
from app.db.base import new_uuid
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from seed_exercise_definitions import DEFAULT_EXERCISES
from app.services.plan_mutations import PlanNotFound, PlanUnavailable
from app.services.user_writes import lock_user_writes

DEFAULT_EXERCISES_BY_NAME = {row["name"]: row for row in DEFAULT_EXERCISES}


async def follow_program(db: AsyncSession, user_id: str, listing_id: str) -> str:
    await lock_user_writes(db, user_id)
    existing = await ProgramRepository(db).get_followed_copy(user_id, listing_id)
    if existing is not None:
        await db.commit()
        return existing

    listing = await db.get(OfficialProgram, listing_id)
    if listing is None:
        raise PlanNotFound("Official Program not found")

    program = Program(
        id=new_uuid(),
        user_id=user_id,
        name=listing.name,
        description=listing.description,
        duration_weeks=listing.duration_weeks,
        progression=listing.progression,
        source_listing_id=listing.id,
        source_revision=listing.revision,
    )
    db.add(program)
    await db.flush()
    exercise_ids = await _resolve_exercise_ids(db, listing.workouts)
    for day, snapshot in enumerate(listing.workouts, 1):
        program_workout = Workout(
            program_id=program.id,
            name=snapshot["name"],
            day_number=day,
            notes=snapshot.get("notes"),
            exercises=[
                WorkoutExercise(
                    exercise_id=exercise_ids[row["name"]],
                    position=position,
                    sets=row.get("sets"),
                    reps=row.get("reps"),
                    rest_seconds=row.get("rest_seconds"),
                    notes=row.get("notes"),
                    targets=row.get("targets"),
                    measurement_units=row.get("measurement_units"),
                )
                for position, row in enumerate(snapshot["exercises"], 1)
            ],
        )
        db.add(program_workout)
    program_id = program.id
    await db.commit()
    return program_id


async def _resolve_exercise_ids(
    db: AsyncSession, workouts: list[dict]
) -> dict[str, str]:
    names = {row["name"] for workout in workouts for row in workout["exercises"]}
    exercise_ids = dict(
        (
            await db.execute(
                select(Exercise.name, Exercise.id).where(Exercise.name.in_(names))
            )
        ).all()
    )
    repository = ExerciseRepository(db)
    for name in sorted(names - exercise_ids.keys()):
        definition = DEFAULT_EXERCISES_BY_NAME.get(name)
        if definition is None:
            raise PlanUnavailable(f'The published Exercise "{name}" is unavailable.')
        data = {
            **definition,
            "muscles": [
                {"muscle": muscle, "role": role}
                for muscle, role in definition["muscles"]
            ],
        }
        exercise_id = await repository.create(data, user_id=None)
        if exercise_id is None:
            exercise_id = await db.scalar(
                select(Exercise.id).where(Exercise.name == name)
            )
        assert exercise_id is not None
        exercise_ids[name] = exercise_id
    return exercise_ids
