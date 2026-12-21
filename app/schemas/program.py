from collections.abc import Mapping

from pydantic import BaseModel


class ProgramCreate(BaseModel):
    name: str
    description: str | None = None
    duration_weeks: int | None = None
    rest_days: int | None = None


def parse_program_form(form: Mapping[str, str]) -> tuple[ProgramCreate | None, dict]:
    name = form.get("name", "").strip()
    duration_raw = form.get("duration_weeks", "").strip()
    duration_weeks = None
    errors = {}

    if not name:
        errors["name"] = "Name is required"
    elif len(name) > 100:
        errors["name"] = "Use 100 characters or fewer."

    if duration_raw:
        try:
            duration_weeks = int(duration_raw)
            if duration_weeks < 1:
                errors["duration_weeks"] = "Must be at least 1 week"
            elif duration_weeks > 52:
                errors["duration_weeks"] = "Use at most 52 weeks."
        except ValueError:
            errors["duration_weeks"] = "Must be a whole number"

    rest = form.get("rest_days", "")
    if rest and (not rest.isdecimal() or len(rest) > 6):
        errors["rest_days"] = "Enter 0 to 999999 whole rest days."

    if errors:
        return None, errors

    return (
        ProgramCreate(
            name=name,
            description=form.get("description") or None,
            duration_weeks=duration_weeks,
            rest_days=int(rest) if rest else None,
        ),
        {},
    )
