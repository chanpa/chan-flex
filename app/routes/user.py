from fastapi import APIRouter, Depends
from app.dependencies import get_current_user
from app.models import User


router = APIRouter(prefix="/users")


@router.get("/me")
def user_info(current_user: User = Depends(get_current_user)):
    return {"email": current_user.email}
