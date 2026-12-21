import enum
from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    Index,
    text,
    false,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, new_uuid


class ExerciseType(enum.Enum):
    STRENGTH = "strength"
    CARDIO = "cardio"


class ActivityType(enum.Enum):
    WALKING = "walking"
    RUNNING = "running"
    TREADMILL = "treadmill"
    CYCLING = "cycling"
    STATIONARY_CYCLING = "stationary_cycling"
    ROWING = "rowing"
    SWIMMING = "swimming"
    ELLIPTICAL = "elliptical"
    STAIR_CLIMBING = "stair_climbing"
    JUMP_ROPE = "jump_rope"
    OTHER = "other"


class MuscleRole(enum.Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    TERTIARY = "tertiary"


class MuscleGroup(enum.Enum):
    ABS = "abs"
    ACHILLES = "achilles"
    ADDUCTORS = "adductors"
    BICEPS = "biceps"
    BRACHIALIS = "brachialis"
    CALF = "calf"
    CHEST = "chest"
    FOREARMS = "forearms"
    FRONT_DELTS = "front_delts"
    GLUTES = "glutes"
    GROIN = "groin"
    HAMSTRINGS = "hamstrings"
    HIP_FLEXORS = "hipflexors"
    INNER_THIGH = "inner_thigh"
    LATS = "lats"
    OBLIQUES = "obliques"
    QUADS = "quads"
    REAR_DELTS = "rear_delts"
    RHOMBOIDS = "rhomboids"
    SIDE_DELTS = "side_delts"
    SPINE_ERECTORS = "spine_erectors"
    TIBIA = "tibia"
    TRAPS = "traps"
    TRICEPS = "triceps"


class ExerciseCategory(enum.Enum):
    STRENGTH = "strength"
    CARDIO = "cardio"
    MOBILITY = "mobility"
    PLYOMETRIC = "plyometric"
    HYPERTROPHY = "hypertrophy"


class Equipment(enum.Enum):
    BARBELL = "barbell"
    DUMBBELL = "dumbbell"
    CABLE = "cable"
    MACHINE = "machine"
    BODYWEIGHT = "bodyweight"
    KETTLEBELL = "kettlebell"
    RESISTANCE_BAND = "resistance_band"
    OTHER = "other"


class Exercise(Base):
    __tablename__ = "exercises"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_shared: Mapped[bool] = mapped_column(
        Boolean, server_default=true(), default=True
    )
    is_archived: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false()
    )
    official_key: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[str | None] = mapped_column(String(36), unique=True)
    public_author: Mapped[str | None] = mapped_column(String(100))
    revisions: Mapped[list[dict] | None] = mapped_column(JSON)
    __table_args__ = (
        Index("uq_official_key", "official_key", unique=True),
        Index(
            "uq_personal_name",
            "created_by",
            "name",
            unique=True,
            sqlite_where=text("NOT is_shared"),
            postgresql_where=text("NOT is_shared"),
        ),
    )
    description: Mapped[str | None] = mapped_column(Text)
    exercise_type: Mapped[ExerciseType] = mapped_column(
        Enum(ExerciseType),
        nullable=False,
        default=ExerciseType.STRENGTH,
        server_default=ExerciseType.STRENGTH.name,
    )
    strength_unit: Mapped[str] = mapped_column(String(7), server_default="reps")
    timed_replacement_id: Mapped[str | None] = mapped_column(String(36))
    archived_before_replacement: Mapped[bool | None]
    category: Mapped[ExerciseCategory | None] = mapped_column(
        Enum(ExerciseCategory), nullable=True
    )
    equipment: Mapped[Equipment | None] = mapped_column(Enum(Equipment), nullable=True)
    requirements: Mapped[list[str] | None] = mapped_column(JSON(none_as_null=True))
    activity_type: Mapped[ActivityType | None] = mapped_column(
        Enum(ActivityType), nullable=True
    )
    supported_measurements: Mapped[list[str] | None] = mapped_column(
        JSON, nullable=True
    )
    instructions: Mapped[str | None] = mapped_column(Text)
    video_url: Mapped[str | None] = mapped_column(String(500))
    created_by: Mapped[str | None] = mapped_column(ForeignKey("users.id"))
    muscles: Mapped[list["ExerciseMuscle"]] = relationship(back_populates="exercise")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    @property
    def revision_number(self) -> int:
        return len(self.revisions or [])


class ExerciseMuscle(Base):
    __tablename__ = "exercise_muscles"
    exercise_id: Mapped[str] = mapped_column(
        ForeignKey("exercises.id"), primary_key=True
    )
    muscle: Mapped[MuscleGroup] = mapped_column(Enum(MuscleGroup), primary_key=True)
    role: Mapped[MuscleRole] = mapped_column(Enum(MuscleRole), nullable=False)
    exercise: Mapped[Exercise] = relationship(back_populates="muscles")


class SavedExercise(Base):
    __tablename__ = "saved_exercises"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    exercise_id: Mapped[str] = mapped_column(
        ForeignKey("exercises.id"), primary_key=True
    )


class ExerciseCopy(Base):
    __tablename__ = "exercise_copies"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    listing_id: Mapped[str] = mapped_column(
        ForeignKey("exercises.id"), primary_key=True
    )
    exercise_id: Mapped[str] = mapped_column(ForeignKey("exercises.id"), unique=True)
    revision: Mapped[str] = mapped_column(String(64))
