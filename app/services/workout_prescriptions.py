from app.db.models import Workout, WorkoutExercise
from app.db.models.official_program import published_positions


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
                    measurement_units=row.get("measurement_units"),
                )
                for position, choices in enumerate(
                    published_positions(workout_snapshot), 1
                )
                for option_index, row in enumerate(choices)
            ],
        )
        for day, workout_snapshot in enumerate(workouts, 1)
    ]
