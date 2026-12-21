from collections.abc import Mapping
from hashlib import sha256
from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.db.models.user import User
from app.services.cardio_targets import format_duration
from app.services.program_status import ProgramStatus
from app.services.published_workouts import published_workouts, schedule_label
from app.services.timezones import local_datetime
from app.services.workout_views import workout_set_total

templates = Jinja2Templates(
    directory=Path(__file__).parent.parent / "frontend/templates"
)
templates.env.globals["workout_set_total"] = workout_set_total
templates.env.globals["published_workouts"] = published_workouts
templates.env.filters["format_duration"] = format_duration
templates.env.filters["schedule_label"] = schedule_label

templates.env.globals["asset_versions"] = {
    name: sha256((Path(__file__).parent / "static" / name).read_bytes()).hexdigest()[
        :16
    ]
    for name in (
        "styles.css",
        "account.js",
        "discovery.js",
        "results.js",
        "preview.js",
        "draft-picker.js",
        "workout-draft.js",
        "program-draft.js",
        "program-detail.js",
        "cardio-timers.js",
        "active-session.js",
        "session-dialogs.js",
    )
}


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
