"""Install published Workouts on personal Programs within the caller's transaction."""

from dataclasses import asdict
from typing import Literal

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, Program, Workout
from app.db.models.exercise import Equipment, ExerciseType
from app.db.models.official_program import recommended_rest_days
from app.exercise_catalog import DEFAULT_EXERCISES_BY_ID, DEFAULT_EXERCISES_BY_NAME
from app.official_program_templates_v1 import ProgramTemplate
from app.repositories.exercise_repo import ExerciseRepository
from app.services.activity_types import (
    DistanceUnit,
    MEASUREMENT_UNITS,
    exercise_supported_measurements,
)
from app.services.catalog_covers import listing_cover, uses_default_cover
from app.services.exercise_revisions import compatible, official_id, reviewed_exercise
from app.services.plan_writes import PlanUnavailable
from app.services.program_catalog import CatalogListing
from app.services.published_workouts import (
    PublishedWorkout,
    PublishedOption,
    build_workouts,
    published_workouts,
)

# Legacy labels outside the recording system (e.g. mi) describe targets only.
RECORDING_UNITS = set(MEASUREMENT_UNITS.values()) | {
    unit.value for unit in DistanceUnit
}

type Source = Literal["official", "community", "sample"]


async def apply_listing(
    db: AsyncSession,
    program: Program,
    listing: CatalogListing,
    previous: dict[str, Workout] | None = None,
) -> list[Workout]:
    snapshot = listing.snapshot
    if previous is None or not uses_default_cover(listing):
        program.cover = listing_cover(listing)
    program.name = snapshot["name"]
    program.description = snapshot["description"]
    program.duration_weeks = snapshot["duration_weeks"]
    program.progression = snapshot.get("progression")
    program.rest_days = snapshot.get("rest_days")
    db.add(program)
    await db.flush()
    workouts = published_workouts(
        snapshot,
        official_program_id=listing.id if listing.source == "official" else None,
    )
    return await _install_workouts(
        db, [(program.id, workouts)], listing.source, previous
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
    db: AsyncSession,
    plans: list[tuple[str, list[PublishedWorkout]]],
    source: Source,
    previous: dict[str, Workout] | None = None,
) -> list[Workout]:
    options = [
        option
        for _, workouts in plans
        for day in workouts
        for option in day.options().values()
    ]
    legacy = await validate_publication(db, options, source)
    installed = [
        workout
        for program_id, workouts in plans
        for workout in build_workouts(program_id, workouts, legacy, previous)
    ]
    db.add_all(installed)
    return installed


async def validate_publication(
    db: AsyncSession,
    options: list[PublishedOption],
    source: Source,
    *,
    by_id=DEFAULT_EXERCISES_BY_ID,
    by_name=DEFAULT_EXERCISES_BY_NAME,
) -> dict:
    """Resolve and verify all options before installing any personal copies."""
    for option in options:
        if option.unresolved:
            raise PlanUnavailable(
                f'The published Exercise "{option.name}" is unavailable.'
            )
    names = {option.name for option in options if not option.exercise}
    ids = await _resolve_exercise_ids(db, names, source, by_id, by_name)
    required = {option.exercise["id"] for option in options if option.exercise}
    reserved = {
        identity: by_id[identity]
        for identity in required
        if source == "official" and identity in by_id
    }
    keys = [definition["official_key"] for definition in reserved.values()]
    existing = {
        e.id: e
        for e in await db.scalars(
            select(Exercise)
            .options(selectinload(Exercise.muscles))
            .where(
                Exercise.is_shared,
                Exercise.id.in_(required | set(ids.values()))
                | Exercise.official_key.in_(keys),
            )
        )
    }
    bound = {e.official_key: e.id for e in existing.values() if e.official_key}
    resolved = {
        option.reference: option.exercise
        or reviewed_exercise(
            existing[ids[option.name]],
            published_name=option.name,
            published_equipment=option.saved_equipment,
        )
        for option in options
    }
    for option in options:
        details = resolved[option.reference]
        key = details["id"]
        definition = reserved.get(key)
        if definition:
            key = bound.get(definition["official_key"], key)
            if key not in existing:
                repository = ExerciseRepository(db)
                await repository.create(definition, user_id=None)
                if exercise := await repository.get_by_id(key):
                    existing[key] = exercise
            if key != details["id"]:
                resolved[option.reference] = {**details, "id": key}
        exercise = existing.get(key)
        validate_option(option, exercise, details, source, definition)
    return resolved


def validate_option(option, exercise, details, source, definition=None):
    if (
        not exercise
        or (definition and exercise.official_key != definition["official_key"])
        or exercise.is_archived
        or not compatible(exercise, details)
        or (
            option.sets
            and (exercise.strength_unit == "seconds") != (option.seconds is not None)
        )
        or (
            not option.exercise
            and option.saved_equipment is not None
            and (
                option.saved_equipment != details["equipment"]
                or option.saved_equipment not in {item.value for item in Equipment}
            )
        )
        or any(
            unit in RECORDING_UNITS and unit != details["units"].get(key)
            for key, unit in (option.measurement_units or {}).items()
        )
        or (source == "official" and exercise.created_by is not None)
        or (option.activity_type and option.activity_type != details["activity_type"])
        or (
            option.targets and not set(option.targets).issubset(details["measurements"])
        )
    ):
        raise PlanUnavailable(f'The published Exercise "{option.name}" is unavailable.')


async def _resolve_exercise_ids(
    db: AsyncSession, names: set[str], source: Source, by_id, by_name
) -> dict[str, str]:
    # A name alone cannot identify a Community publication.
    legacy_or_seed = and_(Exercise.is_shared, Exercise.source_id.is_(None))
    if source == "sample":
        exercises = await db.execute(
            select(Exercise.name, Exercise.id).where(
                legacy_or_seed,
                Exercise.created_by.is_(None),
                Exercise.official_key.is_not(None),
                Exercise.name.in_(names),
            )
        )
        exercise_ids = dict(exercises.all())
        if missing := names - exercise_ids.keys():
            raise PlanUnavailable(
                "Seed the exercise catalog first. Missing: "
                + ", ".join(sorted(missing))
            )
        return exercise_ids

    if not names:
        return {}
    candidates = {name: (name, f"{name} (Official)") for name in names}
    # Match the migration's Unicode case folding even on SQLite.
    folded = {alias.casefold() for aliases in candidates.values() for alias in aliases}
    shared_names = await db.scalars(select(Exercise.name).where(Exercise.is_shared))
    matching = [name for name in shared_names if name.casefold() in folded]
    # Legacy Official templates used the original names as permanent keys.
    definitions = {
        name: by_id.get(official_id(name)) or by_name.get(name)
        for name in names
        if source == "official"
    }
    keys = [row["official_key"] for row in definitions.values() if row]
    found = await db.scalars(
        select(Exercise).where(
            legacy_or_seed,
            Exercise.name.in_(matching) | Exercise.official_key.in_(keys),
        )
    )
    existing = list(found)
    bindings = {e.official_key: e for e in existing if e.official_key}
    exercise_ids = {}
    repository = ExerciseRepository(db)
    for name in sorted(names):
        if source == "community":
            matches = [e for e in existing if e.name.casefold() == name.casefold()]
            if len(matches) != 1:
                raise PlanUnavailable(
                    f'The published Exercise "{name}" is unavailable.'
                )
            exercise_ids[name] = matches[0].id
            continue
        definition = definitions[name]
        if definition:
            if bound := bindings.get(definition["official_key"]):
                if not _matches_seed(bound, definition):
                    raise PlanUnavailable(
                        f'The published Exercise "{name}" is unavailable.'
                    )
                exercise_ids[name] = bound.id
                continue
            aliases = {candidate.casefold() for candidate in candidates[name]}
            matches = [
                e
                for e in existing
                if e.name.casefold() in aliases and _matches_seed(e, definition)
            ]
            if len(matches) == 1:
                exercise_ids[name] = matches[0].id
            elif not matches:
                await repository.create(definition, user_id=None)
                created = await db.scalar(
                    select(Exercise).where(
                        Exercise.official_key == definition["official_key"],
                        legacy_or_seed,
                    )
                )
                if created and _matches_seed(created, definition):
                    exercise_ids[name] = created.id
        if name not in exercise_ids:
            raise PlanUnavailable(f'The published Exercise "{name}" is unavailable.')
    return exercise_ids


def _matches_seed(existing: Exercise, definition: dict) -> bool:
    activity = definition.get("activity_type")
    measurements = exercise_supported_measurements(
        activity, definition.get("supported_measurements")
    )
    return (
        existing.created_by is None
        and existing.public_author is None
        and existing.official_key in (None, definition["official_key"])
        and existing.exercise_type
        == definition.get("exercise_type", ExerciseType.STRENGTH)
        and existing.activity_type == activity
        and existing.strength_unit == definition.get("strength_unit", "reps")
        and existing.equipment == definition.get("equipment")
        and exercise_supported_measurements(
            existing.activity_type, existing.supported_measurements
        )
        == measurements
    )


async def retired_choice(db: AsyncSession, snapshot: dict) -> str | None:
    """Identify a retired movement using the Community revision's reviewed name."""
    retired = (
        await db.execute(
            select(Exercise.id, Exercise.name).where(
                Exercise.official_key.is_not(None),
                Exercise.is_shared,
                Exercise.is_archived,
            )
        )
    ).all()
    if retired:
        ids = {row.id for row in retired}
        names = {row.name.casefold() for row in retired}
        for workout in published_workouts(snapshot):
            for option in workout.options().values():
                if option.exercise:
                    if option.exercise["id"] in ids:
                        return option.name
                elif option.name.casefold() in names:
                    return option.name
    return None
