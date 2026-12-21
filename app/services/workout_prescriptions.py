"""Preserve Workout Session prescriptions through training."""

from datetime import datetime
from itertools import groupby
from operator import itemgetter
from uuid import uuid4

from app.db.models import WorkoutExercise, WorkoutSession
from app.db.models.exercise import ActivityType
from app.services.activity_types import (
    Measurement,
    exercise_supported_measurements,
    measurement_unit,
)
from app.services.cardio_results import CardioOccurrence
from app.services.equipment import (
    SETUPS,
    EquipmentContext,
    fits_setup,
    valid_requirements,
)
from app.services.exercise_revisions import prescribed_exercise

type Occurrence = dict[str, object]


def _snapshot_occurrence(row: WorkoutExercise) -> Occurrence:
    exercise = prescribed_exercise(row)
    activity_type = exercise.activity_type
    measurements = exercise_supported_measurements(
        activity_type, exercise.supported_measurements
    )
    if not measurements and row.targets is not None:
        measurements = (Measurement.DURATION,)
    return {
        "workout_exercise_id": row.id,
        "exercise_id": row.exercise_id,
        "is_shared": row.exercise.is_shared,
        "name": row.prescribed_name,
        **({"exercise": row.reviewed_exercise} if row.reviewed_exercise else {}),
        "position": row.position,
        "exercise_type": exercise.exercise_type.value,
        "activity_type": activity_type.value if activity_type is not None else None,
        "supported_measurements": [item.value for item in measurements] or None,
        **(
            {"target_units": row.measurement_units}
            if row.measurement_units is not None
            else {}
        ),
        "measurement_units": {
            item.value: measurement_unit(item, activity_type) for item in measurements
        }
        | (row.reviewed_exercise or {}).get("units", {})
        or None,
        "targets": dict(row.targets) if row.targets is not None else None,
        "sets": row.sets,
        "reps": row.reps,
        **({"seconds": row.seconds} if row.seconds else {}),
        **({"side": row.side} if row.side != "together" else {}),
        **({"load_kg": row.load_kg} if row.load_kg is not None else {}),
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
            pending[first.id] = [_snapshot_occurrence(row) for row in options]
    session.pending_choices = pending or None


def current_selection_id(session: WorkoutSession, occurrence_id: str) -> str | None:
    return prescribed_occurrences(session).get(occurrence_id, {}).get("selection_id")


def prescribed_occurrences(session: WorkoutSession) -> dict[str, Occurrence]:
    """Starting facts by Workout Exercise ID, independent of performance order."""
    return {
        str(row["workout_exercise_id"]): {"position": index, **row}
        for index, row in enumerate(session.prescription or (), 1)
        if row.get("workout_exercise_id")
    }


def cardio_occurrences(session: WorkoutSession) -> dict[str, CardioOccurrence]:
    """Only snapshots with cardio targets represent manually recordable efforts."""
    return {
        occurrence_id: CardioOccurrence(
            exercise_id=row["exercise_id"],
            position=row["position"],
            activity_type=ActivityType(row["activity_type"])
            if row.get("activity_type")
            else None,
            supported_measurements=tuple(row.get("supported_measurements") or ()),
            units=row.get("measurement_units") or {},
            target_units=row.get("target_units", row.get("measurement_units") or {}),
            targets=row["targets"],
            notes=row.get("notes"),
        )
        for occurrence_id, row in prescribed_occurrences(session).items()
        if row.get("exercise_type") == "cardio" and isinstance(row.get("targets"), dict)
    }


def pending_choices(session: WorkoutSession) -> dict[str, list[Occurrence]]:
    selected = prescribed_occurrences(session)
    return {
        key: options
        for key, options in (session.pending_choices or {}).items()
        if key not in selected and not session.is_finished
    }


def performed(session: WorkoutSession) -> set[str]:
    return {row.workout_exercise_id for row in session.sets if row.completed} | {
        result.workout_exercise_id for result in session.cardio_results
    }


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
    """Use saved order first, then captured positions and recorded work."""
    positions = {
        key: row["position"] for key, row in prescribed_occurrences(session).items()
    }
    for key, option in _pending_options(session):
        positions[key] = option["position"]
    recorded = (*session.sets, *session.cardio_results)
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


def _requirements(row: WorkoutExercise) -> frozenset[str] | None:
    if row.published_equipment is not None:
        items = row.published_equipment["requirements"]
        return frozenset(items) if items is not None else None
    items = row.exercise.requirements
    if valid_requirements(items, EquipmentContext.from_exercise(row.exercise)):
        return frozenset(items)
    return None


def setup_coverage(workouts):
    """Count a position once when at least one reviewed option fits."""
    positions = {}
    for workout in workouts:
        for option in workout.exercises:
            key = (workout.id, option.position)
            positions.setdefault(key, []).append(_requirements(option))
    return {
        setup: sum(
            any(fits_setup(setup, items) for items in choices)
            for choices in positions.values()
        )
        for setup in SETUPS
    }


def preselect_choices(
    session: WorkoutSession,
    history: list[tuple[str, list[str]]],
    exercises: list[WorkoutExercise],
    setup: str | None,
) -> None:
    groups = {
        option["workout_exercise_id"]: key for key, option in _pending_options(session)
    }
    for option in preferred_options(groups, history, exercises, setup).values():
        choose_occurrence(session, option, preselected=True)


def preferred_options(
    groups: dict[str, str],
    history: list[tuple[str, list[str]]],
    exercises: list[WorkoutExercise],
    setup: str | None,
) -> dict[str, str]:
    """Resolve each alternative group for both the preview and Session."""
    defaults = {}
    compatible = set()
    if setup:
        for row in exercises:
            if row.id not in groups:
                continue
            if fits_setup(setup, _requirements(row)):
                compatible.add(row.id)
                defaults.setdefault(groups[row.id], row.id)

    unresolved = set(groups.values())
    for key, siblings in history:
        if not unresolved:
            break
        # The latest performed option may have been removed. Its captured
        # siblings still identify the group and prevent reviving an older choice.
        for sibling in siblings:
            group = groups.get(sibling)
            if group in unresolved:
                unresolved.remove(group)
                if groups.get(key) == group and (not setup or key in compatible):
                    defaults[group] = key
                break
    return defaults


def choose_occurrence(
    session: WorkoutSession,
    option_id: str,
    previous_id: str | None = None,
    *,
    preselected: bool = False,
) -> Occurrence | None:
    for group_id, option in _pending_options(session):
        if option["workout_exercise_id"] != option_id:
            continue
        selected = prescribed_occurrences(session)
        current = group_id if group_id in selected else None
        if (
            current != previous_id
            or current == option_id
            or current in performed(session)
        ):
            return None
        selected.pop(current, None)
        occurrence = dict(option)
        occurrence["selection_id"] = str(uuid4())
        occurrence["alternative_ids"] = [
            row["workout_exercise_id"] for row in session.pending_choices[group_id]
        ]
        if preselected:
            occurrence["preselected"] = True
        session.exercise_order = [
            option_id if key == group_id else key for key in performance_order(session)
        ]
        session.prescription = sorted(
            [*selected.values(), occurrence], key=itemgetter("position")
        )
        pending = dict(session.pending_choices)
        pending[option_id] = pending.pop(group_id)
        session.pending_choices = pending or None
        return occurrence
    return None


def discard_pending_choices(
    session: WorkoutSession, recorded_timer: str | None
) -> None:
    if session.pending_choices:
        unresolved = set(pending_choices(session))
        completed = performed(session)
        for row in session.prescription or []:
            key = row["workout_exercise_id"]
            if (
                (row.get("remembered") or row.get("preselected"))
                and key not in completed
                and key != recorded_timer
            ):
                unresolved.add(key)
        session.exercise_order = [
            key for key in performance_order(session) if key not in unresolved
        ]
        session.sets = [
            row for row in session.sets if row.workout_exercise_id not in unresolved
        ]
        session.prescription = [
            row
            for row in session.prescription
            if row["workout_exercise_id"] not in unresolved
        ]
        session.pending_choices = None
