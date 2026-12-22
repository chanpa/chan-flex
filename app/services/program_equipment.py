"""Show which exercises a private equipment preference will select at start."""

from itertools import groupby
from operator import attrgetter

from app.db.models import Workout, WorkoutExercise
from app.services.cardio_targets import is_cardio_prescription, target_rows
from app.services.equipment import ITEMS, SETUPS, fits_setup
from app.services.exercise_revisions import prescribed_exercise
from app.services.workout_prescriptions import option_requirements, preferred_options


def _positions(workout: Workout):
    # Workout.exercises is ordered by position, then by option within a position.
    for _, options in groupby(workout.exercises, attrgetter("position")):
        yield list(options)


def uncovered_count(workout: Workout, setup: str) -> int:
    return sum(
        not any(fits_setup(setup, option_requirements(row)) for row in choices)
        for choices in _positions(workout)
    )


def _missing_items(row: WorkoutExercise, setup: str) -> str:
    required = option_requirements(row)
    if required is None:
        return "Requirements unknown"
    missing = required - SETUPS[setup]
    return " + ".join(label for key, label in ITEMS.items() if key in missing)


def setup_previews(
    workouts: list[Workout],
    history: list[tuple[str, list[str]]],
) -> dict:
    positions = [
        (workout.name, choices)
        for workout in workouts
        for choices in _positions(workout)
    ]
    options = [row for _, choices in positions for row in choices]
    groups = {row.id: choices[0].id for _, choices in positions for row in choices}
    by_id = {row.id: row for row in options}
    previews = {}
    for key, inventory in SETUPS.items():
        # Use the same defaults as Session start, including a compatible last choice.
        selected = preferred_options(groups, history, options, key)
        automatic = []
        missing = []
        for name, choices in positions:
            first = choices[0]
            if first.id not in selected:
                needs = dict.fromkeys(_missing_items(row, key) for row in choices)
                missing.append((name, first.prescribed_name, " or ".join(needs)))
            elif len(choices) > 1:
                choice = by_id[selected[first.id]]
                targets = (
                    target_rows(
                        choice.targets,
                        prescribed_exercise(choice).activity_type,
                        choice.measurement_units,
                    )
                    if is_cardio_prescription(choice)
                    else []
                )
                automatic.append((name, choice, targets))
        previews[key] = {
            "total": len(positions),
            "covered": len(selected),
            "automatic": automatic,
            "missing": missing,
            "equipment": [label for item, label in ITEMS.items() if item in inventory],
        }
    return previews
