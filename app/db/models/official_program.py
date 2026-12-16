from sqlalchemy import JSON, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class OfficialProgram(Base):
    __tablename__ = "official_programs"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    progression: Mapped[str] = mapped_column(String)
    duration_weeks: Mapped[int | None] = mapped_column(Integer)
    workouts: Mapped[list[dict]] = mapped_column(JSON)


def published_positions(workout: dict) -> list[list[dict]]:
    """Each original snapshot row is the first choice at its position."""
    return [[row, *row.get("alternatives", [])] for row in workout["exercises"]]
