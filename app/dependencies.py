from fastapi import Cookie, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from app import db
from app.db import users
from app.auth import jwt
from app.models import User


def get_current_user(
    access_token: str | None = Cookie(None), database: Session = Depends(db.get_db)
) -> User:
    if not access_token:
        raise HTTPException(status_code=401, detail="Missing access token")

    user_id: UUID = jwt.verify_access_token(access_token)
    user = users.get_user(user_id, database)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user