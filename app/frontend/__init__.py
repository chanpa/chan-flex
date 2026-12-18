from collections.abc import Mapping
from hashlib import sha256
from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.db.models.official_program import published_positions
from app.db.models.user import User
from app.services.cardio_targets import format_duration
from app.services.program_status import ProgramStatus
from app.services.timezones import local_datetime
from app.services.workout_prescriptions import published_cardio_targets

templates = Jinja2Templates(
    directory=Path(__file__).parent.parent / "frontend/templates"
)
templates.env.globals["published_positions"] = published_positions
templates.env.globals["published_cardio_targets"] = published_cardio_targets
templates.env.filters["format_duration"] = format_duration

templates.env.globals["stylesheet_version"] = sha256(
    (Path(__file__).parent / "static/styles.css").read_bytes()
).hexdigest()[:16]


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
            "program_status": ProgramStatus,
            **(context or {}),
        },
        status_code=status_code,
        headers=headers,
    )
