from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates

from app.db.models import User
from app.dependencies import require_current_user

templates = Jinja2Templates(
    directory=Path(__file__).parent.parent / "frontend/templates"
)
router = APIRouter(prefix="/u")


@router.get("/dash")
async def dashboard(request: Request, user: User = Depends(require_current_user)):
    return templates.TemplateResponse(
        request=request, name="dashboard.html", context={"user": user}
    )
