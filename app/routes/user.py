from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse

from app.dependencies import require_current_user

router = APIRouter(prefix="/u")


@router.get("/dash", dependencies=[Depends(require_current_user)])
async def dashboard() -> RedirectResponse:
    return RedirectResponse("/")
