from sqlalchemy import Boolean, JSON, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, new_uuid


class CommunityProgram(Base):
    __tablename__ = "community_programs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    source_program_id: Mapped[str | None] = mapped_column(ForeignKey("programs.id"))
    source_catalog_listing_id: Mapped[str | None] = mapped_column(String(36))
    source_author: Mapped[str | None] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    goals: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    experience: Mapped[str] = mapped_column(String(30), nullable=False)
    weekly_frequency: Mapped[list[int]] = mapped_column(JSON, nullable=False)
    duration_weeks: Mapped[int | None] = mapped_column(Integer)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    snapshot: Mapped[dict] = mapped_column(JSON, nullable=False)
    revisions: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    withdrawn: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    saves_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    followers_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
