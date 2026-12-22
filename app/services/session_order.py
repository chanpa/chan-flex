"""Active Session order. Mutations run under the Session write lock."""

from app.db.models import WorkoutSession
from app.services.workout_prescriptions import (
    cardio_occurrences,
    pending_choices,
    performance_order,
)


class CompletedExerciseMoved(Exception):
    pass


def _completed_ids(session: WorkoutSession, logged: str | None = None) -> set[str]:
    # A new Cardio result may still be pending in the transaction.
    recorded = {
        row.workout_exercise_id for row in (*session.sets, *session.cardio_results)
    }
    if logged is not None:
        recorded.add(logged)
    unfinished = {row.workout_exercise_id for row in session.sets if not row.completed}
    return recorded - unfinished


def completion_positions(session: WorkoutSession) -> dict[str, int]:
    """Index within the locked suffix, independent of remaining choices and drags."""
    complete = _completed_ids(session)
    ordered = (key for key in performance_order(session) if key in complete)
    return {key: index for index, key in enumerate(ordered)}


def place_after_log(session: WorkoutSession, occurrence_id: str) -> int | None:
    """Only a newly completed occurrence joins the end of the locked suffix."""
    complete = _completed_ids(session, occurrence_id)
    if occurrence_id not in complete:
        return None
    order = performance_order(session)
    order.remove(occurrence_id)
    session.exercise_order = [*order, occurrence_id]
    return len(complete) - 1


def reopen(session: WorkoutSession, occurrence_id: str, previous_index: int) -> None:
    """Return a completed exercise to its old place among unfinished exercises."""
    completed = _completed_ids(session)
    if occurrence_id not in completed:
        return
    order = performance_order(session)
    index = min(previous_index, len(order) - len(completed))
    order.remove(occurrence_id)
    order.insert(index, occurrence_id)
    session.exercise_order = order


def reorder(session: WorkoutSession, exercise_ids: list[str]) -> None:
    occurrences = {
        row.workout_exercise_id for row in (*session.sets, *session.cardio_results)
    }
    occurrences.update(cardio_occurrences(session))
    occurrences.update(pending_choices(session))
    if len(exercise_ids) != len(occurrences) or set(exercise_ids) != occurrences:
        raise ValueError("Order must contain each Session Exercise exactly once.")

    completed = list(completion_positions(session))
    if completed and exercise_ids[-len(completed) :] != completed:
        raise CompletedExerciseMoved(
            "Completed Exercise cards cannot be moved and must remain last."
        )
    session.exercise_order = exercise_ids
