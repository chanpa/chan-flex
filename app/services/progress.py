from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import SessionSet, WorkoutSession


DEFAULT_TIMEZONE = "Europe/Helsinki"
RANGES = {"4w", "3m", "6m", "1y", "all", "custom"}


def _shift_month(value: date, months: int) -> date:
    month_index = value.year * 12 + value.month - 1 + months
    year, month = divmod(month_index, 12)
    day = min(value.day, calendar.monthrange(year, month + 1)[1])
    return date(year, month + 1, day)


def _safe_timezone(name: str | None) -> ZoneInfo:
    try:
        return ZoneInfo(name or DEFAULT_TIMEZONE)
    except ZoneInfoNotFoundError:
        return ZoneInfo(DEFAULT_TIMEZONE)


def _local_date(value: datetime, zone: ZoneInfo) -> date:
    # SQLite returns naive values for DateTime columns; session writes store UTC.
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(zone).date()


def _add_months(value: date) -> date:
    return date(
        value.year, value.month, calendar.monthrange(value.year, value.month)[1]
    )


class ProgressService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_overview(
        self,
        user_id: str,
        *,
        range_key: str = "3m",
        start_date: date | None = None,
        end_date: date | None = None,
        bucket: str = "weekly",
        timezone_name: str | None = None,
        today: date | None = None,
        focus_start: date | None = None,
        focus_end: date | None = None,
    ) -> dict:
        zone = _safe_timezone(timezone_name)
        today = today or datetime.now(zone).date()
        if range_key not in RANGES:
            range_key = "3m"
        if bucket not in {"weekly", "monthly"}:
            bucket = "weekly"

        result = await self.session.scalars(
            select(WorkoutSession)
            .options(selectinload(WorkoutSession.workout))
            .join(SessionSet, SessionSet.session_id == WorkoutSession.id)
            .where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                SessionSet.completed.is_(True),
            )
            .distinct()
        )
        sessions = list(result)
        dated = [
            (session, _local_date(session.finished_at, zone)) for session in sessions
        ]

        if range_key == "4w":
            start = today - timedelta(days=27)
            end = today
        elif range_key == "3m":
            start = _shift_month(today, -3) + timedelta(days=1)
            end = today
        elif range_key == "6m":
            start = _shift_month(today, -6) + timedelta(days=1)
            end = today
        elif range_key == "1y":
            start = _shift_month(today, -12) + timedelta(days=1)
            end = today
        elif range_key == "all":
            start = min((finished for _, finished in dated), default=today)
            end = today
        else:
            start = start_date or (today - timedelta(days=89))
            end = end_date or today
            if end < start:
                start, end = end, start

        if bucket == "weekly":
            first = start - timedelta(days=start.weekday())
            last = end - timedelta(days=end.weekday())
            period_starts = []
            cursor = first
            while cursor <= last:
                period_starts.append(cursor)
                cursor += timedelta(days=7)
            period_ends = [item + timedelta(days=6) for item in period_starts]
        else:
            first = date(start.year, start.month, 1)
            last = date(end.year, end.month, 1)
            period_starts = []
            cursor = first
            while cursor <= last:
                period_starts.append(cursor)
                cursor = _shift_month(cursor, 1)
            period_ends = [_add_months(item) for item in period_starts]

        counts = {period: 0 for period in period_starts}
        filtered = [
            (session, finished)
            for session, finished in dated
            if start <= finished <= end
        ]
        for _, finished in filtered:
            key = (
                finished - timedelta(days=finished.weekday())
                if bucket == "weekly"
                else date(finished.year, finished.month, 1)
            )
            if key in counts:
                counts[key] += 1

        buckets = [
            {"start": period, "end": period_ends[index], "count": counts[period]}
            for index, period in enumerate(period_starts)
        ]
        total_sessions = len(filtered)
        focus_sessions = []
        if focus_start and focus_end:
            focus_sessions = [
                session
                for session, finished in filtered
                if focus_start <= finished <= focus_end
            ]
            focus_sessions.sort(key=lambda session: session.finished_at, reverse=True)

        return {
            "range_key": range_key,
            "start_date": start,
            "end_date": end,
            "bucket": bucket,
            "buckets": buckets,
            "total_sessions": total_sessions,
            "has_history": bool(dated),
            "has_matches": bool(filtered),
            "timezone_name": timezone_name or DEFAULT_TIMEZONE,
            "focus_start": focus_start,
            "focus_end": focus_end,
            "focus_sessions": focus_sessions,
        }
