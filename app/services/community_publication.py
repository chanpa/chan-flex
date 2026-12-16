from itertools import groupby

from app.db.models import Program, WorkoutExercise
from app.services.activity_types import Measurement, measurement_unit
from app.services.program_catalog import CatalogListing, available_choices


def snapshot_position(options: list[WorkoutExercise]) -> dict:
    first, *alternatives = [
        {
            "name": item.exercise.name,
            "sets": item.sets,
            "reps": item.reps,
            "rest_seconds": item.rest_seconds,
            "targets": item.targets,
            "measurement_units": {
                key: measurement_unit(Measurement(key), item.exercise.activity_type)
                for key in item.targets or {}
            }
            | (item.measurement_units or {})
            or None,
            "notes": item.notes or "",
            "equipment": item.exercise.equipment.value
            if item.exercise.equipment
            else None,
        }
        for item in options
    ]
    if alternatives:
        first["alternatives"] = alternatives
    return first


def snapshot_program(program: Program) -> dict:
    return {
        "name": program.name,
        "description": program.description or "",
        "progression": program.progression or "",
        "rest_days": program.rest_days,
        "duration_weeks": program.duration_weeks,
        "workouts": [
            {
                "name": workout.name,
                "day_number": workout.day_number,
                "notes": workout.notes or "",
                "exercises": [
                    snapshot_position(list(options))
                    for _, options in groupby(
                        workout.exercises, key=lambda row: row.position
                    )
                ],
            }
            for workout in program.workouts
            if not workout.is_archived
        ],
    }


def community_listing(publication):
    return CatalogListing(
        id=publication.id,
        name=publication.name,
        description=publication.description,
        source="community",
        author=publication.display_name,
        goals=tuple(publication.goals),
        experience=publication.experience,
        weekly_frequency=tuple(publication.weekly_frequency),
        duration_weeks=publication.duration_weeks,
        position_equipment=available_choices(publication.snapshot["workouts"]),
    )
