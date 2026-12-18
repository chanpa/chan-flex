import logging
import secrets

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.adapters import AuthAdapter, get_auth_adapter
from app.auth.state import generate_state, verify_state
from app.dependencies import get_db
from app.repositories.user_repo import UserRepository

logger = logging.getLogger("uvicorn.error")
router = APIRouter(prefix="/auth")


def get_session_id(request: Request):
    if "session_id" not in request.session:
        request.session["session_id"] = secrets.token_urlsafe(32)
    return request.session["session_id"]


@router.get("/login")
async def login(request: Request, adapter: AuthAdapter = Depends(get_auth_adapter)):
    session_id = get_session_id(request)
    state = generate_state(session_id, request.app.state.settings.secret_key)
    request.session["oauth_state"] = state

    return RedirectResponse(adapter.get_login_url(state))


@router.get("/callback/google")
async def callback_google(
    request: Request,
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db),
    adapter: AuthAdapter = Depends(get_auth_adapter),
):
    session_id = request.session.get("session_id")
    stored_state = request.session.get("oauth_state")

    if not session_id or not stored_state:
        raise HTTPException(status_code=400, detail="Missing session state")

    if state != stored_state:
        raise HTTPException(status_code=400, detail="State mismatch")

    if not verify_state(state, session_id, request.app.state.settings.secret_key):
        raise HTTPException(status_code=400, detail="Invalid or expired state")

    del request.session["oauth_state"]

    user_info = await adapter.get_user_info(code)

    user = await UserRepository(db).upsert(user_info)
    # Discard all pre-authentication session data and issue a fresh signed cookie.
    request.session.clear()
    request.session["user_id"] = str(user.id)

    return RedirectResponse("/")


@router.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=302)
