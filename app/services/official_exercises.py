"""Install release Exercises inside the caller’s transaction."""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, OfficialProgram, WorkoutListing
from app.db.models.exercise import ExerciseMuscle, ExerciseType
from app.repositories.exercise_repo import ExerciseRepository
from app.services.exercise_revisions import official_id, reviewed_exercise
from app.services.personal_programs import validate_option
from app.services.plan_writes import PlanUnavailable
from app.services.published_workouts import published_workouts
from app.services.activity_types import exercise_supported_measurements


@dataclass
class CatalogCounts:
    added: int = 0
    updated: int = 0
    archived: int = 0
    restored: int = 0
    unchanged: int = 0

    def __str__(self):
        return " ".join(f"{key}={value}" for key, value in vars(self).items())


async def _correct(session, exercise, row, preview):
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

    changed = False
    for field in (
        "name",
        "category",
        "equipment",
        "requirements",
        "description",
        "instructions",
        "video_url",
    ):
        if getattr(exercise, field) != row.get(field):
            changed = True
            if not preview:
                setattr(exercise, field, row.get(field))

    desired = {m["muscle"]: m["role"] for m in row["muscles"]}
    if desired == {m.muscle: m.role for m in exercise.muscles}:
        return changed
    if preview:
        return True
    for assignment in exercise.muscles:
        if assignment.muscle in desired:
            assignment.role = desired.pop(assignment.muscle)
        else:
            await session.delete(assignment)
    for muscle, role in desired.items():
        exercise.muscles.append(ExerciseMuscle(muscle=muscle, role=role))
    return True


async def synchronize(session, exercises, *, retired=None, preview=False):
    """Check all current Official choices against the projected active catalog."""
    exercises = list(exercises)
    installed = await _installed(session)
    counts = await _seed(
        session, exercises, installed, retired=retired or {}, preview=preview
    )
    keys = {exercise.id: key for key, exercise in installed.items()}
    keys.update({official_id(key): key for key in retired or {}})
    identities = {}
    names = {}
    for row in exercises:
        values = {
            "exercise_type": ExerciseType.STRENGTH,
            "strength_unit": "reps",
            **row,
        }
        if bound := installed.get(row["official_key"]):
            values["id"] = bound.id
        values["muscles"] = [ExerciseMuscle(**m) for m in row["muscles"]]
        exercise = Exercise(**values)
        identities[row["id"]] = identities[exercise.id] = exercise
        names[exercise.name] = exercise

    def check(label, snapshot):
        for workout in published_workouts(snapshot):
            for option in workout.options().values():
                if option.exercise:
                    exercise = identities.get(option.exercise["id"])
                else:
                    exercise = identities.get(official_id(option.name)) or names.get(
                        option.name
                    )
                if not exercise or (option.exercise and option.unresolved):
                    key = option.name
                    if option.exercise:
                        key = keys.get(option.exercise["id"], option.exercise["id"])
                    raise RuntimeError(
                        f"{label}: Official Exercise {key!r} is unavailable."
                    )
                # Earlier migrations flagged ambiguous legacy names. Check the
                # release still supplies the movement without rebinding them.
                if option.unresolved:
                    continue
                details = option.exercise or reviewed_exercise(
                    exercise,
                    published_name=option.name,
                    published_equipment=option.saved_equipment,
                )
                try:
                    validate_option(option, exercise, details, "official")
                except PlanUnavailable as exc:
                    raise RuntimeError(
                        f"{label}: {exercise.official_key!r}: {exc}"
                    ) from exc

    for program in await session.scalars(select(OfficialProgram)):
        check(f"Official Program {program.id}", {"workouts": program.workouts})
    current = select(WorkoutListing).filter_by(author_id=None, withdrawn=False)
    for listing in await session.scalars(current):
        check(f"Official Workout {listing.id}", listing.snapshot)
    return counts


async def seed_exercises(session, exercises, *, additive=False):
    counts = await _seed(
        session, list(exercises), await _installed(session), additive=additive
    )
    return counts.added


async def _installed(session):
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
    return {exercise.official_key: exercise for exercise in result}


async def _seed(
    session, exercises, installed, *, additive=False, retired=None, preview=False
):
    repository = ExerciseRepository(session)
    missing_rows = [row for row in exercises if row["official_key"] not in installed]
    conflicts = (
        await session.execute(
            select(Exercise.id, Exercise.official_key).where(
                Exercise.id.in_([r["id"] for r in missing_rows])
                | Exercise.official_key.in_([r["official_key"] for r in missing_rows])
            )
        )
    ).all()
    occupied = {row.id for row in conflicts}
    blocked_keys = {row.official_key for row in conflicts}
    counts = CatalogCounts()
    if retired is not None:
        active = {row["official_key"] for row in exercises}
        missing = installed.keys() - active - retired.keys()
        if missing:
            raise RuntimeError(
                f"Missing Official Exercise {sorted(missing)}. Restore its key or declare retirement."
            )
        if overlap := active.intersection(retired):
            raise RuntimeError(
                f"Cannot retire an active Official Exercise {sorted(overlap)}"
            )
        for key, exercise in installed.items():
            if key in retired:
                if exercise.is_archived:
                    counts.unchanged += 1
                else:
                    counts.archived += 1
                    if not preview:
                        exercise.is_archived = True
    for row in exercises:
        key = row["official_key"]
        if key in installed:
            if not additive:
                exercise = installed[key]
                changed = await _correct(session, exercise, row, preview)
                if retired is not None and exercise.is_archived:
                    counts.restored += 1
                    if not preview:
                        exercise.is_archived = False
                elif changed:
                    counts.updated += 1
                else:
                    counts.unchanged += 1
            continue
        if (
            row["id"] in occupied
            or key in blocked_keys
            or (not preview and await repository.create(row, user_id=None) is None)
        ):
            raise RuntimeError(
                f"Cannot install Official Exercise {key!r}. "
                f"Check its binding and reserved ID {row['id']} before retrying."
            )
        counts.added += 1
    return counts
