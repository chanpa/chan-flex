from collections.abc import Iterable
from datetime import datetime
from typing import TypedDict

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    CardioResult,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.repositories.session_repo import SessionRepository, WorkoutExerciseAppearance
from app.services.activity_types import (
    MEASUREMENT_ORDER,
    Measurement,
    measurement_label,
)
from app.services.cardio_results import (
    CardioOccurrence,
    cardio_measurement_rows,
    cardio_occurrences,
    cardio_result_rows,
)
from app.services.cardio_targets import (
    format_duration,
    format_measurement_value,
    is_cardio_prescription,
)
from app.services.cardio_totals import cardio_totals
from app.services.timezones import local_datetime


class SessionExerciseGroup[SetRow](TypedDict):
    workout_exercise_id: str
    workout_exercise: WorkoutExercise | None
    sets: list[SetRow]


class FinishedSessionSetRow(TypedDict):
    set_number: int
    completed: bool
    weight_display: str
    reps_display: str
    notes: str | None


class ActiveSessionSetRow(TypedDict):
    set: SessionSet
    suggested_weight: float | None
    suggested_reps: int | None


class FinishedSessionTotals(TypedDict):
    completed_set_count: int
    total_reps: int
    duration_minutes: int | None
    volume_display: str | None
    cardio_duration_display: str | None
    cardio_distance_display: str | None
    cardio_calories_display: str | None


class SessionDetail(TypedDict):
    targets: dict[str, dict[str, object]]
    ws: WorkoutSession
    grouped: (
        list[SessionExerciseGroup[ActiveSessionSetRow]]
        | list[SessionExerciseGroup[SessionSet]]
        | list[SessionExerciseGroup[FinishedSessionSetRow]]
    )
    totals: FinishedSessionTotals | None
    prev_lookup: dict[tuple[str, int], SessionSet]
    comparisons: dict[str, list[dict[str, str]]]
    cardio_cards: dict[str, dict]


class WorkoutHistory:
    def __init__(self, db: AsyncSession):
        self.sessions = SessionRepository(db)

    async def workout_progress(self, workout: Workout, user_id: str) -> dict[str, dict]:
        appearances = await self.sessions.get_recent_workout_exercise_appearances(
            workout.id, user_id, [exercise.id for exercise in workout.exercises]
        )
        return _build_exercise_progress(appearances)

    async def workout_cardio_progress(
        self, workout: Workout, user_id: str, timezone_name: str
    ) -> dict[str, list[dict]]:
        recent = await self.sessions.get_recent_cardio_results(
            user_id,
            [row.id for row in workout.exercises if is_cardio_prescription(row)],
            limit=2,
        )
        return {
            occurrence_id: [
                {
                    "date": local_datetime(
                        result.session.finished_at, timezone_name
                    ).date(),
                    "rows": _historical_cardio_rows(result),
                    "notes": result.notes,
                }
                for result in efforts
            ]
            for occurrence_id, efforts in recent.items()
        }

    async def session_detail(
        self, session_id: str, user_id: str
    ) -> SessionDetail | None:
        session = await self.sessions.get_by_id(session_id, user_id)
        if session is None:
            return None

        previous = await self.sessions.get_last_completed_for_workout(
            workout_id=session.workout_id,
            user_id=user_id,
            exclude_session_id=session.id,
            before_finished_at=session.finished_at,
        )
        targets = {
            str(row["workout_exercise_id"]): row
            for row in session.prescription or []
            if row.get("workout_exercise_id")
        }
        grouped = (
            _finished_session_groups(session)
            if session.is_finished
            else _active_session_groups(session, previous, targets)
        )
        cardio = cardio_occurrences(session)
        pending = {} if session.is_finished else (session.pending_choices or {})
        if cardio or pending:
            occurrences = (
                await self.sessions.get_occurrences(list(cardio)) if cardio else {}
            )
            groups_by_id = {group["workout_exercise_id"]: group for group in grouped}
            groups_by_id.update(
                {
                    key: {
                        "workout_exercise_id": key,
                        "workout_exercise": occurrences.get(key),
                        "sets": [],
                    }
                    for key in (*cardio, *pending)
                }
            )
            grouped = [
                groups_by_id[key]
                for key in session.exercise_order or groups_by_id
                if key in groups_by_id
            ]
        previous_cardio = (
            {}
            if session.is_finished
            else await self.sessions.get_recent_cardio_results(user_id, list(cardio))
        )
        saved_cardio = {
            result.workout_exercise_id: result for result in session.cardio_results
        }
        return {
            "ws": session,
            "targets": targets,
            "grouped": grouped,
            "totals": _finished_session_totals(session)
            if session.is_finished
            else None,
            "prev_lookup": {
                (session_set.workout_exercise_id, session_set.set_number): session_set
                for session_set in (previous.sets if previous else [])
            },
            "comparisons": _build_session_comparisons(session, previous),
            "cardio_cards": {
                key: _cardio_card(
                    snapshot, saved_cardio.get(key), previous_cardio.get(key, [None])[0]
                )
                for key, snapshot in cardio.items()
            },
        }


def _historical_cardio_rows(result: CardioResult) -> list[dict[str, str]]:
    snapshot = cardio_occurrences(result.session).get(result.workout_exercise_id)
    return cardio_result_rows(result, snapshot)


def _cardio_card(
    snapshot: CardioOccurrence,
    result: CardioResult | None,
    previous: CardioResult | None,
) -> dict:
    units = snapshot.units
    targets = snapshot.targets
    fields = []
    actuals = result.actuals if result else {}
    for measurement in MEASUREMENT_ORDER:
        name = measurement.value
        if name not in snapshot.supported_measurements:
            continue
        value = actuals.get(name)
        fields.append(
            {
                "name": name,
                "label": measurement_label(measurement),
                "unit": units.get(name),
                "expanded": measurement in (Measurement.DURATION, Measurement.DISTANCE)
                or name in targets,
                "value": format_duration(value)
                if measurement is Measurement.DURATION and value is not None
                else value,
            }
        )
    return {
        "targets": cardio_measurement_rows(targets, units),
        "target_notes": snapshot.notes,
        "fields": fields,
        "result": result,
        "saved_rows": cardio_result_rows(result, snapshot) if result else [],
        "previous_rows": _historical_cardio_rows(previous) if previous else [],
        "previous_notes": previous.notes if previous else None,
    }


def _completed_sets(session_sets: Iterable[SessionSet], exercise_id: str):
    return [
        session_set
        for session_set in session_sets
        if session_set.workout_exercise_id == exercise_id
        and session_set.completed
        and session_set.reps_completed is not None
    ]


def _compare_exercise_sets(
    current_sets: list[SessionSet], previous_sets: list[SessionSet]
) -> list[dict[str, str]]:
    """Build the weight and total-rep comparison badges for two sessions."""
    if not current_sets or not previous_sets:
        return []

    items = []
    if all(s.weight_kg is not None for s in current_sets) and all(
        s.weight_kg is not None for s in previous_sets
    ):
        current_average = sum(s.weight_kg for s in current_sets) / len(current_sets)
        previous_average = sum(s.weight_kg for s in previous_sets) / len(previous_sets)
        change = current_average - previous_average
        direction = "up" if change > 0 else "down" if change < 0 else "same"
        label = f"Weight {direction} {abs(change):g} kg" if change else "Weight same"
        items.append({"label": label, "direction": direction})

    reps_change = sum(s.reps_completed for s in current_sets) - sum(
        s.reps_completed for s in previous_sets
    )
    direction = "up" if reps_change > 0 else "down" if reps_change < 0 else "same"
    label = f"Reps {direction} {abs(reps_change)}" if reps_change else "Reps same"
    items.append({"label": label, "direction": direction})
    return items


def _build_session_comparisons(
    current_session: WorkoutSession, previous_session: WorkoutSession | None
) -> dict[str, list[dict[str, str]]]:
    if not current_session.is_finished or previous_session is None:
        return {}

    exercise_ids = {s.workout_exercise_id for s in current_session.sets}
    comparisons = {}
    for exercise_id in exercise_ids:
        current_sets = _completed_sets(current_session.sets, exercise_id)
        previous_sets = _completed_sets(previous_session.sets, exercise_id)
        items = _compare_exercise_sets(current_sets, previous_sets)
        if items:
            comparisons[exercise_id] = items
    return comparisons


def _build_exercise_progress(
    appearances_by_exercise: dict[str, list[WorkoutExerciseAppearance]],
) -> dict[str, dict]:
    progress = {}
    for workout_exercise_id, appearances in appearances_by_exercise.items():
        latest = appearances[0]
        comparison = (
            _compare_exercise_sets(latest.sets, appearances[1].sets)
            if len(appearances) > 1
            else []
        )
        progress[workout_exercise_id] = {
            "date": latest.finished_at.strftime("%b %-d"),
            "summary": _summarize_sets(latest.sets),
            "comparison": {"items": comparison} if comparison else None,
        }
    return progress


def _summarize_sets(sets: list[SessionSet]) -> str:
    first = sets[0]
    if all(
        (session_set.weight_kg, session_set.reps_completed)
        == (first.weight_kg, first.reps_completed)
        for session_set in sets
    ):
        if first.weight_kg is not None:
            return f"{len(sets)} × {first.reps_completed} @ {first.weight_kg:g} kg"
        return f"{len(sets)} × {first.reps_completed} reps"

    summaries = [
        (
            f"{session_set.weight_kg:g} kg × {session_set.reps_completed}"
            if session_set.weight_kg is not None
            else f"{session_set.reps_completed} reps"
        )
        for session_set in sets[:3]
    ]
    if len(sets) > 3:
        summaries.append(f"+{len(sets) - 3} more")
    return " · ".join(summaries)


def _finished_session_totals(session: WorkoutSession) -> FinishedSessionTotals:
    completed_set_count = 0
    total_reps = 0
    volume_kg = 0.0
    for session_set in session.sets:
        if not session_set.completed:
            continue
        completed_set_count += 1
        reps = session_set.reps_completed
        if reps is not None:
            total_reps += reps
        if reps and session_set.weight_kg:
            volume_kg += session_set.weight_kg * reps

    cardio = cardio_totals([session])

    return {
        "completed_set_count": completed_set_count,
        "total_reps": total_reps,
        "duration_minutes": session.duration_minutes,
        "volume_display": f"{volume_kg:.0f}" if volume_kg > 0 else None,
        "cardio_duration_display": format_duration(cardio["duration"])
        if "duration" in cardio
        else None,
        "cardio_distance_display": format_measurement_value(
            Measurement.DISTANCE, cardio["distance"], "km"
        )
        if "distance" in cardio
        else None,
        "cardio_calories_display": format_measurement_value(
            Measurement.CALORIES, cardio["calories"], "kcal"
        )
        if "calories" in cardio
        else None,
    }


def _finished_session_groups(
    session: WorkoutSession,
) -> list[SessionExerciseGroup[FinishedSessionSetRow]]:
    return [
        {
            "workout_exercise_id": group["workout_exercise_id"],
            "workout_exercise": group["workout_exercise"],
            "sets": [
                {
                    "set_number": session_set.set_number,
                    "completed": session_set.completed,
                    "weight_display": _recorded_value_display(session_set.weight_kg),
                    "reps_display": _recorded_value_display(session_set.reps_completed),
                    "notes": session_set.notes,
                }
                for session_set in group["sets"]
            ],
        }
        for group in _group_session_sets(session)
    ]


def _active_session_groups(
    session: WorkoutSession,
    previous: WorkoutSession | None,
    targets: dict[str, dict[str, object]],
) -> list[SessionExerciseGroup[ActiveSessionSetRow]]:
    def prescribed_reps(row: WorkoutExercise | None) -> int | None:
        if row is None:
            return None
        reps = targets.get(row.id, {}).get("reps")
        return reps if isinstance(reps, int) else None

    previous_sets = {
        (session_set.workout_exercise_id, session_set.set_number): session_set
        for session_set in (previous.sets if previous else [])
    }
    groups = _group_session_sets(session)
    if session.exercise_order:
        exercise_positions = {
            exercise_id: position
            for position, exercise_id in enumerate(session.exercise_order)
        }
        groups.sort(
            key=lambda group: exercise_positions.get(
                group["workout_exercise_id"], float("inf")
            )
        )
    return [
        {
            "workout_exercise_id": group["workout_exercise_id"],
            "workout_exercise": group["workout_exercise"],
            "sets": [
                {
                    "set": session_set,
                    "suggested_weight": (
                        old.weight_kg
                        if (
                            old := previous_sets.get(
                                (
                                    session_set.workout_exercise_id,
                                    session_set.set_number,
                                )
                            )
                        )
                        is not None
                        else None
                    ),
                    "suggested_reps": (
                        old.reps_completed
                        if old is not None and old.reps_completed is not None
                        else prescribed_reps(group["workout_exercise"])
                    ),
                }
                for session_set in group["sets"]
            ],
        }
        for group in groups
    ]


def _recorded_value_display(value: int | float | None) -> str:
    return "—" if value is None else str(value)


def _group_session_sets(
    session: WorkoutSession,
) -> list[SessionExerciseGroup[SessionSet]]:
    """Group sets by exercise, preserving workout order or completion order."""
    grouped_by_id: dict[str, SessionExerciseGroup[SessionSet]] = {}
    for session_set in session.sets:
        exercise_id = session_set.workout_exercise_id
        if exercise_id not in grouped_by_id:
            grouped_by_id[exercise_id] = {
                "workout_exercise_id": exercise_id,
                "workout_exercise": session_set.workout_exercise,
                "sets": [],
            }
        grouped_by_id[exercise_id]["sets"].append(session_set)

    groups = list(grouped_by_id.values())
    if session.is_finished:
        if session.exercise_order:
            exercise_positions = {
                exercise_id: position
                for position, exercise_id in enumerate(session.exercise_order)
            }
            return sorted(
                groups,
                key=lambda group: exercise_positions.get(
                    group["workout_exercise_id"], float("inf")
                ),
            )
        return sorted(
            groups,
            key=lambda group: min(
                (s.completed_at for s in group["sets"] if s.completed_at),
                default=datetime.max,
            ),
        )
    return sorted(
        groups,
        key=lambda group: (
            group["workout_exercise"].position
            if group["workout_exercise"] is not None
            else float("inf")
        ),
    )
