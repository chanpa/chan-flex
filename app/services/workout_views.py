from collections.abc import Iterable
from datetime import datetime

from app.db.models import WorkoutExercise
from app.db.models.exercise import MuscleGroup, MuscleRole
from app.db.models.session import SessionSet, WorkoutSession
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
        for exercise_muscle in workout_exercise.exercise.muscles:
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


def _completed_sets(session_sets: Iterable[SessionSet], exercise_id: str):
    return [
        session_set
        for session_set in session_sets
        if session_set.workout_exercise_id == exercise_id
        and session_set.completed
        and session_set.reps_completed is not None
    ]


def compare_exercise_sets(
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


def build_session_comparisons(
    current_session: WorkoutSession, previous_session: WorkoutSession | None
) -> dict[str, list[dict[str, str]]]:
    if not current_session.is_finished or previous_session is None:
        return {}

    exercise_ids = {s.workout_exercise_id for s in current_session.sets}
    comparisons = {}
    for exercise_id in exercise_ids:
        current_sets = _completed_sets(current_session.sets, exercise_id)
        previous_sets = _completed_sets(previous_session.sets, exercise_id)
        items = compare_exercise_sets(current_sets, previous_sets)
        if items:
            comparisons[exercise_id] = items
    return comparisons


def build_exercise_progress(
    workout_exercises: Iterable[WorkoutExercise],
    sessions: Iterable[WorkoutSession],
) -> dict[str, dict]:
    """Build each exercise's latest-session summary and prior-session comparison."""
    completed_sessions = [session for session in sessions if session.finished_at]
    progress = {}

    for workout_exercise in workout_exercises:
        history = []
        for session in completed_sessions:
            sets = sorted(
                _completed_sets(session.sets, workout_exercise.id),
                key=lambda session_set: session_set.set_number,
            )
            if not sets:
                continue

            weighted = all(session_set.weight_kg is not None for session_set in sets)
            if all(
                (session_set.weight_kg, session_set.reps_completed)
                == (sets[0].weight_kg, sets[0].reps_completed)
                for session_set in sets
            ):
                if weighted:
                    weight = f"{sets[0].weight_kg:g}"
                    summary = f"{len(sets)} × {sets[0].reps_completed} @ {weight} kg"
                else:
                    summary = f"{len(sets)} × {sets[0].reps_completed} reps"
            else:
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
                summary = " · ".join(summaries)

            history.append(
                {
                    "sets": sets,
                    "date": session.finished_at.strftime("%b %-d"),
                    "summary": summary,
                }
            )

        if not history:
            continue

        latest = history[0]
        previous_items = (
            compare_exercise_sets(latest["sets"], history[1]["sets"])
            if len(history) > 1
            else []
        )
        progress[workout_exercise.id] = {
            "date": latest["date"],
            "summary": latest["summary"],
            "comparison": {"items": previous_items} if previous_items else None,
        }

    return progress


def group_session_sets(session: WorkoutSession):
    """Group sets by exercise, preserving workout order or completion order."""
    grouped_by_id = {}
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
