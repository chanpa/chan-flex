import logging
import secrets
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app import db
from app.dependencies import get_db
from app.auth import google
from app.auth.state import generate_state, verify_state


logger = logging.getLogger("uvicorn.error")
router = APIRouter(prefix="/auth")


def get_session_id(request: Request):
    if "session_id" not in request.session:
        request.session["session_id"] = secrets.token_urlsafe(32)
    return request.session["session_id"]


@router.get("/login")
async def login(request: Request):
    session_id = get_session_id(request)
    state = generate_state(session_id)
    request.session["oauth_state"] = state
    logger.info(f"session state={request.session['oauth_state']}")

    return RedirectResponse(google.get_google_oauth_url(state))


@router.get("/callback/google")
async def callback_google(request: Request, code: str, state: str, database: AsyncSession = Depends(get_db)):
    session_id = request.session.get("session_id")
    stored_state = request.session.get("oauth_state")

    if not session_id or not stored_state:
        logger.info(f"{session_id=}")
        logger.info(f"{stored_state=}")
        raise HTTPException(status_code=400, detail="Missing session state")
    
    if state != stored_state:
        raise HTTPException(status_code=400, detail="State mismatch")
    
    if not verify_state(state, session_id):
        raise HTTPException(status_code=400, detail="Invalid or expired state")
    
    del request.session["oauth_state"]

    tokens = await google.handle_google_callback(code)
    user_info = await google.get_google_user(tokens["access_token"])

    user = await db.users.upsert_user(user_info, database)
    request.session["user_id"] = str(user.id)

    return RedirectResponse("/u/dash")


@router.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/")