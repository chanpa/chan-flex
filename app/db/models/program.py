from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    and_,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, new_uuid
from app.db.models.exercise import Exercise
from app.db.models.user import User


class Program(Base):
    __tablename__ = "programs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    duration_weeks: Mapped[int | None] = mapped_column(Integer)
    is_archived: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )

    workouts: Mapped[list["Workout"]] = relationship(
        back_populates="program",
        order_by="Workout.day_number",
        cascade="all, delete-orphan",
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship()
    current_run: Mapped["ProgramRun | None"] = relationship(
        back_populates="program", uselist=False, cascade="all, delete-orphan"
    )

    @property
    def available_workouts(self) -> list["Workout"]:
        return [workout for workout in self.workouts if workout.is_available_in(self)]


class ProgramRun(Base):
    __tablename__ = "program_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    program_id: Mapped[str] = mapped_column(
        ForeignKey("programs.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    started_on: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    provisional_started_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    program: Mapped[Program] = relationship(back_populates="current_run")


class Workout(Base):
    __tablename__ = "workouts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    program_id: Mapped[str] = mapped_column(ForeignKey("programs.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    day_number: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)
    is_archived: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )

    program: Mapped[Program] = relationship(back_populates="workouts")
    exercises: Mapped[list["WorkoutExercise"]] = relationship(
        back_populates="workout",
        order_by="WorkoutExercise.position",
        cascade="all, delete-orphan",
        primaryjoin=lambda: and_(
            Workout.id == WorkoutExercise.workout_id,
            WorkoutExercise.is_archived.is_(False),
        ),
        foreign_keys=lambda: [WorkoutExercise.workout_id],
    )

    def is_available_in(self, program: Program) -> bool:
        return not (program.is_archived or self.is_archived)


class WorkoutExercise(Base):
    __tablename__ = "workout_exercises"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    workout_id: Mapped[str] = mapped_column(ForeignKey("workouts.id"), nullable=False)
    exercise_id: Mapped[str] = mapped_column(ForeignKey("exercises.id"), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    sets: Mapped[int | None] = mapped_column(Integer().evaluates_none(), default=3)
    reps: Mapped[int | None] = mapped_column(Integer().evaluates_none(), default=10)
    rest_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    targets: Mapped[dict[str, int | float] | None] = mapped_column(
        JSON(none_as_null=True), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    workout: Mapped["Workout"] = relationship(back_populates="exercises")
    exercise: Mapped["Exercise"] = relationship()
