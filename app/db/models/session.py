from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Literal, TypedDict

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, new_uuid
from app.db.models import Workout, WorkoutExercise

if TYPE_CHECKING:
    from app.db.models.user import User


class CardioTimerState(TypedDict):
    state: Literal["running", "paused", "stopped"]
    revision: int
    elapsed_ms: int
    started_ms: int | None


class WorkoutSession(Base):
    """A user performing a specific workout on a specific date."""

    __tablename__ = "workout_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    workout_id: Mapped[str] = mapped_column(ForeignKey("workouts.id"), nullable=False)
    workout_name: Mapped[str | None] = mapped_column(String(100))
    workout_role: Mapped[str | None] = mapped_column(
        String(16),
        default=lambda context: (
            "regular"
            if context.get_current_parameters().get("program_run_id")
            else None
        ),
    )
    program_run_id: Mapped[str | None] = mapped_column(
        ForeignKey("program_runs.id"), nullable=True
    )
    started_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Session Set ID or Cardio result's Workout Exercise ID.
    undo_result_id: Mapped[str | None] = mapped_column(String(36))
    result_revision: Mapped[int] = mapped_column(Integer, server_default="0")
    discomfort: Mapped[dict[str, int] | None] = mapped_column(JSON, nullable=True)
    exercise_order: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    pending_choices: Mapped[dict[str, list[dict[str, object]]] | None] = mapped_column(
        JSON, nullable=True
    )
    prescription: Mapped[list[dict[str, object]] | None] = mapped_column(
        JSON, nullable=True
    )
    cardio_timers: Mapped[dict[str, CardioTimerState] | None] = mapped_column(
        JSON, nullable=True
    )

    workout: Mapped[Workout] = relationship()
    user: Mapped["User"] = relationship()
    sets: Mapped[list["SessionSet"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="SessionSet.workout_exercise_id, SessionSet.set_number, SessionSet.side",
    )
    cardio_results: Mapped[list["CardioResult"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )

    @property
    def display_workout_name(self) -> str:
        return self.workout_name or self.workout.name

    @property
    def is_finished(self) -> bool:
        return self.finished_at is not None

    @property
    def completed_set_count(self) -> int:
        """Both sides must be recorded to complete one separately trained set."""
        numbers = {(row.workout_exercise_id, row.set_number) for row in self.sets}
        missing = {
            (row.workout_exercise_id, row.set_number)
            for row in self.sets
            if not row.completed
        }
        return len(numbers - missing)

    @property
    def hold_seconds(self) -> int:
        return sum(row.duration_seconds or 0 for row in self.sets if row.completed)

    @property
    def elapsed_seconds(self) -> int | None:
        if self.finished_at and self.started_at:
            return max(0, int((self.finished_at - self.started_at).total_seconds()))
        return None

    @property
    def duration_minutes(self) -> int | None:
        seconds = self.elapsed_seconds
        return seconds // 60 if seconds is not None else None


Index(
    "ix_active_sessions_user",
    WorkoutSession.user_id,
    sqlite_where=WorkoutSession.finished_at.is_(None),
    postgresql_where=WorkoutSession.finished_at.is_(None),
)


class SessionSet(Base):
    __tablename__ = "session_sets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("workout_sessions.id"), nullable=False, index=True
    )
    workout_exercise_id: Mapped[str] = mapped_column(
        ForeignKey("workout_exercises.id"), nullable=False
    )
    set_number: Mapped[int] = mapped_column(Integer, nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    side: Mapped[str] = mapped_column(String(8), server_default="together")
    duration_seconds: Mapped[int | None]
    reps_completed: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    session: Mapped["WorkoutSession"] = relationship(back_populates="sets")
    workout_exercise: Mapped["WorkoutExercise"] = relationship()


class CardioResult(Base):
    __tablename__ = "cardio_results"
    __table_args__ = (
        CheckConstraint("duration_seconds > 0", name="positive_cardio_duration"),
    )

    session_id: Mapped[str] = mapped_column(
        ForeignKey("workout_sessions.id"), primary_key=True
    )
    workout_exercise_id: Mapped[str] = mapped_column(
        ForeignKey("workout_exercises.id"), primary_key=True, index=True
    )
    duration_seconds: Mapped[int] = mapped_column(Integer)
    measurements: Mapped[dict[str, int | float]] = mapped_column(JSON)
    notes: Mapped[str | None] = mapped_column(Text)
    completed_at: Mapped[datetime] = mapped_column(DateTime)

    session: Mapped[WorkoutSession] = relationship(back_populates="cardio_results")
    workout_exercise: Mapped[WorkoutExercise] = relationship()

    @property
    def actuals(self) -> dict[str, int | float]:
        return {"duration": self.duration_seconds, **self.measurements}
