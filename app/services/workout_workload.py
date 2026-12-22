"""Workload and estimated time for both personal and published prescriptions."""

from collections.abc import Iterator

from app.db.models import Workout, WorkoutExercise
from app.services.published_workouts import PublishedOption, PublishedWorkout


def _options(
    workout: Workout | PublishedWorkout,
) -> Iterator[tuple[int, WorkoutExercise | PublishedOption]]:
    if isinstance(workout, PublishedWorkout):
        for position, choices in enumerate(workout.positions):
            for option in choices:
                yield position, option
    else:
        for row in workout.exercises:
            yield row.position, row


def workout_set_total(workout: Workout | PublishedWorkout) -> int | None:
    """Count each position once when every choice contributes the same sets."""
    by_position = {}
    for position, option in _options(workout):
        if by_position.setdefault(position, option.sets) != option.sets:
            return None
    return sum(value or 0 for value in by_position.values()) or None


def _seconds(option: WorkoutExercise | PublishedOption) -> float | None:
    if option.targets is not None:
        return option.targets.get("duration")
    if not option.sets or not (option.seconds or option.reps):
        return None
    # Allow a minute for setup, four seconds per rep, and one rest per set.
    sides = 2 if option.side == "separate" else 1
    effort = option.seconds or (option.reps or 0) * 4
    return 60 + (sides * effort + (option.rest_seconds or 0)) * option.sets


def workout_facts(workout: Workout | PublishedWorkout) -> tuple[str, int | None]:
    """Use shared workload totals and estimate time from each first choice."""
    positions: dict[int, tuple[int, float | None]] = {}
    estimates: dict[int, float] = {}
    has_cardio = False
    varies = False
    can_estimate = True
    for position, option in _options(workout):
        seconds = _seconds(option)
        if option.targets is not None:
            has_cardio = True
            workload = (0, seconds or 0)
        else:
            workload = (option.sets or 0, None)
        if positions.setdefault(position, workload) != workload:
            varies = True
        if seconds:
            estimates.setdefault(position, seconds)
        else:
            can_estimate = False

    estimate = None
    if estimates and can_estimate:
        estimate = max(1, int(sum(estimates.values()) / 60 + 0.5))
    if varies:
        return "Varies by choice", estimate

    parts = []
    sets = sum(count for count, _ in positions.values())
    if sets:
        parts.append(f"{sets} set" + ("s" if sets != 1 else ""))
    duration = sum(seconds or 0 for _, seconds in positions.values())
    if duration:
        minutes, seconds = divmod(duration, 60)
        parts.append(
            " ".join(
                f"{value:g} {unit}"
                for value, unit in ((minutes, "min"), (seconds, "s"))
                if value
            )
        )
    elif has_cardio:
        parts.append("No duration target")

    return " · ".join(parts) or "No targets", estimate
