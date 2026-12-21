from collections.abc import Mapping

from pydantic import BaseModel, ValidationError

from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)
from app.services.activity_types import (
    store_supported_measurements,
    supported_measurements,
)
from app.services.equipment import EquipmentContext, parse_requirements


class MuscleSchema(BaseModel):
    muscle: MuscleGroup
    role: MuscleRole

    model_config = {"from_attributes": True}


class ExerciseResponse(BaseModel):
    id: str
    name: str
    description: str | None
    exercise_type: ExerciseType
    category: ExerciseCategory | None
    equipment: Equipment | None
    requirements: list[str] | None
    activity_type: ActivityType | None
    supported_measurements: list[str] | None
    instructions: str | None
    video_url: str | None
    muscles: list[MuscleSchema]
    created_by: str | None

    model_config = {"from_attributes": True}


class ExerciseCreate(BaseModel):
    name: str
    description: str | None = None
    exercise_type: ExerciseType = ExerciseType.STRENGTH
    strength_unit: str = "reps"
    category: ExerciseCategory | None = None
    equipment: Equipment | None = None
    requirements: list[str] | None = None
    activity_type: ActivityType | None = None
    supported_measurements: list[str] | None = None
    instructions: str | None = None
    video_url: str | None = None
    muscles: list[MuscleSchema] = []  # strength requires at least one primary


def selected_values(form: Mapping[str, str], key: str) -> list[str]:
    getlist = getattr(form, "getlist", None)
    if getlist is not None:
        return list(getlist(key))
    value = form.get(key)
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value] if value else []


def video_url_error(value: str | None) -> str | None:
    if len(value or "") > 500:
        return "Video URL must be at most 500 characters"
    return None


def parse_exercise_form(form: Mapping[str, str]) -> tuple[ExerciseCreate | None, dict]:
    name = form.get("name", "").strip()
    errors = {}

    if not name:
        errors["name"] = "Name is required"

    exercise_type_value = (
        form.get("exercise_type") or ExerciseType.STRENGTH.value
    ).strip()
    try:
        exercise_type = ExerciseType(exercise_type_value)
    except ValueError:
        exercise_type = ExerciseType.STRENGTH
        errors["exercise_type"] = "Select a valid exercise type"

    muscles = []
    category = form.get("category") or None
    equipment = form.get("equipment") or None
    activity_type = None
    measurement_selection = None

    unit = "reps"
    if exercise_type is ExerciseType.STRENGTH:
        unit = form.get("strength_unit", "reps")
        if unit not in ("seconds", "reps"):
            errors["strength_unit"] = "Select reps or seconds."
        index = 0
        while f"muscles[{index}][muscle]" in form:
            try:
                muscles.append(
                    MuscleSchema(
                        muscle=form[f"muscles[{index}][muscle]"],
                        role=form.get(f"muscles[{index}][role]", ""),
                    )
                )
            except ValidationError:
                errors["muscles"] = "Select a valid muscle and role"
            index += 1

        if not category:
            errors["category"] = "Select a valid value"
        if not equipment:
            errors["equipment"] = "Select a valid value"

        if not muscles and "muscles" not in errors:
            errors["muscles"] = "At least one muscle is required"
        elif len({m.muscle for m in muscles}) != len(muscles):
            errors["muscles"] = "Select each muscle once"
        elif muscles and not any(m.role == MuscleRole.PRIMARY for m in muscles):
            errors["muscles"] = "At least one primary muscle is required"
    else:
        muscles = []
        category = None
        activity_type_value = (form.get("activity_type") or "").strip()
        if not activity_type_value:
            errors["activity_type"] = "Select an activity type"
        else:
            try:
                activity_type = ActivityType(activity_type_value)
            except ValueError:
                errors["activity_type"] = "Select a valid activity type"

        selected = [
            value.strip()
            for value in selected_values(form, "measurements")
            if value.strip()
        ]
        if activity_type is not None:
            if len(selected) != len(set(selected)):
                errors["measurements"] = "Select each measurement once"
            elif activity_type is ActivityType.OTHER:
                try:
                    measurement_selection = store_supported_measurements(
                        activity_type, selected
                    )
                except ValueError:
                    errors["measurements"] = "Select valid measurements"
            elif selected:
                try:
                    supported_measurements(activity_type, selected)
                except ValueError:
                    errors["measurements"] = (
                        "Measurement is not supported by this activity type"
                    )

    if errors:
        return None, errors

    try:
        exercise = ExerciseCreate(
            name=name,
            description=form.get("description") or None,
            exercise_type=exercise_type,
            category=category,
            strength_unit=unit,
            equipment=equipment,
            activity_type=activity_type,
            supported_measurements=measurement_selection,
            instructions=form.get("instructions") or None,
            video_url=form.get("video_url") or None,
            muscles=muscles,
        )
    except ValidationError as exc:
        for error in exc.errors():
            field = str(error["loc"][0])
            if field in {"category", "equipment"}:
                errors[field] = "Select a valid value"
            elif field == "activity_type":
                errors[field] = "Select a valid activity type"
            elif field == "supported_measurements":
                errors[field] = "Select valid measurements"
            else:
                errors[field] = "Invalid value"
        return None, errors

    try:
        exercise.requirements = parse_requirements(
            selected_values(form, "requirements"),
            EquipmentContext(
                name, equipment, activity_type.value if activity_type else None
            ),
        )
    except ValueError as exc:
        errors["requirements"] = str(exc)
    if len(name) > 100:
        errors["name"] = "Name must be at most 100 characters"
    if message := video_url_error(exercise.video_url):
        errors["video_url"] = message
    return exercise, errors
