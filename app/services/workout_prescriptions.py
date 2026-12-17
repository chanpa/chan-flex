from app.db.models import Workout, WorkoutExercise
from app.db.models.official_program import published_positions
from app.services.cardio_results import cardio_measurement_rows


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
