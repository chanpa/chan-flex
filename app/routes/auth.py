from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app import db
from app.auth import jwt
from app.models import User


router = APIRouter(prefix="/auth")


@router.post("/login")
def login(email: str, response: Response, db: Session = Depends(db.get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email")

    token = jwt.create_access_token(user.id)

    response.set_cookie(
        "access_token",
        token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=jwt.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return {"ok": True}