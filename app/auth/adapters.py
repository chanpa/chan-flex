from typing import Protocol
from urllib.parse import urlencode

from fastapi import Request

from app.auth import google
from app.config import Settings


class AuthAdapter(Protocol):
    def get_login_url(self, state: str) -> str: ...

    async def get_user_info(self, code: str) -> dict: ...


class GoogleAuthAdapter:
    def __init__(self, settings: Settings):
        self.settings = settings

    def get_login_url(self, state: str) -> str:
        return google.get_google_oauth_url(state, self.settings)

    async def get_user_info(self, code: str) -> dict:
        tokens = await google.handle_google_callback(code, self.settings)
        return await google.get_google_user(tokens["access_token"])


class LocalAuthAdapter:
    code = "local-dev-login"
    user_info = {
        "sub": "local-dev-user",
        "email": "developer@localhost.test",
        "email_verified": True,
        "name": "Local Developer",
        "picture": None,
    }

    def get_login_url(self, state: str) -> str:
        query = urlencode({"code": self.code, "state": state})
        return f"/auth/callback/google?{query}"

    async def get_user_info(self, code: str) -> dict:
        if code != self.code:
            raise ValueError("Invalid local login code")
        return self.user_info


def get_auth_adapter(request: Request) -> AuthAdapter:
    settings = request.app.state.settings
    if settings.provider == "local":
        return LocalAuthAdapter()
    return GoogleAuthAdapter(settings)
