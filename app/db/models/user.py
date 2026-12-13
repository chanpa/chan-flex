from sqlalchemy import (
    Boolean,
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
    timezone = Column(
        String(64),
        nullable=False,
        default="Europe/Helsinki",
        server_default=text("'Europe/Helsinki'"),
    )
    created_at = Column(DateTime, default=func.now())
    last_login_at = Column(DateTime, onupdate=func.now())
