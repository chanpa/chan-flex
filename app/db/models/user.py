from sqlalchemy import (
    Boolean,
    Integer,
    JSON,
    ForeignKey,
    Column,
    DateTime,
    String,
    func,
    text,
)

from app.db.base import Base, new_uuid


class User(Base):
    __tablename__ = "users"
    id = Column(
        String(36),
        primary_key=True,
        default=new_uuid,
        unique=True,
        index=True,
    )
    google_id = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    email_verified = Column(Boolean)
    name = Column(String)
    picture_url = Column(String)
    hold_preparations = (0, 3, 5, 10)
    hold_preparation = Column(Integer, nullable=False, default=3, server_default="3")
    timer_cues = Column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    weekly_goals = range(1, 8)
    weekly_goal = Column(Integer, nullable=False, default=4, server_default="4")
    weight_steps = (250, 500, 1000, 1250, 2000, 2500, 5000)
    weight_step_grams = Column(
        Integer, nullable=False, default=2500, server_default="2500"
    )
    timezone = Column(
        String(64),
        nullable=False,
        default="Europe/Helsinki",
        server_default=text("'Europe/Helsinki'"),
    )
    created_at = Column(DateTime, default=func.now())
    last_login_at = Column(DateTime, onupdate=func.now())


class TrainingVisit(Base):
    __tablename__ = "training_visits"
    user_id = Column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    state = Column(JSON, nullable=False)
