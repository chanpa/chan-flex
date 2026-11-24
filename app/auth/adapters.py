import os
from typing import Protocol
from urllib.parse import urlencode

from app import is_prod
from app.auth import google


class AuthAdapter(Protocol):
    def get_login_url(self, state: str) -> str: ...

    async def get_user_info(self, code: str) -> dict: ...


class GoogleAuthAdapter:
    def get_login_url(self, state: str) -> str:
        return google.get_google_oauth_url(state)

    async def get_user_info(self, code: str) -> dict:
        tokens = await google.handle_google_callback(code)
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


def get_auth_adapter() -> AuthAdapter:
    provider = os.getenv("AUTH_PROVIDER")
    if provider is None:
        provider = "google" if is_prod() else "local"

    if provider not in {"google", "local"}:
        raise RuntimeError("AUTH_PROVIDER must be either 'google' or 'local'")
    if provider == "local" and is_prod():
        raise RuntimeError("Local authentication cannot be enabled in production")

    if provider == "local":
        return LocalAuthAdapter()
    return GoogleAuthAdapter()
