from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Float,
    Index,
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
from app.services.timezones import local_datetime

WEEKDAYS = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)


class Program(Base):
    __tablename__ = "programs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    cover: Mapped[int | None] = mapped_column(Integer)
    template_origin: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    description: Mapped[str | None] = mapped_column(Text)
    duration_weeks: Mapped[int | None] = mapped_column(Integer)
    is_archived: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )

    following_paused: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )

    equipment_setup: Mapped[str | None] = mapped_column(String(16))
    schedule: Mapped[dict[str, str] | None] = mapped_column(JSON)
    rest_days: Mapped[int | None] = mapped_column(Integer)
    progression: Mapped[str | None] = mapped_column(Text)
    source_listing_id: Mapped[str | None] = mapped_column(
        ForeignKey("official_programs.id")
    )
    source_revision: Mapped[int | None] = mapped_column(Integer)
    source_community_id: Mapped[str | None] = mapped_column(
        ForeignKey("community_programs.id")
    )

    workouts: Mapped[list["Workout"]] = relationship(
        back_populates="program",
        order_by=lambda: (Workout.day_number.asc().nulls_last(), Workout.id),
        cascade="all, delete-orphan",
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship()
    runs: Mapped[list["ProgramRun"]] = relationship(
        back_populates="program", cascade="all, delete-orphan"
    )
    current_run: Mapped["ProgramRun | None"] = relationship(
        primaryjoin=lambda: and_(Program.id == ProgramRun.program_id, open_run),
        viewonly=True,
    )

    @property
    def run_paused(self) -> bool:
        return self.current_run is not None and self.current_run.paused_on is not None

    @property
    def is_created(self) -> bool:
        return self.source_listing_id is None and self.source_community_id is None

    @property
    def available_workouts(self) -> list["Workout"]:
        return [workout for workout in self.workouts if workout.is_available_in(self)]


followed_copy = and_(
    Program.source_listing_id.is_not(None), Program.is_archived.is_(False)
)
Index(
    "uq_programs_followed_listing",
    Program.user_id,
    Program.source_listing_id,
    unique=True,
    sqlite_where=followed_copy,
    postgresql_where=followed_copy,
)
Index(
    "uq_programs_followed_community",
    Program.user_id,
    Program.source_community_id,
    unique=True,
    sqlite_where=and_(
        Program.source_community_id.is_not(None), Program.is_archived.is_(False)
    ),
    postgresql_where=and_(
        Program.source_community_id.is_not(None), Program.is_archived.is_(False)
    ),
)


class ProgramRun(Base):
    __tablename__ = "program_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    program_id: Mapped[str] = mapped_column(
        ForeignKey("programs.id", ondelete="CASCADE"), nullable=False
    )
    started_on: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    provisional_started_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    paused_on: Mapped[date | None] = mapped_column(Date)
    paused_days: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

    def week(self, today: date, timezone_name: str | None) -> int | None:
        start = local_datetime(
            self.started_on or self.provisional_started_at, timezone_name
        )
        if start is None:
            return None
        end = local_datetime(self.ended_at, timezone_name)
        if end:
            today = end.date()
        days = ((self.paused_on or today) - start.date()).days - (self.paused_days or 0)
        return 1 + max(days, 0) // 7

    def pause(self, today: date) -> None:
        if self.paused_on is None:
            self.paused_on = today

    def resume(self, today: date) -> None:
        if self.paused_on is not None:
            self.paused_days = (self.paused_days or 0) + max(
                0, (today - self.paused_on).days
            )
            self.paused_on = None

    def end(
        self, when: datetime, timezone_name: str | None, *, completed: bool
    ) -> None:
        local_end = local_datetime(when, timezone_name)
        assert local_end is not None
        self.resume(local_end.date())
        self.ended_at = when
        self.is_closed = True
        self.completed = completed

    ended_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )
    is_closed: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )

    program: Mapped[Program] = relationship(back_populates="runs")


open_run = ProgramRun.is_closed.is_(False)
Index(
    "uq_program_runs_open",
    ProgramRun.program_id,
    unique=True,
    sqlite_where=open_run,
    postgresql_where=open_run,
)


class Workout(Base):
    recommendation: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    publication_key: Mapped[str | None] = mapped_column(String(64))
    reminder: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    __tablename__ = "workouts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    __table_args__ = (
        CheckConstraint(
            "(program_id IS NULL) <> (library_user_id IS NULL)", name="ck_workout_owner"
        ),
    )
    role: Mapped[str | None] = mapped_column(
        String(16),
        default=lambda context: (
            "regular" if context.get_current_parameters().get("program_id") else None
        ),
    )
    program_id: Mapped[str | None] = mapped_column(ForeignKey("programs.id"))
    library_user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"))
    # Private session prescriptions never appear as editable Library Workouts.
    session_listing: Mapped[str | None] = mapped_column(String(64))
    catalog_origin: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    source_workout_id: Mapped[str | None] = mapped_column(String(36))
    source_revision: Mapped[str | None] = mapped_column(String(64))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    day_number: Mapped[int | None] = mapped_column(Integer)
    cover: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)
    is_archived: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )

    program: Mapped[Program | None] = relationship(back_populates="workouts")
    exercises: Mapped[list["WorkoutExercise"]] = relationship(
        back_populates="workout",
        order_by=lambda: (WorkoutExercise.position, WorkoutExercise.option_index),
        cascade="all, delete-orphan",
        primaryjoin=lambda: and_(
            Workout.id == WorkoutExercise.workout_id,
            WorkoutExercise.is_archived.is_(False),
        ),
        foreign_keys=lambda: [WorkoutExercise.workout_id],
    )

    @classmethod
    def create(cls, user_id: str, program: Program | None, **fields) -> "Workout":
        return cls(
            library_user_id=None if program else user_id,
            program_id=program.id if program else None,
            day_number=len(program.workouts) + 1 if program else None,
            **fields,
        )

    @property
    def position_count(self) -> int:
        return len({row.position for row in self.exercises})

    def is_available_in(self, program: Program | None) -> bool:
        return not self.is_archived and (program is None or not program.is_archived)


class WorkoutExercise(Base):
    __tablename__ = "workout_exercises"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    workout_id: Mapped[str] = mapped_column(ForeignKey("workouts.id"), nullable=False)
    exercise_id: Mapped[str] = mapped_column(ForeignKey("exercises.id"), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    # A missing snapshot uses the catalog. A published unknown stays unknown.
    @property
    def reviewed_exercise(self) -> dict | None:
        return (self.published_equipment or {}).get("exercise")

    @property
    def prescribed_name(self) -> str:
        if self.reviewed_exercise:
            return self.reviewed_exercise["name"]
        return self.exercise.name

    published_equipment: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    source_option_id: Mapped[str | None] = mapped_column(String(36))
    option_index: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    sets: Mapped[int | None] = mapped_column(Integer().evaluates_none(), default=3)
    reps: Mapped[int | None] = mapped_column(Integer().evaluates_none(), default=10)
    seconds: Mapped[int | None]
    load_kg: Mapped[float | None] = mapped_column(Float)
    side: Mapped[str] = mapped_column(String(8), server_default="together")
    rest_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    targets: Mapped[dict[str, int | float] | None] = mapped_column(
        JSON(none_as_null=True), nullable=True
    )
    measurement_units: Mapped[dict[str, str] | None] = mapped_column(
        JSON(none_as_null=True)
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    workout: Mapped["Workout"] = relationship(back_populates="exercises")
    exercise: Mapped["Exercise"] = relationship()


class WorkoutListing(Base):
    __tablename__ = "workout_listings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    author_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"))
    source_workout_id: Mapped[str | None] = mapped_column(
        ForeignKey("workouts.id"), unique=True
    )
    revision: Mapped[int] = mapped_column(Integer, default=1)
    withdrawn: Mapped[bool] = mapped_column(Boolean, default=False)
    snapshot: Mapped[dict] = mapped_column(JSON)
    revisions: Mapped[list] = mapped_column(JSON, default=list)


class SavedWorkout(Base):
    __tablename__ = "saved_workouts"

    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    listing_id: Mapped[str] = mapped_column(
        ForeignKey("workout_listings.id", ondelete="CASCADE"), primary_key=True
    )
