from pydantic import BaseModel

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
