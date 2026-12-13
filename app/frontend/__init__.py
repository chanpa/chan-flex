from collections.abc import Mapping
from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.db.models.user import User
from app.services.timezones import local_datetime

templates = Jinja2Templates(
    directory=Path(__file__).parent.parent / "frontend/templates"
)


def render(
    request: Request,
    template: str,
    context: Mapping[str, object] | None = None,
    current_user: User | None = None,
    active_page: str | None = None,
    status_code: int = 200,
    headers: Mapping[str, str] | None = None,
):
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={
            "current_user": current_user,
            "active_page": active_page,
            "local_datetime": local_datetime,
            **(context or {}),
        },
        status_code=status_code,
        headers=headers,
    )
