"""Validate authored Official Exercises before deriving seed selections."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)
from app.services.activity_types import supported_measurements
from app.services.equipment import EquipmentContext, valid_requirements

Text = Annotated[str, Field(min_length=1, pattern=r"^\S(?:[\s\S]*\S)?$")]


class Definition(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    key: Text
    name: Text = Field(max_length=100)
    description: Text | None
    instructions: Text | None
    video_url: str = Field(
        max_length=500, pattern=r"^(https://www\.youtube\.com/watch\?v=[\w-]+)?$"
    )
    requirements: list[str]
    equipment: Equipment | None
    muscles: list[tuple[MuscleGroup, MuscleRole]]


class Strength(Definition):
    exercise_type: Literal[ExerciseType.STRENGTH] = ExerciseType.STRENGTH
    strength_unit: Literal["reps", "seconds"] = "reps"
    equipment: Equipment
    category: ExerciseCategory

    @model_validator(mode="after")
    def classification(self):
        if self.category is ExerciseCategory.CARDIO:
            raise ValueError("Choose a strength category")
        if not any(role is MuscleRole.PRIMARY for _, role in self.muscles):
            raise ValueError("A primary muscle is required")
        if len({muscle for muscle, _ in self.muscles}) != len(self.muscles):
            raise ValueError("A muscle can have only one role")
        return self


class Cardio(Definition):
    exercise_type: Literal[ExerciseType.CARDIO]
    activity_type: ActivityType
    muscles: list = Field(max_length=0)
    supported_measurements: list[str] | None = None

    @model_validator(mode="after")
    def measurements(self):
        supported_measurements(self.activity_type, self.supported_measurements)
        return self


def validate_definition(row):
    if row.get("exercise_type") is ExerciseType.CARDIO:
        definition = Cardio.model_validate(row)
        activity = definition.activity_type.value
    else:
        definition = Strength.model_validate(row)
        activity = None
    # Ignore legacy form rules keyed by display name. Catalog names can change.
    category = definition.equipment.value if definition.equipment else None
    context = EquipmentContext("", category, activity)
    if not valid_requirements(definition.requirements, context):
        raise ValueError(f"{definition.key}: invalid equipment requirements")


def inventory(definitions):
    """Capture identity independently of display names and editable guidance."""
    signatures = {}
    for row in definitions:
        key = row["key"]
        if key in signatures:
            raise ValueError(f"Duplicate key {key!r}")
        if row.get("exercise_type") is ExerciseType.CARDIO:
            activity = row["activity_type"]
            measurements = supported_measurements(
                activity, row.get("supported_measurements")
            )
            signatures[key] = ":".join(
                [activity.value, *(m.value for m in measurements)]
            )
        else:
            signatures[key] = row.get("strength_unit", "reps")
    return signatures


def validate_release(previous, definitions, retired):
    current = inventory(definitions)
    for key in retired:
        if key in current or key not in previous:
            raise ValueError(f"Invalid retirement for {key!r}")
    for key, signature in previous.items():
        if key not in current and key not in retired:
            raise ValueError(
                f"Missing Official Exercise {key!r}. Restore its key or declare retirement."
            )
        if current.get(key, retired.get(key)) != signature:
            raise ValueError(
                f"Incompatible measurement or activity for {key!r}, expected {signature}"
            )
