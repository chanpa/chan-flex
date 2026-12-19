"""Portable, immutable Exercise details for a reviewed option."""

import hashlib
import json
from uuid import NAMESPACE_URL, uuid5

from app.db.models import Exercise, WorkoutExercise
from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseMuscle,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)
from app.services.activity_types import (
    Measurement,
    exercise_supported_measurements,
    measurement_unit,
)


def measurements(exercise: Exercise) -> list[str]:
    return [
        item.value
        for item in exercise_supported_measurements(
            exercise.activity_type, exercise.supported_measurements
        )
    ] or (
        [exercise.strength_unit or "reps"]
        if exercise.exercise_type.value == "strength"
        else ["duration"]
    )


def reviewed_exercise(
    exercise: Exercise,
    *,
    listing_id: str | None = None,
    author: str | None = None,
    published_name: str | None = None,
    published_equipment: str | None = None,
) -> dict:
    supported = measurements(exercise)
    details = {
        "id": listing_id or exercise.id,
        "name": published_name or exercise.name,
        "instructions": exercise.instructions,
        "description": exercise.description,
        "video_url": exercise.video_url,
        "exercise_type": exercise.exercise_type.value,
        "category": exercise.category.value if exercise.category else None,
        "activity_type": exercise.activity_type.value
        if exercise.activity_type
        else None,
        "equipment": exercise.equipment.value
        if exercise.equipment
        else published_equipment,
        "requirements": exercise.requirements,
        "measurements": supported,
        "units": {
            key: measurement_unit(Measurement(key), exercise.activity_type)
            for key in supported
            if key not in ("seconds", "reps")
        },
        "muscles": {m.muscle.value: m.role.value for m in exercise.muscles},
    }
    if author or exercise.public_author:
        details["author"] = author or exercise.public_author
    details["revision"] = hashlib.sha256(
        json.dumps(details, sort_keys=True).encode()
    ).hexdigest()
    return details


def official_id(name: str) -> str:
    """Reserve the initial seed identity even on databases seeded after upgrade."""
    if name in ("Plank", "Side Plank"):
        return str(uuid5(NAMESPACE_URL, f"chan-flex/exercises/v2/{name}"))
    return str(uuid5(NAMESPACE_URL, f"chan-flex/exercises/v1/{name}"))


def compatible(exercise: Exercise, details: dict) -> bool:
    activity = exercise.activity_type
    return (
        exercise.exercise_type.value == details["exercise_type"]
        and (activity.value if activity else None) == details["activity_type"]
        and measurements(exercise) == details["measurements"]
    )


def prescribed_exercise(row: WorkoutExercise) -> Exercise:
    """Read the reviewed classification without modifying the live catalog row."""
    details = row.reviewed_exercise
    if not details:
        return row.exercise
    activity = details["activity_type"]
    return Exercise(
        id=row.exercise_id,
        name=details["name"],
        strength_unit="seconds" if details["measurements"] == ["seconds"] else "reps",
        public_author=details.get("author"),
        exercise_type=ExerciseType(details["exercise_type"]),
        category=ExerciseCategory(details["category"]) if details["category"] else None,
        equipment=Equipment(details["equipment"]) if details["equipment"] else None,
        activity_type=ActivityType(activity) if activity else None,
        supported_measurements=details["measurements"] if activity else None,
        muscles=[
            ExerciseMuscle(muscle=MuscleGroup(key), role=MuscleRole(role))
            for key, role in details["muscles"].items()
        ],
    )
