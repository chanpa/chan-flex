from pydantic import BaseModel, Field, ValidationError


class WorkoutCreate(BaseModel):
    name: str
    notes: str | None = None

    @classmethod
    def from_form(cls, form):
        name = form.get("name", "").strip()
        if not name:
            raise ValueError("Name is required")
        return cls(name=name, notes=form.get("notes") or None)


class WorkoutExerciseCreate(BaseModel):
    exercise_id: str
    sets: int = Field(default=3, gt=0)
    reps: int = Field(default=10, gt=0)
    rest_seconds: int | None = Field(default=None, ge=0)
    notes: str | None = None

    @classmethod
    def from_form(cls, form):
        exercise_id = form.get("exercise_id", "").strip()
        if not exercise_id:
            raise ValueError("exercise_id is required")

        try:
            return cls(
                exercise_id=exercise_id,
                sets=form.get("sets") or 3,
                reps=form.get("reps") or 10,
                rest_seconds=form.get("rest_seconds") or None,
                notes=form.get("notes") or None,
            )
        except ValidationError as exc:
            raise ValueError("Sets, reps, and rest time must be valid numbers") from exc
