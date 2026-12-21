from collections.abc import Iterable

from app.db.models import Exercise, Workout, WorkoutExercise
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
from app.services.workout_prescriptions import preferred_options
from app.services.muscles import MUSCLE_ROLE_COLORS
from app.services.published_workouts import PublishedWorkout

MUSCLE_ROLE_PRIORITY = {
    MuscleRole.PRIMARY: 3,
    MuscleRole.SECONDARY: 2,
    MuscleRole.TERTIARY: 1,
}


def workout_set_total(workout: Workout | PublishedWorkout) -> int | None:
    """Count each position once when every choice contributes the same sets."""
    if isinstance(workout, PublishedWorkout):
        counts = (
            (position, option.sets)
            for position, choices in enumerate(workout.positions)
            for option in choices
        )
    else:
        counts = ((row.position, row.sets) for row in workout.exercises)
    by_position = {}
    for position, sets in counts:
        if by_position.setdefault(position, sets) != sets:
            return None
    return sum(value or 0 for value in by_position.values()) or None


def personal_choices(
    workout: Workout, history: list[tuple[str, list[str]]], setup: str | None
) -> dict:
    first = {}
    groups = {
        row.id: first.setdefault(row.position, row.id) for row in workout.exercises
    }
    preferred = preferred_options(groups, history, workout.exercises, setup)
    selected = {
        row.position: row
        for row in workout.exercises
        if row.id == preferred.get(groups[row.id], groups[row.id])
    }
    muscles = muscle_map(
        (target.muscle, target.role)
        for row in selected.values()
        if not is_cardio_prescription(row)
        for target in prescribed_exercise(row).muscles
    )
    return {"selected_options": selected, **muscles}


def published_muscles(workout: PublishedWorkout) -> dict:
    return muscle_map(
        (MuscleGroup(muscle), MuscleRole(role))
        for choices in workout.positions
        for option in choices
        if option.exercise and option.exercise.get("exercise_type") != "cardio"
        for muscle, role in option.exercise.get("muscles", {}).items()
    )


def muscle_map(targets: Iterable[tuple[MuscleGroup, MuscleRole]]) -> dict:
    roles: dict[MuscleGroup, MuscleRole] = {}
    for muscle, role in targets:
        if (
            muscle not in roles
            or MUSCLE_ROLE_PRIORITY[role] > MUSCLE_ROLE_PRIORITY[roles[muscle]]
        ):
            roles[muscle] = role
    if not roles:
        return {}
    return {
        "muscle_colors": {
            muscle.value: MUSCLE_ROLE_COLORS.get(roles.get(muscle), "#ffffff")
            for muscle in MuscleGroup
        },
        "role_names": {
            role.value: sorted(m.value for m in roles if roles[m] == role)
            for role in MUSCLE_ROLE_PRIORITY
        },
    }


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
                "anatomy": {}
                if cardio
                else muscle_map(
                    (target.muscle, target.role) for target in exercise.muscles
                ),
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
        **(
            {"source": "Community" if exercise.created_by else "Official"}
            if exercise.is_shared and (exercise.official_key or exercise.created_by)
            else {}
        ),
        **({"author": exercise.public_author} if exercise.public_author else {}),
        **({"revision": exercise.revision_number} if exercise.revisions else {}),
        "exercise_type": exercise.exercise_type.value,
        **({"strength_unit": "seconds"} if exercise.strength_unit == "seconds" else {}),
        "target_measurements": [m.value for m in target_measurements(exercise)],
        "distance_unit": distance_unit(exercise) if exercise.activity_type else None,
    }


def prescribed_selection(row: WorkoutExercise) -> dict:
    selection = workout_exercise_selection(prescribed_exercise(row))
    units = row.measurement_units
    if units is not None and ("distance" in units or "distance" in (row.targets or {})):
        selection["distance_unit"] = units.get("distance")
    return selection


def _legacy_plank(row: WorkoutExercise) -> str | None:
    if row.reps and row.exercise.timed_replacement_id:
        for name in ("Plank", "Side Plank"):
            if row.exercise.timed_replacement_id == official_id(name):
                return name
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
        selection = prescribed_selection(row)
        selection["private"] = row.exercise.is_shared is False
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
