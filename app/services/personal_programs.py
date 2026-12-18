"""Install published Workouts on personal Programs within the caller's transaction."""

from dataclasses import asdict
from typing import Literal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Exercise, Program
from app.db.models.exercise import ExerciseType
from app.db.models.official_program import recommended_rest_days
from app.exercise_catalog import DEFAULT_EXERCISES_BY_NAME
from app.official_program_templates_v1 import ProgramTemplate
from app.repositories.exercise_repo import ExerciseRepository
from app.services.activity_types import exercise_supported_measurements
from app.services.plan_writes import PlanUnavailable
from app.services.program_catalog import CatalogListing
from app.services.published_workouts import (
    PublishedWorkout,
    build_workouts,
    prescribed_exercise_names,
    published_workouts,
)

type Source = Literal["official", "community", "sample"]


async def apply_listing(
    db: AsyncSession, program: Program, listing: CatalogListing
) -> None:
    snapshot = listing.snapshot
    program.name = snapshot["name"]
    program.description = snapshot["description"]
    program.duration_weeks = snapshot["duration_weeks"]
    program.progression = snapshot.get("progression")
    program.rest_days = snapshot.get("rest_days")
    db.add(program)
    await db.flush()
    await _install_workouts(
        db, [(program.id, published_workouts(snapshot))], listing.source
    )


async def add_samples(
    db: AsyncSession, owner_id: str, pending: dict[str, ProgramTemplate]
) -> None:
    plans = []
    for program_id, template in pending.items():
        db.add(
            Program(
                id=program_id,
                user_id=owner_id,
                name=template.name,
                description=template.description,
                progression=template.progression,
                rest_days=recommended_rest_days(template.key),
            )
        )
        plans.append((program_id, published_workouts(asdict(template))))
    await _install_workouts(db, plans, "sample")


async def _install_workouts(
    db: AsyncSession, plans: list[tuple[str, list[PublishedWorkout]]], source: Source
) -> None:
    names = set()
    for _, workouts in plans:
        names.update(prescribed_exercise_names(workouts))
    exercise_ids = await _resolve_exercise_ids(db, names, source)
    for program_id, workouts in plans:
        db.add_all(build_workouts(program_id, workouts, exercise_ids))


async def _resolve_exercise_ids(
    db: AsyncSession, names: set[str], source: Source
) -> dict[str, str]:
    if source == "sample":
        exercises = await db.execute(
            select(Exercise.name, Exercise.id).where(Exercise.name.in_(names))
        )
        exercise_ids = dict(exercises.all())
        if missing := names - exercise_ids.keys():
            raise PlanUnavailable(
                "Seed the exercise catalog first. Missing: "
                + ", ".join(sorted(missing))
            )
        return exercise_ids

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
        if source == "community" and name in existing:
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
