"""Copy published Workouts and preserve their prescriptions through training."""

from datetime import datetime
from itertools import groupby
from operator import itemgetter

from app.db.models import Workout, WorkoutExercise, WorkoutSession
from app.db.models.exercise import ActivityType
from app.db.models.official_program import published_positions
from app.services.activity_types import (
    Measurement,
    exercise_supported_measurements,
    measurement_unit,
)
from app.services.cardio_results import CardioOccurrence, cardio_measurement_rows

type Occurrence = dict[str, object]


def published_cardio_targets(option: dict) -> list[str]:
    """Only the current option's saved units can describe its targets."""
    rows = cardio_measurement_rows(
        option.get("targets") or {}, option.get("measurement_units") or {}
    )
    return [f"{row['label']} {row['display']}" for row in rows]


def _copied_units(option: dict) -> dict[str, str] | None:
    # None lets newly planned targets take their units from the Exercise at
    # publication. An empty mapping preserves a published option's unknown units.
    units = option.get("measurement_units")
    if units is None and option.get("targets") is not None:
        return {}
    return units


def prescribed_exercise_names(workouts: list[dict]) -> set[str]:
    return {
        row["name"]
        for workout in workouts
        for choices in published_positions(workout)
        for row in choices
    }


def build_workouts(
    program_id: str, workouts: list[dict], exercise_ids: dict[str, str]
) -> list[Workout]:
    return [
        Workout(
            program_id=program_id,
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
                    measurement_units=_copied_units(row),
                )
                for position, choices in enumerate(
                    published_positions(workout_snapshot), 1
                )
                for option_index, row in enumerate(choices)
            ],
        )
        for day, workout_snapshot in enumerate(workouts, 1)
    ]


def _snapshot_occurrence(row: WorkoutExercise) -> Occurrence:
    exercise = row.exercise
    activity_type = exercise.activity_type
    measurements = exercise_supported_measurements(
        activity_type, exercise.supported_measurements
    )
    if not measurements and row.targets is not None:
        measurements = (Measurement.DURATION,)
    return {
        "workout_exercise_id": row.id,
        "exercise_id": row.exercise_id,
        "position": row.position,
        "exercise_type": exercise.exercise_type.value,
        "activity_type": activity_type.value if activity_type is not None else None,
        "supported_measurements": [item.value for item in measurements] or None,
        "measurement_units": {
            item.value: measurement_unit(item, activity_type) for item in measurements
        }
        | (row.measurement_units or {})
        or None,
        "targets": dict(row.targets) if row.targets is not None else None,
        "sets": row.sets,
        "reps": row.reps,
        "rest_seconds": row.rest_seconds,
        "notes": row.notes,
    }


def capture_prescription(
    session: WorkoutSession, exercises: list[WorkoutExercise]
) -> None:
    session.exercise_order = []
    session.prescription = []
    pending = {}
    for _, group in groupby(exercises, key=lambda row: row.position):
        options = list(group)
        first = options[0]
        session.exercise_order.append(first.id)
        if len(options) == 1:
            session.prescription.append(_snapshot_occurrence(first))
        else:
            pending[first.id] = [
                _snapshot_occurrence(row) | {"name": row.exercise.name}
                for row in options
            ]
    session.pending_choices = pending or None


def prescribed_occurrences(session: WorkoutSession) -> dict[str, Occurrence]:
    """Starting facts by Workout Exercise ID, independent of performance order."""
    return {
        str(row["workout_exercise_id"]): row
        for row in session.prescription or ()
        if row.get("workout_exercise_id")
    }


def cardio_occurrences(session: WorkoutSession) -> dict[str, CardioOccurrence]:
    """Only snapshots with cardio targets represent manually recordable efforts."""
    return {
        occurrence_id: CardioOccurrence(
            exercise_id=row["exercise_id"],
            position=row.get("position", index),
            activity_type=ActivityType(row["activity_type"])
            if row.get("activity_type")
            else None,
            supported_measurements=tuple(row.get("supported_measurements") or ()),
            units=row.get("measurement_units") or {},
            targets=row["targets"],
            notes=row.get("notes"),
        )
        for index, (occurrence_id, row) in enumerate(
            prescribed_occurrences(session).items()
        )
        if row.get("exercise_type") == "cardio" and isinstance(row.get("targets"), dict)
    }


def pending_choices(session: WorkoutSession) -> dict[str, list[Occurrence]]:
    return {} if session.is_finished else (session.pending_choices or {})


def _pending_options(session: WorkoutSession):
    for group_id, options in (session.pending_choices or {}).items():
        for option in options:
            yield group_id, option


def references_occurrence(session: WorkoutSession, occurrence_id: str) -> bool:
    return (
        occurrence_id in (session.exercise_order or ())
        or occurrence_id in prescribed_occurrences(session)
        or any(
            occurrence_id in (group_id, option["workout_exercise_id"])
            for group_id, option in _pending_options(session)
        )
    )


def performance_order(session: WorkoutSession) -> list[str]:
    """Use saved order first. Older sessions may have only positions or sets."""
    positions = {
        key: row.get("position", index)
        for index, (key, row) in enumerate(prescribed_occurrences(session).items(), 1)
    }
    for key, option in _pending_options(session):
        positions[key] = option["position"]
    recorded = (
        (*session.sets, *session.cardio_results)
        if session.is_finished
        else session.sets
    )
    for item in recorded:
        positions.setdefault(item.workout_exercise_id, float("inf"))

    if session.exercise_order:
        # Keep recorded work visible even when a legacy order is incomplete.
        return list(dict.fromkeys([*session.exercise_order, *positions]))
    order = sorted(positions, key=positions.get)
    if not session.is_finished:
        return order

    # Finished Sessions predating saved order used the earliest logged set.
    times = {}
    for item in recorded:
        if item.completed_at:
            key = item.workout_exercise_id
            times[key] = min(times.get(key, datetime.max), item.completed_at)
    return sorted(order, key=lambda key: times.get(key, datetime.max))


def choose_occurrence(session: WorkoutSession, option_id: str) -> Occurrence | None:
    for group_id, option in _pending_options(session):
        if option["workout_exercise_id"] != option_id:
            continue
        occurrence = dict(option)
        del occurrence["name"]
        session.exercise_order = [
            option_id if key == group_id else key for key in performance_order(session)
        ]
        session.prescription = sorted(
            [*(session.prescription or []), occurrence], key=itemgetter("position")
        )
        pending = dict(session.pending_choices)
        del pending[group_id]
        session.pending_choices = pending or None
        return occurrence
    return None


def discard_pending_choices(session: WorkoutSession) -> None:
    if session.pending_choices:
        session.exercise_order = [
            key
            for key in performance_order(session)
            if key not in session.pending_choices
        ]
        session.pending_choices = None
