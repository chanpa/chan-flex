from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates

from app.dependencies import get_current_user
from app.db.users import User


templates = Jinja2Templates(directory=Path(__file__).parent.parent / "frontend/templates")
router = APIRouter(prefix="/u")


@router.get("/me")
async def user_info(user: User = Depends(get_current_user)):
    return {"email": user.email}


@router.get("/dash")
async def dashboard(request: Request, user: User = Depends(get_current_user)):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"user": user}
    )