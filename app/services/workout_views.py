from collections.abc import Iterable

from app.db.models import Exercise, WorkoutExercise
from app.db.models.exercise import MuscleGroup, MuscleRole
from app.services.activity_types import activity_type_label
from app.services.cardio_targets import (
    TARGET_FIELDS,
    distance_unit,
    format_duration,
    is_cardio_prescription,
    target_measurements,
    target_rows,
)
from app.services.equipment import describe_requirements
from app.services.exercise_revisions import prescribed_exercise, official_id
from app.services.muscles import MUSCLE_ROLE_COLORS

MUSCLE_ROLE_PRIORITY = {
    MuscleRole.PRIMARY: 3,
    MuscleRole.SECONDARY: 2,
    MuscleRole.TERTIARY: 1,
}


def build_workout_muscle_colors(
    workout_exercises: Iterable[WorkoutExercise],
) -> dict[str, str]:
    """Return the muscle map colors for a workout detail page."""
    muscle_roles: dict[MuscleGroup, MuscleRole] = {}
    for workout_exercise in workout_exercises:
        for exercise_muscle in prescribed_exercise(workout_exercise).muscles:
            current_role = muscle_roles.get(exercise_muscle.muscle)
            if (
                current_role is None
                or MUSCLE_ROLE_PRIORITY[exercise_muscle.role]
                > MUSCLE_ROLE_PRIORITY[current_role]
            ):
                muscle_roles[exercise_muscle.muscle] = exercise_muscle.role

    muscle_colors = {
        muscle.value: MUSCLE_ROLE_COLORS.get(muscle_roles.get(muscle), "#ffffff")
        for muscle in MuscleGroup
    }
    return muscle_colors


def build_prescription_rows(
    workout_exercises: Iterable[WorkoutExercise],
) -> list[dict]:
    rows = []
    for workout_exercise in workout_exercises:
        exercise = prescribed_exercise(workout_exercise)
        cardio = is_cardio_prescription(workout_exercise)
        requirements = None
        if workout_exercise.published_equipment:
            requirements = describe_requirements(
                workout_exercise.published_equipment["requirements"]
            )
        elif exercise.requirements is not None:
            requirements = describe_requirements(exercise.requirements)
        rows.append(
            {
                "workout_exercise": workout_exercise,
                "exercise": exercise,
                "plank": _legacy_plank(workout_exercise),
                "requirements": requirements,
                "is_cardio": cardio,
                "activity_label": (
                    activity_type_label(exercise.activity_type)
                    if exercise.activity_type is not None
                    else "Activity not specified"
                ),
                "targets": target_rows(
                    workout_exercise.targets,
                    exercise.activity_type,
                    workout_exercise.measurement_units,
                )
                if cardio
                else [],
            }
        )
    return rows


def workout_exercise_selection(exercise: Exercise) -> dict:
    """Describe the selected Exercise for the Workout editor."""
    return {
        "id": exercise.id,
        "name": exercise.name,
        "private": exercise.is_shared is False,
        **({"author": exercise.public_author} if exercise.public_author else {}),
        **({"revision": exercise.revision_number} if exercise.revisions else {}),
        "exercise_type": exercise.exercise_type.value,
        **({"strength_unit": "seconds"} if exercise.strength_unit == "seconds" else {}),
        "target_measurements": [m.value for m in target_measurements(exercise)],
        "distance_unit": distance_unit(exercise) if exercise.activity_type else None,
    }


def _legacy_plank(row: WorkoutExercise) -> str | None:
    if (
        row.reps
        and row.exercise.is_shared
        and not row.exercise.created_by
        and row.exercise.name in ("Plank (legacy reps)", "Side Plank (legacy reps)")
    ):
        return row.exercise.name.removesuffix(" (legacy reps)")
    return None


def build_edit_exercise_form(row: WorkoutExercise):
    values = dict(row.targets or {})
    if "duration" in values:
        values["duration"] = format_duration(values["duration"])
    form = build_add_exercise_form(
        dict(
            values,
            edit_id=row.id,
            sets=row.sets,
            reps=row.reps,
            seconds=row.seconds,
            load_kg=row.load_kg,
            side=row.side,
            rest_seconds=row.rest_seconds,
            notes=row.notes,
        ),
        row,
    )
    if name := _legacy_plank(row):
        form["timed_plank"] = {
            "name": name,
            "id": official_id(name),
            "strength_unit": "seconds",
            "exercise_type": "strength",
        }
    return form


def build_add_exercise_form(
    form, selected_exercise: Exercise | WorkoutExercise | None
) -> dict | None:
    if form is None:
        return None
    selection = None
    if isinstance(selected_exercise, WorkoutExercise):
        row = selected_exercise
        selection = workout_exercise_selection(prescribed_exercise(row))
        selection["private"] = row.exercise.is_shared is False
        units = row.measurement_units
        if units is not None and (
            "distance" in units or "distance" in (row.targets or {})
        ):
            selection["distance_unit"] = units.get("distance")
    elif selected_exercise is not None:
        selection = workout_exercise_selection(selected_exercise)
    values = {
        name: str(form.get(name) if form.get(name) is not None else "")
        for name in (
            "sets",
            "reps",
            "seconds",
            "side",
            "load_kg",
            "rest_seconds",
            "notes",
            *TARGET_FIELDS,
        )
    }
    return {
        "values": values,
        "edit_id": form.get("edit_id"),
        "alternative_to": form.get("alternative_to"),
        "selected_json": selection,
    }
