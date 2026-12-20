"""Install release Exercises inside the caller’s transaction."""

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, OfficialProgram, WorkoutListing
from app.db.models.exercise import ExerciseMuscle, ExerciseType
from app.repositories.exercise_repo import ExerciseRepository
from app.services.exercise_revisions import official_id
from app.services.personal_programs import validate_publication
from app.services.plan_writes import PlanUnavailable
from app.services.published_workouts import published_workouts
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


async def synchronize(session, exercises, *, retired=None):
    """Apply a complete release, including retirement and restoration."""
    exercises = list(exercises)
    added = await seed_exercises(session, exercises, retired=retired or {})
    await session.flush()
    identities = {row["id"]: row for row in exercises}
    names = {row["name"]: row for row in exercises}
    local_ids = set(
        await session.scalars(
            select(Exercise.id).where(
                Exercise.official_key.is_not(None), ~Exercise.is_archived
            )
        )
    )

    async def check(label, snapshot):
        options = []
        for workout in published_workouts(snapshot):
            for option in workout.options().values():
                # Earlier migrations flagged ambiguous legacy names. Check the
                # release still supplies the movement without rebinding them.
                if (
                    option.exercise
                    and option.exercise["id"] not in identities
                    and option.exercise["id"] not in local_ids
                ):
                    raise RuntimeError(
                        f"{label}: Official Exercise {option.name!r} is unavailable."
                    )
                if (
                    not option.exercise
                    and option.unresolved
                    and (official_id(option.name) in identities or option.name in names)
                ):
                    continue
                options.append(option)
        try:
            await validate_publication(
                session, options, "official", by_id=identities, by_name=names
            )
        except PlanUnavailable as exc:
            raise RuntimeError(f"{label}: {exc}") from exc

    for program in await session.scalars(select(OfficialProgram)):
        await check(f"Official Program {program.id}", {"workouts": program.workouts})
    current = select(WorkoutListing).filter_by(author_id=None, withdrawn=False)
    for listing in await session.scalars(current):
        await check(f"Official Workout {listing.id}", listing.snapshot)
    return added


async def seed_exercises(session, exercises, *, additive=False, retired=None):
    repository = ExerciseRepository(session)
    result = await session.scalars(
        select(Exercise)
        .options(selectinload(Exercise.muscles))
        .where(
            Exercise.official_key.is_not(None),
            Exercise.is_shared,
            Exercise.created_by.is_(None),
            Exercise.source_id.is_(None),
            Exercise.public_author.is_(None),
        )
    )
    installed = {exercise.official_key: exercise for exercise in result}
    if retired is not None:
        active = {row["official_key"] for row in exercises}
        missing = installed.keys() - active - retired.keys()
        if missing:
            raise RuntimeError(
                f"Missing Official Exercise {sorted(missing)}. Restore its key or declare retirement."
            )
        if active.intersection(retired):
            raise RuntimeError("Cannot retire an active Official Exercise")
        for key, exercise in installed.items():
            exercise.is_archived = key in retired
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
