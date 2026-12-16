from app.db.models import Program
from app.services.program_catalog import CatalogListing


def snapshot_program(program: Program) -> dict:
    return {
        "name": program.name,
        "description": program.description or "",
        "progression": program.progression or "",
        "duration_weeks": program.duration_weeks,
        "workouts": [
            {
                "name": workout.name,
                "day_number": workout.day_number,
                "notes": workout.notes or "",
                "exercises": [
                    {
                        "name": item.exercise.name,
                        "sets": item.sets,
                        "reps": item.reps,
                        "rest_seconds": item.rest_seconds,
                        "targets": item.targets,
                        "measurement_units": item.measurement_units,
                        "notes": item.notes or "",
                        "equipment": item.exercise.equipment.value
                        if item.exercise.equipment
                        else None,
                    }
                    for item in workout.exercises
                ],
            }
            for workout in program.available_workouts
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
        equipment=frozenset(
            item["equipment"]
            for workout in publication.snapshot["workouts"]
            for item in workout["exercises"]
            if item.get("equipment")
        ),
        duration_weeks=publication.duration_weeks,
        equipment_known=all(
            item.get("equipment") is not None
            for workout in publication.snapshot["workouts"]
            for item in workout["exercises"]
        ),
    )
