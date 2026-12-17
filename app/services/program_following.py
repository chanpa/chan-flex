from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import new_uuid
from app.db.models import (
    CommunityProgram,
    Exercise,
    OfficialProgram,
    Program,
    Workout,
    WorkoutExercise,
)
from app.db.models.exercise import ExerciseType
from app.db.models.official_program import published_positions
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.services.activity_types import exercise_supported_measurements
from app.services.plan_mutations import PlanNotFound, PlanUnavailable
from app.services.user_writes import lock_user_writes
from seed_exercise_definitions import DEFAULT_EXERCISES

DEFAULT_EXERCISES_BY_NAME = {row["name"]: row for row in DEFAULT_EXERCISES}


async def follow_program(db: AsyncSession, user_id: str, listing_id: str) -> str:
    await lock_user_writes(db, user_id)
    listing = await db.get(OfficialProgram, listing_id)
    community = False
    if listing is None:
        listing = await db.get(CommunityProgram, listing_id)
        community = listing is not None
    if listing is None or (community and listing.withdrawn):
        raise PlanNotFound("Program not found")
    if isinstance(listing, CommunityProgram) and listing.author_id == user_id:
        if listing.source_program_id is None:
            raise PlanUnavailable("The original Program is unavailable.")
        return listing.source_program_id

    existing = await ProgramRepository(db).get_followed_copy(user_id, listing_id)
    existing = existing or await ProgramRepository(db).get_followed_community_copy(
        user_id, listing_id
    )
    if existing is not None:
        await db.commit()
        return existing

    snapshot = (
        listing.snapshot
        if community
        else {
            "name": listing.name,
            "description": listing.description,
            "progression": listing.progression,
            "rest_days": listing.rest_days,
            "duration_weeks": listing.duration_weeks,
            "workouts": listing.workouts,
        }
    )

    program = Program(
        id=new_uuid(),
        user_id=user_id,
        source_listing_id=None if community else listing.id,
        source_community_id=listing.id if community else None,
        source_revision=listing.revision,
    )
    db.add(program)
    await apply_prescription(db, program, snapshot, community=community)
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
    exercise_ids = await _resolve_exercise_ids(
        db, snapshot["workouts"], community=community
    )
    for day, workout_snapshot in enumerate(snapshot["workouts"], 1):
        program_workout = Workout(
            program_id=program.id,
            name=workout_snapshot["name"],
            day_number=day,
            notes=workout_snapshot.get("notes"),
            exercises=[
                WorkoutExercise(
                    exercise_id=exercise_ids[row["name"]],
                    position=position,
                    option_index=option_index,
                    sets=row.get("sets"),
                    reps=row.get("reps"),
                    rest_seconds=row.get("rest_seconds"),
                    notes=row.get("notes"),
                    targets=row.get("targets"),
                    measurement_units=row.get("measurement_units"),
                )
                for position, choices in enumerate(
                    published_positions(workout_snapshot), 1
                )
                for option_index, row in enumerate(choices)
            ],
        )
        db.add(program_workout)


async def _resolve_exercise_ids(
    db: AsyncSession, workouts: list[dict], *, community: bool
) -> dict[str, str]:
    names = {
        row["name"]
        for workout in workouts
        for choices in published_positions(workout)
        for row in choices
    }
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
            {
                **definition,
                "name": name,
                "muscles": [
                    {"muscle": muscle, "role": role}
                    for muscle, role in definition["muscles"]
                ],
            },
            user_id=None,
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
