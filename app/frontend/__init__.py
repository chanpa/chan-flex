from collections.abc import Mapping
from hashlib import sha256
from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.db.models.user import User
from app.services.cardio_targets import format_duration
from app.services.catalog_covers import listing_cover
from app.services.measurements import (
    compact_number,
    format_elapsed,
    format_measure,
    format_metric,
)
from app.services.program_catalog import OFFICIAL_TRAINING
from app.services.program_status import ProgramStatus
from app.services.published_workouts import published_workouts, schedule_label
from app.services.timezones import local_datetime
from app.services.workout_views import published_muscles
from app.services.workout_workload import workout_facts, workout_set_total

templates = Jinja2Templates(
    directory=Path(__file__).parent.parent / "frontend/templates"
)
templates.env.globals["official_training"] = OFFICIAL_TRAINING.get
templates.env.globals["workout_facts"] = workout_facts
templates.env.globals["workout_set_total"] = workout_set_total
templates.env.globals["published_muscles"] = published_muscles
templates.env.globals["published_workouts"] = published_workouts
templates.env.globals["listing_cover"] = listing_cover
templates.env.filters["compact_number"] = compact_number
templates.env.filters["format_measure"] = format_measure
templates.env.filters["format_metric"] = format_metric
templates.env.filters["format_elapsed"] = format_elapsed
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
        "progress.js",
        "history.js",
        "preview.js",
        "draft-picker.js",
        "exercise-editor.js",
        "exercise-equipment.js",
        "private-editor.js",
        "workout-draft.js",
        "workout-details.js",
        "program-draft.js",
        "program-detail.js",
        "cardio-timers.js",
        "active-session.js",
        "exercise-guide.js",
        "session-review.js",
        "session-dialogs.js",
        "training.js",
        "schedule.js",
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
    resume_sessions = ()
    if (
        current_user
        and active_page
        and active_page != "dashboard"
        and not template.endswith("/new.html")
        and template != "sessions/active.html"
    ):
        resume_sessions = (context or {}).get(
            "active_sessions", getattr(request.state, "resume_sessions", ())
        )
    return templates.TemplateResponse(
        request=request,
        name=template,
        context={
            "current_user": current_user,
            "active_page": active_page,
            "resume_sessions": resume_sessions,
            "local_datetime": local_datetime,
            "program_status": ProgramStatus,
            **(context or {}),
        },
        status_code=status_code,
        headers=headers,
    )
