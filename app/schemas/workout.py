from collections.abc import Mapping
from dataclasses import dataclass

from pydantic import BaseModel, Field

from app.services.cardio_targets import TARGET_FIELDS


class WorkoutCreate(BaseModel):
    cover: int | None = None
    name: str
    notes: str | None = None

    @classmethod
    def from_form(cls, form):
        name = form.get("name", "").strip()
        if not name:
            raise ValueError("Name is required")
        if len(name) > 100:
            raise ValueError("Workout name must be at most 100 characters")
        cover = form.get("cover")
        if cover is not None and cover not in ("0", "1", "2", "3", "4", "5"):
            raise ValueError("Choose one of the six covers.")
        return cls(
            cover=int(cover) if cover else None,
            name=name,
            notes=form.get("notes") or None,
        )


class WorkoutExerciseCreate(BaseModel):
    exercise_id: str
    exercise_revision: str | None = None
    edit_id: str | None = None
    alternative_to: str | None = None
    sets: int | None = None
    reps: int | None = None
    seconds: int | None = None
    load_kg: float | None = None
    side: str = "together"
    rest_seconds: int | None = None
    notes: str | None = None
    targets: dict[str, str] = Field(default_factory=dict)

    @classmethod
    def from_form(cls, form):
        exercise_id = form.get("exercise_id", "").strip()
        if not exercise_id:
            raise ValueError("exercise_id is required")

        def optional_int(name: str) -> int | None:
            raw = form.get(name)
            if raw is None:
                return None
            text = str(raw).strip()
            if not text:
                return None
            return int(text)

        try:
            seconds = optional_int("seconds")
            load = float(form["load_kg"]) if form.get("load_kg") else None
            sets = optional_int("sets")
            reps = optional_int("reps")
            rest_seconds = optional_int("rest_seconds")
        except ValueError as exc:
            raise ValueError("Sets, reps, and rest time must be valid numbers") from exc

        notes = str(form.get("notes") or "").strip() or None
        return cls(
            exercise_id=exercise_id,
            exercise_revision=form.get("exercise_revision") or None,
            edit_id=form.get("edit_id") or None,
            alternative_to=form.get("alternative_to") or None,
            sets=sets,
            seconds=seconds,
            load_kg=load,
            side=form.get("side", "together"),
            reps=reps,
            rest_seconds=rest_seconds,
            notes=notes,
            targets={
                name: str(form.get(name)).strip()
                for name in TARGET_FIELDS
                if form.get(name) is not None
            },
        )


@dataclass(frozen=True)
class WorkoutSubmission:
    """Defer form errors until the locked plan has passed access checks."""

    form: Mapping[str, object] | None = None
    read_error: Exception | None = None

    def fields(self) -> Mapping[str, object]:
        if self.read_error is not None:
            raise self.read_error
        return self.form or {}
