import enum
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, new_uuid


class MuscleRole(enum.Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    TERTIARY = "tertiary"


class MuscleGroup(enum.Enum):
    CHEST = "chest"
    FRONT_DELT = "front_delt"
    SIDE_DELT = "side_delt"
    REAR_DELT = "rear_delt"
    BICEP = "bicep"
    TRICEP = "tricep"
    FOREARM = "forearm"
    UPPER_BACK = "upper_back"
    LAT = "lat"
    ABS = "abs"
    OBLIQUE = "oblique"
    LOWER_BACK = "lower_back"
    GLUTE = "glute"
    QUAD = "quad"
    HAMSTRING = "hamstring"
    CALF = "calf"
    HIP_FLEXOR = "hip_flexor"


class ExerciseCategory(enum.Enum):
    STRENGTH = "strength"
    CARDIO = "cardio"
    MOBILITY = "mobility"
    PLYOMETRIC = "plyometric"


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
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    category: Mapped[ExerciseCategory] = mapped_column(
        Enum(ExerciseCategory), nullable=False
    )
    equipment: Mapped[Equipment] = mapped_column(Enum(Equipment), nullable=False)
    instructions: Mapped[str | None] = mapped_column(Text)
    video_url: Mapped[str | None] = mapped_column(String(500))
    created_by: Mapped[str | None] = mapped_column(ForeignKey("users.id"))
    muscles: Mapped[list["ExerciseMuscle"]] = relationship(back_populates="exercise")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


class ExerciseMuscle(Base):
    __tablename__ = "exercise_muscles"
    exercise_id: Mapped[str] = mapped_column(
        ForeignKey("exercises.id"), primary_key=True
    )
    muscle: Mapped[MuscleGroup] = mapped_column(Enum(MuscleGroup), primary_key=True)
    role: Mapped[MuscleRole] = mapped_column(Enum(MuscleRole), nullable=False)
    exercise: Mapped[Exercise] = relationship(back_populates="muscles")
