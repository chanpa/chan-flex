from collections.abc import Mapping

from pydantic import BaseModel, ValidationError

from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole


class MuscleSchema(BaseModel):
    muscle: MuscleGroup
    role: MuscleRole

    model_config = {"from_attributes": True}


class ExerciseResponse(BaseModel):
    id: str
    name: str
    description: str | None
    category: ExerciseCategory
    equipment: Equipment
    instructions: str | None
    video_url: str | None
    muscles: list[MuscleSchema]
    created_by: str | None

    model_config = {"from_attributes": True}


class ExerciseCreate(BaseModel):
    name: str
    description: str | None = None
    category: ExerciseCategory
    equipment: Equipment
    instructions: str | None = None
    video_url: str | None = None
    muscles: list[MuscleSchema]  # must include at least one primary muscle


class ExerciseListResponse(BaseModel):
    items: list[ExerciseResponse]
    total: int
    offset: int
    limit: int


def parse_exercise_form(form: Mapping[str, str]) -> tuple[ExerciseCreate | None, dict]:
    name = form.get("name", "").strip()
    muscles = []
    errors = {}

    if not name:
        errors["name"] = "Name is required"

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

    if not muscles and "muscles" not in errors:
        errors["muscles"] = "At least one muscle is required"
    elif muscles and not any(m.role == MuscleRole.PRIMARY for m in muscles):
        errors["muscles"] = "At least one primary muscle is required"

    if errors:
        return None, errors

    try:
        exercise = ExerciseCreate(
            name=name,
            description=form.get("description") or None,
            category=form.get("category", ""),
            equipment=form.get("equipment", ""),
            instructions=form.get("instructions") or None,
            video_url=form.get("video_url") or None,
            muscles=muscles,
        )
    except ValidationError as exc:
        for error in exc.errors():
            field = str(error["loc"][0])
            errors[field] = (
                "Select a valid value"
                if field in {"category", "equipment"}
                else "Invalid value"
            )
        return None, errors

    return exercise, {}
