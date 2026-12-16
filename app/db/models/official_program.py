from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class OfficialProgram(Base):
    __tablename__ = "official_programs"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    progression: Mapped[str] = mapped_column(String)
    workouts: Mapped[list[dict]] = mapped_column(JSON)
