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
from app.services.activity_types import normalize_measurements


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
    category: ExerciseCategory | None = None
    equipment: Equipment | None = None
    activity_type: ActivityType | None = None
    supported_measurements: list[str] | None = None
    instructions: str | None = None
    video_url: str | None = None
    muscles: list[MuscleSchema] = []  # strength requires at least one primary


class ExerciseListResponse(BaseModel):
    items: list[ExerciseResponse]
    total: int
    offset: int
    limit: int


def _selected_measurement_values(form: Mapping[str, str]) -> list[str]:
    getlist = getattr(form, "getlist", None)
    if getlist is not None:
        return list(getlist("measurements"))
    value = form.get("measurements")
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value] if value else []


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
    supported_measurements = None

    if exercise_type is ExerciseType.STRENGTH:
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

        if activity_type is ActivityType.OTHER:
            try:
                selected = normalize_measurements(_selected_measurement_values(form))
                supported_measurements = [m.value for m in selected]
                if not supported_measurements:
                    supported_measurements = ["duration"]
            except ValueError:
                errors["measurements"] = "Select valid measurements"

    if errors:
        return None, errors

    try:
        exercise = ExerciseCreate(
            name=name,
            description=form.get("description") or None,
            exercise_type=exercise_type,
            category=category,
            equipment=equipment,
            activity_type=activity_type,
            supported_measurements=supported_measurements,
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

    return exercise, {}
