from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import new_uuid
from app.db.models import Exercise, Program
from app.db.models.exercise import ExerciseType
from app.exercise_catalog import DEFAULT_EXERCISES_BY_NAME
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.services.activity_types import exercise_supported_measurements
from app.services.plan_writes import PlanUnavailable
from app.services.program_catalog import ProgramCatalog
from app.services.published_workouts import (
    build_workouts,
    prescribed_exercise_names,
    published_workouts,
)
from app.services.user_writes import lock_user_writes


async def follow_program(db: AsyncSession, user_id: str, listing_id: str) -> str:
    await lock_user_writes(db, user_id)
    listing = await ProgramCatalog(db).public_listing(listing_id, for_update=True)
    if listing.is_author(user_id):
        if listing.community.original_program_id is None:
            raise PlanUnavailable("The original Program is unavailable.")
        return listing.community.original_program_id

    existing = await ProgramRepository(db).get_followed_copy(user_id, listing.key)
    if existing is not None:
        await db.commit()
        return existing

    program = Program(
        id=new_uuid(),
        user_id=user_id,
        **listing.key.copy_fields,
        source_revision=listing.revision,
    )
    db.add(program)
    await apply_prescription(
        db, program, listing.snapshot, community=listing.community is not None
    )
    program_id = program.id
    await db.commit()
    return program_id


async def apply_prescription(
    db: AsyncSession, program: Program, snapshot: dict, *, community: bool
):
    program.name = snapshot["name"]
    program.description = snapshot["description"]
    program.duration_weeks = snapshot["duration_weeks"]
    program.progression = snapshot.get("progression")
    program.rest_days = snapshot.get("rest_days")
    await db.flush()
    workouts = published_workouts(snapshot)
    names = prescribed_exercise_names(workouts)
    exercise_ids = await _resolve_exercise_ids(db, names, community=community)
    db.add_all(build_workouts(program.id, workouts, exercise_ids))


async def _resolve_exercise_ids(
    db: AsyncSession, names: set[str], *, community: bool
) -> dict[str, str]:
    candidates = {name: (name, f"{name} (Official)") for name in names}
    found = await db.scalars(
        select(Exercise).where(
            Exercise.name.in_(
                {candidate for options in candidates.values() for candidate in options}
            )
        )
    )
    existing = {exercise.name: exercise for exercise in found}
    exercise_ids = {}
    repository = ExerciseRepository(db)
    for name in sorted(names):
        if community and name in existing:
            exercise_ids[name] = existing[name].id
            continue
        definition = DEFAULT_EXERCISES_BY_NAME.get(name)
        if definition is not None:
            for candidate in candidates[name]:
                exercise_id = await _resolve_exercise(
                    repository, definition, candidate, existing.get(candidate)
                )
                if exercise_id is not None:
                    exercise_ids[name] = exercise_id
                    break
        if name not in exercise_ids:
            raise PlanUnavailable(f'The published Exercise "{name}" is unavailable.')
    return exercise_ids


async def _resolve_exercise(
    repository: ExerciseRepository,
    definition: dict,
    name: str,
    existing: Exercise | None,
) -> str | None:
    if existing is None:
        exercise_id = await repository.create(
            {**definition, "name": name}, user_id=None
        )
        if exercise_id is not None:
            return exercise_id
        existing = await repository.session.scalar(
            select(Exercise).where(Exercise.name == name)
        )

    activity = definition.get("activity_type")
    measurements = exercise_supported_measurements(
        activity, definition.get("supported_measurements")
    )
    if (
        existing is not None
        and existing.created_by is None
        and existing.exercise_type
        == definition.get("exercise_type", ExerciseType.STRENGTH)
        and existing.activity_type == activity
        and existing.equipment == definition.get("equipment")
        and exercise_supported_measurements(
            existing.activity_type, existing.supported_measurements
        )
        == measurements
    ):
        return existing.id
    return None
