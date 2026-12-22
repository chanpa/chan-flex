from typing import Literal

from pydantic import BaseModel, Field, ValidationError, field_validator


class SessionSetLog(BaseModel):
    timer_revision: int = Field(default=0, ge=0)
    weight_kg: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    duration_seconds: int | None = Field(default=None, gt=0)
    reps_completed: int | None = Field(default=None, ge=0)
    notes: str | None = None

    @field_validator("weight_kg", "reps_completed", mode="before")
    @classmethod
    def empty_string_is_none(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @classmethod
    def from_form(cls, form):
        try:
            return cls(
                timer_revision=form.get("timer_revision", 0),
                weight_kg=form.get("weight_kg"),
                duration_seconds=int(form["duration_seconds"])
                if form.get("duration_seconds")
                else None,
                reps_completed=form.get("reps_completed"),
                notes=form.get("notes") or None,
            )
        except ValidationError as exc:
            raise ValueError("Invalid set values") from exc


class UndoResult(BaseModel):
    result_id: str
    previous_index: int = Field(ge=0)
    selection_id: str | None = None


class SessionExerciseOrder(BaseModel):
    exercise_ids: list[str]


class CardioTimerChange(BaseModel):
    selection_id: str | None = None
    action: Literal["start", "pause", "resume", "stop"]
    revision: int = Field(strict=True, ge=0)
    preparation: int = Field(default=3, strict=True, ge=0, le=3600)
