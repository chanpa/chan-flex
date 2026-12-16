from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

DEFAULT_TIMEZONE = "Europe/Helsinki"


def timezone_choices() -> tuple[str, ...]:
    return tuple(sorted(available_timezones()))


def get_timezone(name: str | None) -> ZoneInfo:
    try:
        return ZoneInfo(name or DEFAULT_TIMEZONE)
    except ZoneInfoNotFoundError, ValueError:
        return ZoneInfo(DEFAULT_TIMEZONE)


def local_datetime(value: datetime | None, name: str | None) -> datetime | None:
    if value is None:
        return None
    # Database DateTime columns store UTC without an offset. Treat those naive
    # values as UTC and convert only for display; the persisted instant is intact.
    instant = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
    return instant.astimezone(get_timezone(name))


def local_today(name: str | None) -> date:
    return datetime.now(get_timezone(name)).date()
