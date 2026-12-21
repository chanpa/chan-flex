"""Resolve a complete draft without flushing it or committing its parent."""

import json
from itertools import groupby

from app.db.models import Workout, WorkoutExercise
from app.repositories.exercise_repo import ExerciseRepository
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate
from app.services.cardio_targets import build_prescription, format_duration
from app.services.exercise_revisions import prescribed_exercise
from app.services.workout_copies import WorkoutCopies, revision
from app.services.workout_editing import check_selection, edit_prescription
from app.services.workout_publication import WorkoutPublications
from app.services.workout_views import prescribed_selection


def template_fields(copy: Workout):
    def choice(i, row):
        selected = prescribed_selection(row)
        fields = {
            key: str(getattr(row, key))
            for key in (
                "sets",
                "seconds",
                "reps",
                "side",
                "load_kg",
                "rest_seconds",
                "notes",
            )
            if getattr(row, key) is not None
        }
        fields.update(
            {
                key: format_duration(value) if key == "duration" else str(value)
                for key, value in (row.targets or {}).items()
            }
        )
        return {
            "selection": selected,
            "fields": {**fields, "exercise_id": row.exercise_id, "source": str(i)},
        }

    return [
        [choice(i, row) for i, row in group]
        for _, group in groupby(
            enumerate(copy.exercises), key=lambda pair: pair[1].position
        )
    ]


def edit_revision(workout: Workout) -> str:
    return f"{workout.role}-{revision(workout)}"


async def build_draft(
    db, user_id, fields, *, current: Workout | None = None
) -> Workout:
    values = WorkoutCreate.from_form(fields)
    workout = Workout(**values.model_dump(), exercises=[])
    positions = json.loads(fields.get("positions", "[]"))
    if not isinstance(positions, list):
        raise ValueError("Invalid positions.")
    source = []
    if fields.get("template_id", "").startswith("library-"):
        copy = await WorkoutCopies(db).from_library(
            user_id,
            fields["template_id"].removeprefix("library-"),
            fields.get("template_revision"),
        )
        workout.catalog_origin = copy.catalog_origin
        source = copy.exercises
    elif fields.get("template_id"):
        publications = WorkoutPublications(db, user_id)
        listing = await publications.public(fields["template_id"], lock=True)
        copy = await publications.template_copy(
            listing, fields.get("template_revision")
        )
        workout.catalog_origin = copy.catalog_origin
        source = copy.exercises
    retained = set()
    editing = current is not None and not fields.get("template_id")
    if editing:
        source = current.exercises
    for position, group in enumerate(positions, 1):
        if not isinstance(group, list) or not group:
            raise ValueError("Each position needs an Exercise.")
        for index, entry in enumerate(group):
            try:
                option = await _choice(db, user_id, source, entry)
            except ValueError as exc:
                raise ValueError(
                    f"Exercise {position}, choice {index + 1} · {exc}"
                ) from exc
            if editing and "source" in entry:
                option.id = source[int(entry["source"])].id
                if option.id in retained:
                    raise ValueError("An existing choice can only be used once.")
                retained.add(option.id)
            option.position = position
            option.option_index = index
            workout.exercises.append(option)
    return workout


async def _choice(db, user_id, source, entry):
    if not isinstance(entry, dict) or not all(
        isinstance(v, str) for v in entry.values()
    ):
        raise ValueError("Invalid choice.")
    values = WorkoutExerciseCreate.from_form(entry)
    option = WorkoutExercise(exercise_id=values.exercise_id, notes=values.notes)
    if "source" in entry:
        index = int(entry["source"])
        if (
            not 0 <= index < len(source)
            or source[index].exercise_id != values.exercise_id
        ):
            raise ValueError("Review this template again.")
        original = source[index]
        option.published_equipment = original.published_equipment
        option.targets = original.targets
        option.measurement_units = original.measurement_units
        if not option.reviewed_exercise:
            option.exercise = original.exercise
        exercise = prescribed_exercise(option)
        if (
            exercise.exercise_type.value == "cardio"
            and original.targets is None
            and original.sets is not None
        ):
            # Legacy sets have no equivalent Cardio target. Preserve them verbatim.
            for key in ("sets", "seconds", "reps", "rest_seconds", "side", "load_kg"):
                if getattr(values, key) != getattr(original, key):
                    raise ValueError(
                        "Replace this legacy Exercise to change its targets."
                    )
                setattr(option, key, getattr(original, key))
            if any(values.targets.values()):
                raise ValueError("Replace this legacy Exercise to change its targets.")
            return option
    else:
        exercise = await ExerciseRepository(db).get_by_id(values.exercise_id, user_id)
        if not exercise or exercise.is_archived:
            raise ValueError("Choose an available Exercise.")
        check_selection(exercise, values.exercise_revision)
        if exercise.revisions:
            details = exercise.revisions[-1]
            option.published_equipment = {
                "exercise": details,
                "requirements": details["requirements"],
            }
    strength = (values.sets, values.seconds, values.reps, values.rest_seconds)
    if exercise.exercise_type.value == "cardio":
        if (
            any(v is not None for v in (*strength, values.load_kg))
            or values.side != "together"
        ):
            raise ValueError("Use Cardio measurements only.")
    elif values.sets is None or (values.reps is None and values.seconds is None):
        raise ValueError("Enter sets and reps or seconds.")
    if any(v is not None and v > 2147483647 for v in strength):
        raise ValueError("Target too large.")
    edit_prescription(option, build_prescription(exercise, values))
    return option


def apply_choices(current: Workout, draft: Workout):
    """Keep retained occurrence IDs, including their links to Library options."""
    originals = {row.id: row for row in current.exercises}
    for choice in draft.exercises:
        if choice.id:
            row = originals.pop(choice.id)
        else:
            row = WorkoutExercise(
                exercise_id=choice.exercise_id,
                published_equipment=choice.published_equipment,
            )
            current.exercises.append(row)
        for key in (
            "position",
            "option_index",
            "sets",
            "reps",
            "seconds",
            "side",
            "load_kg",
            "rest_seconds",
            "notes",
            "targets",
            "measurement_units",
        ):
            setattr(row, key, getattr(choice, key))
    for row in originals.values():
        row.is_archived = True
