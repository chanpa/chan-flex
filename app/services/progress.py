from __future__ import annotations

import calendar
from collections import Counter, defaultdict
from collections.abc import Iterable
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.repositories.program_repo import program_runs
from app.repositories.session_repo import qualifying_finish
from app.repositories.exercise_repo import visible_to
from app.repositories.workout_repo import WorkoutRepository, owned_workouts
from app.db.models import (
    Exercise,
    Program,
    ProgramRun,
    SessionSet,
    Workout,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseType
from app.services.activity_types import rules_for
from app.services.cardio_exercise_progress import (
    cardio_exercise_history,
    cardio_metric_details,
    cardio_metric_display,
)
from app.services.cardio_records import cardio_records
from app.services.cardio_targets import format_duration
from app.services.cardio_totals import cardio_totals
from app.services.measurements import format_elapsed, format_measure, format_metric
from app.services.progress_charts import bar_scale, line_chart
from app.services.strength_progress import (
    HOLD_LABELS,
    HOLD_UNITS,
    STRENGTH_VALUE_KEYS,
    completed_set_query,
    strength_exercise_history,
    strength_records,
    resistance_reviews,
)
from app.services.timezones import (
    DEFAULT_TIMEZONE,
    get_timezone,
    local_datetime,
    local_today,
)

RANGES = {"4w", "3m", "6m", "1y", "all", "custom"}
ACTIVITY_DAYS = 365
PLAN_CARDIO_METRICS = {
    "cardio_duration": "Cardio duration",
    "cardio_distance": "Cardio distance",
    "cardio_calories": "Recorded calories",
}
PROGRAM_METRIC_LABELS = {
    "sessions": "Sessions",
    "time": "Training time",
    "volume": "Volume",
    "sets": "Completed sets",
    "hold_time": "Total hold time",
    **PLAN_CARDIO_METRICS,
}
WORKOUT_METRIC_LABELS = {
    "duration": "Duration",
    "volume": "Training volume",
    "sets": "Completed sets",
    "hold_time": "Total hold time",
    "reps": "Total reps",
    **PLAN_CARDIO_METRICS,
}
OVERVIEW_METRIC_LABELS = {
    "sessions": "Sessions",
    "duration": "Training time",
    "volume": "Volume",
    "records": "Personal records",
    "cardio_duration": "Cardio time",
    "cardio_distance": "Distance",
    "cardio_calories": "Calories",
    "sets": "Completed sets",
    "reps": "Total reps",
    "hold_time": "Total hold time",
}


def _shift_month(value: date, months: int) -> date:
    month_index = value.year * 12 + value.month - 1 + months
    year, month = divmod(month_index, 12)
    day = min(value.day, calendar.monthrange(year, month + 1)[1])
    return date(year, month + 1, day)


def _local_date(value: datetime, timezone_name: str | None) -> date:
    converted = local_datetime(value, timezone_name)
    assert converted is not None
    return converted.date()


def _add_months(value: date) -> date:
    return date(
        value.year, value.month, calendar.monthrange(value.year, value.month)[1]
    )


def _resolve_date_range(
    range_key: str,
    *,
    today: date,
    start_date: date | None,
    end_date: date | None,
    history_dates: list[date],
) -> tuple[date, date]:
    if range_key == "4w":
        return today - timedelta(days=27), today
    if range_key == "3m":
        return _shift_month(today, -3) + timedelta(days=1), today
    if range_key == "6m":
        return _shift_month(today, -6) + timedelta(days=1), today
    if range_key == "1y":
        return _shift_month(today, -12) + timedelta(days=1), today
    if range_key == "all":
        return min(history_dates, default=today), max([today, *history_dates])
    start = start_date or (today - timedelta(days=89))
    end = end_date or today
    return (end, start) if end < start else (start, end)


def _activity_start(today: date) -> date:
    return today - timedelta(days=ACTIVITY_DAYS - 1)


def _local_midnight_utc(day: date, zone_name: str) -> datetime:
    midnight = datetime.combine(day, time.min, tzinfo=get_timezone(zone_name))
    return midnight.astimezone(timezone.utc).replace(tzinfo=None)


def _activity_calendar(finish_dates: Iterable[date], today: date) -> dict:
    activity_start = _activity_start(today)
    activity_counts = Counter(
        day for day in finish_dates if activity_start <= day <= today
    )
    grid_start = activity_start - timedelta(days=activity_start.weekday())
    grid_end = today + timedelta(days=6 - today.weekday())
    activity_weeks = (grid_end - grid_start).days // 7 + 1
    activity_days = []
    month_labels = []
    prior_month: tuple[int, int] | None = None
    for offset in range(ACTIVITY_DAYS):
        day = activity_start + timedelta(days=offset)
        count = activity_counts[day]
        week_index = (day - grid_start).days // 7
        activity_days.append(
            {
                "date": day,
                "count": count,
                "week_index": week_index,
                "weekday_index": day.weekday(),
                "level": min(count, 3),
            }
        )
        month = (day.year, day.month)
        if month != prior_month:
            month_labels.append(
                {
                    "week_index": week_index,
                    "label": day.strftime("%b"),
                }
            )
            prior_month = month
    return {
        "activity_start": activity_start,
        "activity_end": today,
        "activity_days": activity_days,
        "activity_weeks": activity_weeks,
        "month_labels": month_labels,
    }


def _record_author(session: WorkoutSession, record: dict) -> str | None:
    # Cardio records identify a position. Strength combines completed sets.
    occurrence_id = record.get("workout_exercise_id")
    positions = (
        {occurrence_id}
        if occurrence_id
        else {row.workout_exercise_id for row in session.sets if row.completed}
    )
    authors = {
        (option.get("exercise") or {}).get("author")
        for option in session.prescription or ()
        if option.get("exercise_id") == record["exercise_id"]
        and option.get("workout_exercise_id") in positions
    }
    return authors.pop() if len(authors) == 1 else None


def _current_streak(active_weeks: set[date], today: date) -> int:
    week = today - timedelta(days=today.weekday())
    if week not in active_weeks:
        week -= timedelta(weeks=1)
    count = 0
    while week in active_weeks:
        count += 1
        week -= timedelta(weeks=1)
    return count


def _period_start(day: date, bucket: str) -> date:
    if bucket == "weekly":
        return day - timedelta(days=day.weekday())
    return day.replace(day=1) if bucket == "monthly" else day


def _overview_buckets(start, end, bucket, filtered, records):
    grouped = defaultdict(list)
    for session, day in filtered:
        grouped[_period_start(day, bucket)].append(session)
    periods = []
    cursor = _period_start(start, bucket)
    while cursor <= end:
        if bucket == "monthly":
            last = _add_months(cursor)
        else:
            last = cursor + timedelta(days=6 if bucket == "weekly" else 0)
        sessions = grouped[cursor]
        periods.append(
            {
                "start": cursor,
                "end": last,
                "count": len(sessions),
                "values": _overview_values(sessions, records),
            }
        )
        cursor = last + timedelta(days=1)
    return periods


def _elapsed_minutes(sessions: Iterable[WorkoutSession]) -> float:
    """Keep the chart scale in minutes without dropping parts of a minute."""
    return sum(session.elapsed_seconds or 0 for session in sessions) / 60


def _change_percent(current: float, previous: float, *, minutes: bool) -> float:
    """Compare recorded seconds and round half-tenths away from zero."""
    if minutes:
        current, previous = round(current * 60), round(previous * 60)
    baseline = Decimal(str(previous))
    tenths = (Decimal(str(current)) - baseline) * 1000 / baseline
    return float(tenths.to_integral_value(rounding=ROUND_HALF_UP) / 10)


def _overview_values(sessions: list[WorkoutSession], records: dict) -> dict:
    """Keep unknown measurements separate from periods with no training."""
    completed = [row for session in sessions for row in session.sets if row.completed]
    reps = [row for row in completed if row.reps_completed is not None]
    loads = [
        row.weight_kg * row.reps_completed for row in reps if row.weight_kg is not None
    ]
    cardio = cardio_totals(sessions)
    return {
        "sessions": len(sessions),
        "volume": sum(loads) if loads else None if sessions else 0,
        "duration": _elapsed_minutes(sessions),
        "records": sum(len(records.get(session.id, [])) for session in sessions),
        "cardio_duration": cardio.get("duration"),
        "cardio_distance": cardio.get("distance"),
        "cardio_calories": cardio.get("calories"),
        "sets": sum(session.completed_set_count for session in sessions)
        if completed
        else None,
        "reps": sum(row.reps_completed for row in reps) if reps else None,
        "hold_time": sum(session.hold_seconds for session in sessions) or None,
    }


def _sparkline(values: list) -> list:
    """Return small chart coordinates, with breaks for unmeasured periods."""
    measured = [value for value in values if value is not None]
    if len(values) < 3 or not measured or max(measured) <= 0:
        return []
    low, high = min(measured), max(measured)
    points = []
    for index, value in enumerate(values):
        if value is None:
            points.append(None)
        else:
            x = 68 * index / (len(values) - 1)
            y = 12 if high == low else 24 * (high - value) / (high - low)
            points.append((round(x, 2), round(y, 2)))
    return points


def _latest_finish_by(sessions, plan_id):
    """Order the picker by the same qualifying attempts used for the chart."""
    return (
        sessions.with_only_columns(
            plan_id.label("plan_id"),
            func.max(WorkoutSession.finished_at).label("last_finish"),
            maintain_column_froms=True,
        )
        .group_by(plan_id)
        .subquery()
    )


class ProgressService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_activity_calendar(
        self,
        user_id: str,
        *,
        timezone_name: str | None = None,
        today: date | None = None,
    ) -> dict:
        zone_name = timezone_name or DEFAULT_TIMEZONE
        today = today or local_today(zone_name)
        start = _local_midnight_utc(_activity_start(today), zone_name)
        end = _local_midnight_utc(today + timedelta(days=1), zone_name)
        finishes = select(WorkoutSession.finished_at).where(qualifying_finish(user_id))
        year = await self.session.scalars(
            finishes.where(
                WorkoutSession.finished_at >= start, WorkoutSession.finished_at < end
            )
        )
        dates = [_local_date(finish, zone_name) for finish in year]
        weeks = Counter(day - timedelta(days=day.weekday()) for day in dates)
        monday = today - timedelta(days=today.weekday())
        streak = _current_streak(set(weeks), today)
        # Read earlier finishes only when the streak could cross the calendar boundary.
        if monday - timedelta(weeks=streak + 1) <= _activity_start(today):
            earlier = await self.session.scalars(
                finishes.where(WorkoutSession.finished_at < start)
            )
            days = (_local_date(finish, zone_name) for finish in earlier)
            weeks.update(day - timedelta(days=day.weekday()) for day in days)
            streak = _current_streak(set(weeks), today)
        trend = [
            (start, weeks[start])
            for start in (monday - timedelta(weeks=i) for i in reversed(range(8)))
        ]
        return {
            "timezone_name": zone_name,
            "weekly_trend": trend,
            "current_streak": streak,
            "week_span": timedelta(days=6),
            **_activity_calendar(dates, today),
        }

    async def training_week(self, user_id: str, today: date, zone: str) -> dict:
        monday = today - timedelta(days=today.weekday())
        days = {monday + timedelta(days=i): [] for i in range(7)}
        sessions = await self.session.scalars(
            select(WorkoutSession)
            .where(
                qualifying_finish(user_id),
                WorkoutSession.finished_at >= _local_midnight_utc(monday, zone),
                WorkoutSession.finished_at
                < _local_midnight_utc(today + timedelta(days=1), zone),
            )
            .options(
                selectinload(WorkoutSession.workout), selectinload(WorkoutSession.sets)
            )
            .order_by(WorkoutSession.finished_at.desc(), WorkoutSession.id)
        )
        seconds = 0
        loads = []
        for session in sessions:
            days[_local_date(session.finished_at, zone)].append(session)
            seconds += session.elapsed_seconds or 0
            loads.extend(
                row.weight_kg * row.reps_completed
                for row in session.sets
                if row.completed
                and row.weight_kg is not None
                and row.reps_completed is not None
            )
        return {
            "days": days,
            "elapsed_seconds": seconds,
            "volume": sum(loads) if loads else None,
        }

    async def get_overview(
        self,
        user_id: str,
        *,
        range_key: str = "3m",
        start_date: date | None = None,
        end_date: date | None = None,
        bucket: str = "weekly",
        metric: str = "sessions",
        timezone_name: str | None = None,
        today: date | None = None,
        focus_start: date | None = None,
        focus_end: date | None = None,
    ) -> dict:
        zone_name = timezone_name or DEFAULT_TIMEZONE
        today = today or local_today(zone_name)
        if range_key not in RANGES:
            range_key = "3m"
        if bucket not in {"daily", "weekly", "monthly"}:
            bucket = "weekly"

        result = await self.session.scalars(
            select(WorkoutSession)
            .options(
                selectinload(WorkoutSession.workout),
                selectinload(WorkoutSession.sets),
                selectinload(WorkoutSession.cardio_results),
            )
            .where(qualifying_finish(user_id))
        )
        sessions = list(result)
        dated = [
            (session, _local_date(session.finished_at, zone_name))
            for session in sessions
        ]
        activity = _activity_calendar((finished for _, finished in dated), today)
        active_weeks = {
            finished - timedelta(days=finished.weekday()) for _, finished in dated
        }

        longest_streak = 0
        current_run = 0
        previous_week: date | None = None
        for week_start in sorted(active_weeks):
            if previous_week and week_start - previous_week == timedelta(days=7):
                current_run += 1
            else:
                current_run = 1
            longest_streak = max(longest_streak, current_run)
            previous_week = week_start

        record_data = await self.get_personal_records(user_id, timezone_name=zone_name)
        start, end = _resolve_date_range(
            range_key,
            today=today,
            start_date=start_date,
            end_date=end_date,
            history_dates=[finished for _, finished in dated],
        )

        filtered = [
            (session, finished)
            for session, finished in dated
            if start <= finished <= end
        ]
        records = record_data["by_session"]
        scope_records = []
        for session, _ in filtered:
            for record in records.get(session.id, []):
                record["author"] = _record_author(session, record)
                scope_records.append(record)
        scope_records.sort(
            key=lambda row: (row["finished_at"], row["session_id"]), reverse=True
        )
        buckets = _overview_buckets(start, end, bucket, filtered, records)
        total_sessions = len(filtered)
        comparison_days = (end - start).days + 1
        previous_start = start - timedelta(days=comparison_days)
        previous_end = start - timedelta(days=1)
        previous_filtered = [
            (session, finished)
            for session, finished in dated
            if previous_start <= finished <= previous_end
        ]
        comparisons_available = range_key != "all" and bool(dated)

        current_summary = _overview_values([row for row, _ in filtered], records)
        previous_summary = _overview_values(
            [row for row, _ in previous_filtered], records
        )
        metric_options = {
            key: label
            for key, label in OVERVIEW_METRIC_LABELS.items()
            if current_summary[key] is not None
        }
        if metric not in metric_options:
            metric = "sessions"
        sparklines = {
            key: _sparkline([period["values"][key] for period in buckets[-15:]])
            for key in ("sessions", "duration", "volume", "records")
        }
        statistics = []
        for key, label, unit in (
            ("sessions", "Finished sessions", "sessions"),
            ("duration", "Training time", "minutes"),
            ("volume", "Training volume", "kg"),
            ("records", "Personal records", "records"),
            ("cardio_duration", "Cardio duration", "seconds"),
            ("cardio_distance", "Cardio distance", "km"),
            ("cardio_calories", "Cardio calories", "kcal"),
        ):
            value = current_summary[key]
            previous = previous_summary[key] if comparisons_available else None
            if key.startswith("cardio_") and value is None and previous is None:
                continue
            change = (
                value - previous
                if comparisons_available and value is not None and previous is not None
                else None
            )
            change_percent = (
                _change_percent(value, previous, minutes=key == "duration")
                if value is not None and previous is not None and previous > 0
                else None
            )
            statistics.append(
                {
                    "key": key,
                    "label": label,
                    "unit": unit,
                    "value": value,
                    "previous": previous,
                    "change": change,
                    "change_percent": change_percent,
                }
            )
        focus_sessions = []
        if focus_start and focus_end:
            # A calendar day is independent of the range. A bar may represent
            # only part of its first or last week or month.
            source = dated if focus_start == focus_end else filtered
            focus_sessions = [
                session
                for session, finished in source
                if focus_start <= finished <= focus_end
            ]
            focus_sessions.sort(key=lambda session: session.finished_at, reverse=True)

        return {
            "range_key": range_key,
            "start_date": start,
            "end_date": end,
            "bucket": bucket,
            "buckets": buckets,
            **bar_scale((row["values"][metric] for row in buckets), metric),
            "metric": metric,
            "metric_options": metric_options,
            "metric_label": metric_options[metric],
            "scope_records": scope_records,
            "sparklines": sparklines,
            "total_sessions": total_sessions,
            "statistics": statistics,
            "comparisons_available": comparisons_available,
            "comparison_start_date": previous_start,
            "comparison_end_date": previous_end,
            "has_history": bool(dated),
            "has_matches": bool(filtered),
            "timezone_name": timezone_name or DEFAULT_TIMEZONE,
            "focus_start": focus_start,
            "focus_end": focus_end,
            "focus_sessions": focus_sessions,
            "focus_record_counts": {
                session.id: len(records.get(session.id, ()))
                for session in focus_sessions
            },
            **activity,
            "average_sessions_per_week": round(
                sum(day["count"] for day in activity["activity_days"])
                / activity["activity_weeks"],
                1,
            ),
            "current_streak": _current_streak(active_weeks, today),
            "longest_streak": longest_streak,
            "recent_records": record_data["recent_records"],
        }

    async def get_personal_records(
        self,
        user_id: str,
        *,
        timezone_name: str | None = None,
        session_id: str | None = None,
    ) -> dict:
        """Recalculate strict lifetime Exercise records from qualifying history."""
        zone_name = timezone_name or DEFAULT_TIMEZONE
        by_session_exercise: dict[str, dict[str, list[dict]]] = {}
        by_session: dict[str, list[dict]] = {}
        achievements = await strength_records(self.session, user_id, zone_name)
        achievements.extend(await cardio_records(self.session, user_id, zone_name))
        for achievement in achievements:
            earned_in = achievement["session_id"]
            by_session_exercise.setdefault(earned_in, {}).setdefault(
                achievement["exercise_id"], []
            ).append(achievement)
            by_session.setdefault(earned_in, []).append(achievement)

        achievements.sort(
            key=lambda item: (
                item["finished_at"],
                item["session_id"],
                item["exercise_id"],
            ),
            reverse=True,
        )
        for records in by_session_exercise.values():
            for items in records.values():
                items.sort(key=lambda item: item["metric"])
        selected_session_records = by_session.get(session_id, []) if session_id else []
        selected_by_exercise: dict[str, list[dict]] = {}
        selected_by_occurrence: dict[str, list[dict]] = {}
        for achievement in selected_session_records:
            if occurrence_id := achievement.get("workout_exercise_id"):
                selected_by_occurrence.setdefault(occurrence_id, []).append(achievement)
            else:
                selected_by_exercise.setdefault(achievement["exercise_id"], []).append(
                    achievement
                )
        return {
            "recent_records": achievements[:5],
            "by_session_exercise": by_session_exercise,
            "by_session": by_session,
            "for_session": selected_by_exercise,
            "for_session_occurrence": selected_by_occurrence,
        }

    async def _scope_records(self, user_id, zone_name, session_ids):
        # Determine lifetime bests first. Earlier Runs and attempts still set baselines.
        if not session_ids:
            return []
        records = await self.get_personal_records(user_id, timezone_name=zone_name)
        return sorted(
            (
                item
                for key in session_ids
                for item in records["by_session"].get(key, [])
            ),
            key=lambda item: (item["finished_at"], item["session_id"]),
            reverse=True,
        )

    async def get_program_progress(
        self,
        user_id: str,
        *,
        program_id: str | None = None,
        run_id: str | None = None,
        range_key: str = "3m",
        start_date: date | None = None,
        end_date: date | None = None,
        metric: str = "sessions",
        timezone_name: str | None = None,
        today: date | None = None,
        focus_start: date | None = None,
        focus_end: date | None = None,
    ) -> dict:
        """Return weekly, owner-scoped workload for one current or archived Program."""
        zone_name = timezone_name or DEFAULT_TIMEZONE
        local_now = local_datetime(datetime.now(timezone.utc), zone_name)
        assert local_now is not None
        today = today or local_now.date()
        if range_key not in RANGES:
            range_key = "3m"
        if metric not in PROGRAM_METRIC_LABELS:
            metric = "sessions"

        program_sessions = (
            select(WorkoutSession)
            .join(Workout, Workout.id == WorkoutSession.workout_id)
            .outerjoin(ProgramRun, ProgramRun.id == WorkoutSession.program_run_id)
            .join(
                Program,
                Program.id == func.coalesce(ProgramRun.program_id, Workout.program_id),
            )
            .where(qualifying_finish(user_id), Program.user_id == user_id)
        )
        latest = _latest_finish_by(program_sessions, Program.id)
        programs = list(
            await self.session.scalars(
                select(Program)
                .outerjoin(Program.current_run)
                .outerjoin(latest, latest.c.plan_id == Program.id)
                .where(Program.user_id == user_id)
                .order_by(
                    Program.is_archived,
                    Program.following_paused,
                    ProgramRun.paused_on.is_not(None),
                    latest.c.last_finish.desc().nulls_last(),
                    Program.name,
                    Program.id,
                )
            )
        )
        selected_program = next(
            (program for program in programs if program.id == program_id), None
        )

        runs = []
        if not program_id and not run_id and programs:
            selected_program = programs[0]
        if selected_program is not None:
            runs = list(await self.session.scalars(program_runs(selected_program.id)))
        if run_id and not any(run.id == run_id for run in runs):
            selected_program = None
        if selected_program is None:
            if metric in PLAN_CARDIO_METRICS:
                metric = "sessions"
            start, end = _resolve_date_range(
                range_key,
                today=today,
                start_date=start_date,
                end_date=end_date,
                history_dates=[],
            )
            return {
                "programs": programs,
                "program": None,
                "range_key": range_key,
                "start_date": start,
                "end_date": end,
                "metric": metric,
                "metric_options": _plan_metric_options(
                    PROGRAM_METRIC_LABELS, set(), True
                ),
                "unit": self._program_metric_unit(metric),
                "points": [],
                "total_sessions": 0,
                "has_matches": False,
                "focus_start": focus_start,
                "focus_end": focus_end,
                "focus_sessions": [],
            }

        statement = program_sessions.options(
            selectinload(WorkoutSession.workout),
            selectinload(WorkoutSession.sets),
            selectinload(WorkoutSession.cardio_results),
        ).where(Program.id == selected_program.id)
        if run_id:
            statement = statement.where(WorkoutSession.program_run_id == run_id)
        sessions = list(await self.session.scalars(statement))
        dated = [
            (session, _local_date(session.finished_at, zone_name))
            for session in sessions
        ]
        start, end = _resolve_date_range(
            range_key,
            today=today,
            start_date=start_date,
            end_date=end_date,
            history_dates=[finished for _, finished in dated],
        )
        filtered = [
            (session, finished)
            for session, finished in dated
            if start <= finished <= end
        ]
        first_week = start - timedelta(days=start.weekday())
        last_week = end - timedelta(days=end.weekday())
        week_starts: list[date] = []
        cursor = first_week
        while cursor <= last_week:
            week_starts.append(cursor)
            cursor += timedelta(days=7)

        sessions_by_week: dict[date, list[WorkoutSession]] = {
            week: [] for week in week_starts
        }
        for session, finished in filtered:
            week = finished - timedelta(days=finished.weekday())
            if week in sessions_by_week:
                sessions_by_week[week].append(session)

        points = []
        available_metrics = set()
        has_strength = False
        for week in week_starts:
            week_sessions = sessions_by_week[week]
            completed_sets = [
                session_set
                for session in week_sessions
                for session_set in session.sets
                if session_set.completed
            ]
            loads = [
                session_set.weight_kg * session_set.reps_completed
                for session_set in completed_sets
                if session_set.weight_kg is not None
                and session_set.reps_completed is not None
            ]
            week_cardio = _plan_cardio_values(week_sessions)
            available_metrics.update(week_cardio)
            hold_time = sum(s.hold_seconds for s in week_sessions)
            if hold_time:
                available_metrics.add("hold_time")
            has_strength |= bool(completed_sets)
            values = {
                "sessions": len(week_sessions),
                "sets": sum(s.completed_set_count for s in week_sessions),
                "volume": sum(loads) if loads else None if week_sessions else 0,
                "hold_time": hold_time,
                "time": _elapsed_minutes(week_sessions),
                **week_cardio,
            }

            points.append(
                {
                    "start": week,
                    "end": week + timedelta(days=6),
                    "values": values,
                    "session_count": len(week_sessions),
                    "sessions": sorted(
                        week_sessions,
                        key=lambda item: item.finished_at,
                        reverse=True,
                    ),
                }
            )

        metric_options = _plan_metric_options(
            PROGRAM_METRIC_LABELS,
            available_metrics,
            has_strength or not filtered,
        )
        if metric not in metric_options:
            metric = "sessions"
        for point in points:
            point["value"] = point["values"].get(metric)
            point["cardio_display"] = _plan_cardio_display(metric, point["value"])

        focus_sessions = []
        if focus_start and focus_end:
            focus_sessions = [
                session
                for session, finished in filtered
                if focus_start <= finished <= focus_end
            ]
            focus_sessions.sort(key=lambda session: session.finished_at, reverse=True)

        return {
            "programs": programs,
            "program": selected_program,
            "scope_records": await self._scope_records(
                user_id, zone_name, [session.id for session, _ in filtered]
            ),
            "runs": runs,
            "program_week": next(
                (run.week(today, zone_name) for run in runs if not run.is_closed),
                None,
            ),
            "run_id": run_id,
            "history_sessions": [
                session for point in reversed(points) for session in point["sessions"]
            ],
            "range_key": range_key,
            "start_date": start,
            "end_date": end,
            "metric": metric,
            "metric_label": PROGRAM_METRIC_LABELS[metric],
            "metric_options": metric_options,
            "unit": self._program_metric_unit(metric),
            "points": points,
            **bar_scale((point["value"] for point in points), metric),
            **_plan_statistics(
                [point for point in points if point["session_count"]],
                metric_options,
                dated,
                start,
                end,
                range_key,
            ),
            "total_sessions": len(filtered),
            "has_matches": bool(filtered),
            "focus_start": focus_start,
            "focus_end": focus_end,
            "focus_sessions": focus_sessions,
        }

    @staticmethod
    def _program_metric_unit(metric: str) -> str:
        return {
            "sessions": "sessions",
            "volume": "kg",
            "sets": "sets",
            "hold_time": "seconds",
            "time": "minutes",
            "cardio_duration": "minutes",
            "cardio_distance": "km",
            "cardio_calories": "kcal",
        }[metric]

    async def get_exercise_progress(
        self,
        user_id: str,
        *,
        exercise_id: str | None = None,
        query: str | None = None,
        program_id: str | None = None,
        workout_id: str | None = None,
        range_key: str = "3m",
        start_date: date | None = None,
        end_date: date | None = None,
        timezone_name: str | None = None,
        today: date | None = None,
        metric: str | None = None,
    ) -> dict:
        """Return owner-scoped, per-session Exercise performance for the chart."""
        zone_name = timezone_name or DEFAULT_TIMEZONE
        local_now = local_datetime(datetime.now(timezone.utc), zone_name)
        assert local_now is not None
        today = today or local_now.date()
        if range_key not in RANGES:
            range_key = "3m"

        # A supplied search, including ?q=, keeps the full history list available.
        default_exercise = exercise_id is None and query is None
        query = query or ""
        selected_exercise = (
            await self.session.scalar(
                select(Exercise)
                .options(selectinload(Exercise.muscles))
                .where(Exercise.id == exercise_id, visible_to(user_id))
            )
            if exercise_id
            else None
        )
        if selected_exercise and query.strip():
            if query.strip().casefold() not in selected_exercise.name.casefold():
                selected_exercise = None

        exercise_query = (
            completed_set_query(user_id)
            .with_only_columns(Exercise)
            .options(selectinload(Exercise.muscles))
        )
        if not selected_exercise and query.strip():
            exercise_query = exercise_query.where(
                Exercise.name.ilike(f"%{query.strip()}%")
            )
        exercise_rows = await self.session.scalars(
            exercise_query.distinct().order_by(Exercise.name)
        )
        exercise_choices = list(exercise_rows)

        programs_result = await self.session.scalars(
            select(Program).where(Program.user_id == user_id).order_by(Program.name)
        )
        programs = list(programs_result)
        program_ids = {program.id for program in programs}
        workouts_statement = owned_workouts(select(Workout), user_id)
        if program_id in program_ids:
            workouts_statement = workouts_statement.where(
                Workout.program_id == program_id
            )
        workouts_result = await self.session.scalars(
            workouts_statement.order_by(Workout.name)
        )
        workouts = list(workouts_result)
        workout_ids = {workout.id for workout in workouts}

        selected_program_id = program_id if program_id in program_ids else ""
        selected_workout_id = workout_id if workout_id in workout_ids else ""
        if selected_program_id and selected_workout_id:
            workout_program_id = next(
                (
                    workout.program_id
                    for workout in workouts
                    if workout.id == selected_workout_id
                ),
                None,
            )
            if workout_program_id != selected_program_id:
                selected_workout_id = ""

        cardio_ids, cardio_points = await cardio_exercise_history(
            self.session,
            user_id,
            selected_exercise
            if selected_exercise
            and selected_exercise.exercise_type is ExerciseType.CARDIO
            else None,
            zone_name,
        )
        if cardio_ids:
            cardio_query = (
                select(Exercise)
                .options(selectinload(Exercise.muscles))
                .where(Exercise.id.in_(cardio_ids))
            )
            if not selected_exercise and query.strip():
                cardio_query = cardio_query.where(
                    Exercise.name.ilike(f"%{query.strip()}%")
                )
            cardio_choices = await self.session.scalars(cardio_query)
            choices = {
                exercise.id: exercise
                for exercise in (*exercise_choices, *cardio_choices)
            }
            exercise_choices = sorted(
                choices.values(), key=lambda exercise: exercise.name
            )

        if default_exercise and exercise_choices:
            selected_exercise = exercise_choices[0]
            if selected_exercise.id in cardio_ids:
                _, cardio_points = await cardio_exercise_history(
                    self.session, user_id, selected_exercise, zone_name
                )

        result: dict = {
            "exercise_choices": exercise_choices,
            "exercise": selected_exercise,
            "query": query,
            "programs": programs,
            "workouts": workouts,
            "program_id": selected_program_id,
            "workout_id": selected_workout_id,
            "range_key": range_key,
            "metric": metric or "weight",
            "has_matches": False,
            "points": [],
            "session_count": 0,
            "best_weight": None,
            "best_reps": None,
            "best_e1rm": None,
            "default_metric": "weight",
            "metrics": ["weight", "reps", "e1rm", "volume"],
            "metric_label": "Weight",
            "metric_unit": "kg",
            "chart_segments": [],
            "area_segments": [],
            "chart_has_values": False,
            "start_date": start_date,
            "end_date": end_date,
        }
        if selected_exercise is None:
            return result

        history = cardio_points or await strength_exercise_history(
            self.session, user_id, selected_exercise.id, zone_name
        )
        points = [
            point
            for point in history
            if (not selected_program_id or point["program_id"] == selected_program_id)
            and (not selected_workout_id or point["workout_id"] == selected_workout_id)
        ]
        # A legacy cardio-labelled plan can still have genuine Session Sets.
        is_cardio = selected_exercise.exercise_type is ExerciseType.CARDIO and (
            bool(cardio_points) or not points
        )
        start, end = _resolve_date_range(
            range_key,
            today=today,
            start_date=start_date,
            end_date=end_date,
            history_dates=[point["date"] for point in points],
        )
        points = [point for point in points if start <= point["date"] <= end]
        if points:
            # Exercise points contain only the matching sets or efforts. Load
            # the full summaries for just those qualifying sessions in bulk.
            result["history_sessions"] = list(
                await self.session.scalars(
                    select(WorkoutSession)
                    .where(
                        qualifying_finish(user_id),
                        WorkoutSession.id.in_(
                            [point["session_id"] for point in points]
                        ),
                    )
                    .options(
                        selectinload(WorkoutSession.workout),
                        selectinload(WorkoutSession.sets),
                        selectinload(WorkoutSession.cardio_results),
                    )
                    .order_by(
                        WorkoutSession.finished_at.desc(), WorkoutSession.id.desc()
                    )
                )
            )
        if is_cardio:
            details = cardio_metric_details(selected_exercise.activity_type)
            metrics = [key for key in details if any(key in point for point in points)]
            activity = selected_exercise.activity_type
            preferred = (
                rules_for(activity).default_comparison.lower()
                if activity
                else "duration"
            )
            selected_metric = (
                metric
                if metric in metrics
                else (preferred if preferred in metrics else "duration")
            )
            label, unit = details[selected_metric]
            records_by_session = defaultdict(list)
            if points:
                for record in await cardio_records(self.session, user_id, zone_name):
                    if record["exercise_id"] == selected_exercise.id:
                        records_by_session[record["session_id"]].append(record)
            values = []
            for point in points:
                point["records"] = records_by_session[point["session_id"]]
                for key in metrics:
                    point.setdefault(key, None)
                value = point[selected_metric]
                if value is not None:
                    values.append(value)
                point["metric_display"] = cardio_metric_display(
                    selected_metric, value, unit
                )
                point["metric_rows"] = [
                    {
                        "label": details[key][0],
                        "display": cardio_metric_display(
                            key, point[key], details[key][1]
                        ),
                    }
                    for key in metrics
                ]
            result.update(
                is_cardio=True,
                start_date=start,
                end_date=end,
                metric=selected_metric,
                metrics=metrics,
                metric_labels={key: details[key][0] for key in metrics},
                metric_options={key: details[key][0] for key in metrics},
                summary_metrics=_cardio_highlights(points, metrics, details, preferred),
                metric_label=label,
                metric_unit=unit,
                **line_chart(
                    points,
                    selected_metric,
                    selected_metric,
                    clock=selected_metric in {"duration", "pace"},
                ),
                points=points,
                session_count=len(points),
                chart_has_values=bool(values),
                has_matches=bool(points),
            )
            return result

        is_bodyweight = selected_exercise.equipment == Equipment.BODYWEIGHT
        metrics = (
            ["reps", "weight", "volume"]
            if is_bodyweight
            else ["weight", "reps", "e1rm", "volume"]
        )
        if selected_exercise.strength_unit == "seconds":
            metrics = list(HOLD_LABELS)
            result["review_resistance"] = bool(
                await resistance_reviews(self.session, user_id, {selected_exercise.id})
            )
            if result["review_resistance"]:
                result["resistance_options"] = await WorkoutRepository(
                    self.session
                ).resistance_options(user_id, selected_exercise.id)
            result["hold_summary"] = {
                "hold_time": sum(p["hold_time"] for p in points),
                "hold_sets": sum(p["hold_sets"] for p in points),
                "winners": {},
            }
            for key in ("longest", "heaviest", "at_target"):
                best = max(
                    (p for p in points if p[key] is not None),
                    key=lambda p: p[key],
                    default=None,
                )
                if best:
                    result["hold_summary"][key] = best[key]
                    result["hold_summary"]["winners"][key] = best["winners"][key]
        selected_metric = metric if metric in metrics else metrics[0]
        value_key = STRENGTH_VALUE_KEYS.get(selected_metric, selected_metric)
        metric_labels = {
            **HOLD_LABELS,
            "weight": "Heaviest weight",
            "reps": "Most reps",
            "e1rm": "Estimated 1RM",
            "volume": "Training volume",
        }
        metric_label = metric_labels[selected_metric]
        result.update(
            metric_labels=metric_labels,
            value_key=value_key,
            hold_units=HOLD_UNITS,
            metric_options={key: metric_labels[key] for key in metrics},
        )
        metric_unit = HOLD_UNITS.get(
            selected_metric, "reps" if selected_metric == "reps" else "kg"
        )

        chart_values = [
            point[value_key] for point in points if point[value_key] is not None
        ]
        best_weight = max(
            (
                point["max_weight"]
                for point in points
                if point["max_weight"] is not None
            ),
            default=None,
        )
        best_reps = max(
            (point["max_reps"] for point in points if point["max_reps"] is not None),
            default=None,
        )
        best_e1rm = max(
            (point["best_e1rm"] for point in points if point["best_e1rm"] is not None),
            default=None,
        )
        result.update(
            {
                "exercise": selected_exercise,
                "range_key": range_key,
                "start_date": start,
                "end_date": end,
                "metric": selected_metric,
                "metric_label": metric_label,
                "metric_unit": metric_unit,
                **line_chart(points, value_key, selected_metric),
                "default_metric": metrics[0],
                "metrics": metrics,
                "points": points,
                "session_count": len(points),
                "best_weight": best_weight,
                "best_reps": best_reps,
                "best_e1rm": best_e1rm,
                "chart_has_values": bool(chart_values),
                "has_matches": bool(points),
            }
        )
        return result

    async def get_workout_progress(
        self,
        user_id: str,
        workout_id: str | None = None,
        *,
        range_key: str = "3m",
        start_date: date | None = None,
        end_date: date | None = None,
        metric: str = "volume",
        timezone_name: str | None = None,
        today: date | None = None,
    ) -> dict:
        """Return owner-scoped attempts and prescription comparisons for one Workout."""
        zone_name = timezone_name or DEFAULT_TIMEZONE
        local_now = local_datetime(datetime.now(timezone.utc), zone_name)
        assert local_now is not None
        today = today or local_now.date()
        if range_key not in RANGES:
            range_key = "3m"
        if metric not in WORKOUT_METRIC_LABELS:
            metric = "volume"

        workout_sessions = select(WorkoutSession).where(qualifying_finish(user_id))
        latest = _latest_finish_by(workout_sessions, WorkoutSession.workout_id)
        workouts_result = await self.session.scalars(
            owned_workouts(select(Workout), user_id)
            .outerjoin(latest, latest.c.plan_id == Workout.id)
            .options(selectinload(Workout.program))
            .order_by(
                latest.c.last_finish.desc().nulls_last(),
                Program.name,
                Workout.day_number,
                Workout.name,
                Workout.id,
            )
        )
        workouts = list(workouts_result)
        workout = next((item for item in workouts if item.id == workout_id), None)
        if workout_id is not None and workout is None:
            return {
                "workouts": workouts,
                "workout": None,
                "attempts": [],
                "metric": metric,
                "metric_label": WORKOUT_METRIC_LABELS[metric],
                "range_key": range_key,
                "start_date": start_date,
                "end_date": end_date,
                "has_matches": False,
                "has_metric_values": False,
                "chart_segments": [],
            }
        if workout is None and workouts:
            workout = workouts[0]

        sessions: list[WorkoutSession] = []
        if workout is not None:
            result = await self.session.scalars(
                workout_sessions.options(
                    selectinload(WorkoutSession.sets).selectinload(
                        SessionSet.workout_exercise
                    ),
                    selectinload(WorkoutSession.cardio_results),
                )
                .where(WorkoutSession.workout_id == workout.id)
                .order_by(
                    WorkoutSession.finished_at,
                    WorkoutSession.started_at,
                    WorkoutSession.id,
                )
            )
            sessions = list(result)

        dated_sessions = [
            (session, _local_date(session.finished_at, zone_name))
            for session in sessions
            if session.finished_at is not None
        ]
        start, end = _resolve_date_range(
            range_key,
            today=today,
            start_date=start_date,
            end_date=end_date,
            history_dates=[finished for _, finished in dated_sessions],
        )

        previous: WorkoutSession | None = None
        attempts = []
        for session, finished in dated_sessions:
            if finished < start:
                previous = session
                continue
            if finished > end:
                break
            values = _attempt_values(session)
            change_summary = (
                _prescription_changes(previous, session) if previous is not None else []
            )
            previous_finished_date = (
                _local_date(previous.finished_at, zone_name)
                if previous is not None and previous.finished_at is not None
                else None
            )
            attempts.append(
                {
                    "id": session.id,
                    "session": session,
                    "finished_at": session.finished_at,
                    "local_date": finished,
                    "values": values,
                    "completed_sets": session.completed_set_count,
                    "total_reps": values["reps"],
                    "duration_display": _workout_metric_display(
                        "duration", values["duration"]
                    ),
                    "prescription_change": bool(change_summary),
                    "change_summary": change_summary,
                    "previous_finished_date": previous_finished_date,
                }
            )
            previous = session

        metric_options = _plan_metric_options(
            WORKOUT_METRIC_LABELS,
            {key for attempt in attempts for key in attempt["values"]},
            not attempts
            or any(
                any(row.completed for row in attempt["session"].sets)
                for attempt in attempts
            ),
        )
        if metric not in metric_options:
            metric = "duration" if attempts else "volume"
        for attempt in attempts:
            value = attempt["values"].get(metric)
            attempt["value"] = value
            attempt["value_display"] = _workout_metric_display(metric, value)
        known_values = [
            attempt["value"] for attempt in attempts if attempt["value"] is not None
        ]

        return {
            "workouts": workouts,
            "workout": workout,
            "attempts": attempts,
            "history_sessions": [attempt["session"] for attempt in reversed(attempts)],
            "scope_records": await self._scope_records(
                user_id, zone_name, [attempt["id"] for attempt in attempts]
            ),
            **_plan_statistics(
                attempts, metric_options, dated_sessions, start, end, range_key
            ),
            "metric": metric,
            "metric_label": WORKOUT_METRIC_LABELS[metric],
            "metric_options": metric_options,
            "range_key": range_key,
            "start_date": start,
            "end_date": end,
            "has_matches": bool(attempts),
            "has_metric_values": bool(known_values),
            **line_chart(attempts, "value", metric),
            "timezone_name": zone_name,
        }


def _cardio_highlights(points, metrics, details, preferred):
    labels = {
        "pace": "Best pace",
        "speed": "Top speed",
        "duration": "Longest duration",
        "distance": "Furthest",
        "power": "Peak power",
    }
    highlights = {}
    for key in (preferred, "distance", "duration", "power"):
        if key in metrics and key not in highlights:
            best = min if key == "pace" else max
            value = best(point[key] for point in points if point[key] is not None)
            label, unit = details[key]
            highlights[key] = (
                labels.get(key, label),
                cardio_metric_display(key, value, unit),
            )
            if len(highlights) == 2:
                break
    return highlights


def _attempt_values(session: WorkoutSession) -> dict:
    sets = [row for row in session.sets if row.completed]
    reps_values = [row.reps_completed for row in sets if row.reps_completed is not None]
    volume_values = [
        row.weight_kg * row.reps_completed
        for row in sets
        if row.weight_kg is not None and row.reps_completed is not None
    ]
    return {
        "volume": sum(volume_values) if volume_values else None,
        "sets": session.completed_set_count,
        **({"hold_time": session.hold_seconds} if session.hold_seconds else {}),
        "reps": sum(reps_values) if reps_values else None,
        "duration": _elapsed_minutes([session]),
        **_plan_cardio_values([session]),
    }


def compare_attempts(previous: WorkoutSession, current: WorkoutSession) -> dict:
    before = _attempt_values(previous)
    after = _attempt_values(current)
    changes = {}
    for key, label in WORKOUT_METRIC_LABELS.items():
        if before.get(key) is None or after.get(key) is None:
            continue
        if key == "sets" and not (previous.sets and current.sets):
            continue
        delta = round(after[key] - before[key], 10)
        if not delta:
            changes[label] = "No change"
            continue
        amount = (
            format_elapsed(round(abs(delta) * 60))
            if key in {"duration", "cardio_duration"}
            else _workout_metric_display(key, abs(delta))
        )
        changes[label] = ("+" if delta > 0 else "−") + amount
    return {
        "previous": previous,
        "changes": changes,
        "prescription": _prescription_changes(previous, current),
    }


def _plan_cardio_values(sessions: list[WorkoutSession]) -> dict[str, int | float]:
    return {
        f"cardio_{key}": value / 60 if key == "duration" else value
        for key, value in cardio_totals(sessions).items()
    }


def _plan_metric_options(
    labels: dict[str, str], available: set[str], has_strength: bool
) -> dict[str, str]:
    return {
        key: label
        for key, label in labels.items()
        if (key not in PLAN_CARDIO_METRICS and key != "hold_time" or key in available)
        and (has_strength or key not in {"volume", "sets", "reps"})
    }


def _plan_cardio_display(metric: str, value: float | int | None) -> str:
    if metric not in PLAN_CARDIO_METRICS:
        return ""
    if value is None:
        return "Unknown"
    if metric == "cardio_duration":
        return format_duration(round(value * 60))
    unit = "km" if metric == "cardio_distance" else "kcal"
    return f"{format_measure(value, 4 if unit == 'km' else 2)} {unit}"


def _workout_metric_display(metric: str, value: float | int | None) -> str:
    if metric in PLAN_CARDIO_METRICS:
        return _plan_cardio_display(metric, value)
    if value is None:
        return "Unknown"
    if metric == "hold_time":
        return f"{value} seconds"
    if metric == "volume":
        return f"{format_metric(value, metric)} kg"
    if metric in {"duration", "time"}:
        seconds = round(value * 60)
        return format_duration(seconds) if seconds % 60 else f"{seconds // 60} min"
    return str(value)


def _plan_statistics(rows, options, dated_sessions, start, end, range_key):
    """Compare the same Workout or Program Run over consecutive equal periods."""
    totals = {}
    for key in options:
        values = [row["values"].get(key) for row in rows]
        recorded = [value for value in values if value is not None]
        if recorded:
            totals[key] = sum(recorded)
    totals.setdefault("sessions", len(rows))

    previous_start = start - timedelta(days=(end - start).days + 1)
    previous = [
        session
        for session, day in dated_sessions
        if previous_start <= day < start and range_key != "all"
    ]
    changes = {}
    if previous:
        before = _overview_values(previous, {})
        # Plans use minutes for both elapsed time and Cardio duration.
        if before["cardio_duration"] is not None:
            before["cardio_duration"] /= 60
        before["time"] = before["duration"]
        for key, current in totals.items():
            value = before[key]
            if value is not None and value > 0:
                changes[key] = _change_percent(
                    current,
                    value,
                    minutes=key in {"duration", "time", "cardio_duration"},
                )
    return {
        "recorded_totals": {
            key: _workout_metric_display(key, value) for key, value in totals.items()
        },
        "plan_totals": totals,
        "changes": changes,
        "comparisons_available": bool(previous),
        "comparison_start_date": previous_start,
        "comparison_end_date": start - timedelta(days=1),
    }


def _session_exercise_counts(session: WorkoutSession) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    seen = set()
    for session_set in session.sets:
        number = (session_set.workout_exercise_id, session_set.set_number)
        if number in seen:
            continue
        seen.add(number)
        workout_exercise = session_set.workout_exercise
        if workout_exercise is not None:
            counts[workout_exercise.exercise_id] = (
                counts.get(workout_exercise.exercise_id, 0) + 1
            )
    return sorted(counts.items())


def _prescription_changes(
    previous: WorkoutSession, current: WorkoutSession
) -> list[str]:
    previous_prescription = previous.prescription
    current_prescription = current.prescription
    if not previous_prescription or not current_prescription:
        # Legacy Session Sets preserve Exercise identity and the planned number
        # of sets, but cannot prove target reps or rest instructions.
        if _session_exercise_counts(previous) != _session_exercise_counts(current):
            return ["Recorded Exercises or set counts changed"]
        return []

    old = sorted(previous_prescription, key=lambda row: int(row.get("position", 0)))
    new = sorted(current_prescription, key=lambda row: int(row.get("position", 0)))
    old_ids = [str(row.get("exercise_id", "")) for row in old]
    new_ids = [str(row.get("exercise_id", "")) for row in new]
    changes = []
    if sorted(old_ids) != sorted(new_ids):
        changes.append("Exercises changed")
    elif old_ids != new_ids:
        changes.append("Exercise order changed")

    # When alternatives change, compare the instructions at each position.
    # Pure reorders still compare instructions by Exercise.
    if len(old) == len(new) and sorted(old_ids) != sorted(new_ids):
        pairs = list(zip(old, new, strict=True))
        if any(_position_targets_changed(before, after) for before, after in pairs):
            changes.append("Targets changed")
        if any(
            before.get("rest_seconds") != after.get("rest_seconds")
            for before, after in pairs
            if before.get("sets") is not None and after.get("sets") is not None
        ):
            changes.append("Rest instructions changed")
        return changes

    old_cardio = _cardio_prescription_targets(old)
    new_cardio = _cardio_prescription_targets(new)
    cardio_ids = old_cardio.keys() | new_cardio.keys()
    cardio_targets_changed = any(
        _cardio_targets_changed(old_cardio[key], new_cardio[key])
        for key in old_cardio.keys() & new_cardio.keys()
    )
    old_targets = [
        (str(row.get("exercise_id", "")), _strength_signature(row))
        for row in old
        if row.get("exercise_id") not in cardio_ids
    ]
    new_targets = [
        (str(row.get("exercise_id", "")), _strength_signature(row))
        for row in new
        if row.get("exercise_id") not in cardio_ids
    ]
    if (
        cardio_targets_changed
        or sorted(old_targets) != sorted(new_targets)
        or (old_ids == new_ids and old_targets != new_targets)
    ):
        changes.append("Targets changed")
    old_rest = [
        (
            str(row.get("exercise_id", "")),
            -1 if row.get("rest_seconds") is None else int(row["rest_seconds"]),
        )
        for row in old
        if row.get("exercise_id") not in cardio_ids
    ]
    new_rest = [
        (
            str(row.get("exercise_id", "")),
            -1 if row.get("rest_seconds") is None else int(row["rest_seconds"]),
        )
        for row in new
        if row.get("exercise_id") not in cardio_ids
    ]
    if sorted(old_rest) != sorted(new_rest) or (
        old_ids == new_ids and old_rest != new_rest
    ):
        changes.append("Rest instructions changed")
    return changes


def _cardio_target_signature(row):
    targets = row.get("targets")
    if not isinstance(targets, dict):
        return None
    units = row.get("target_units", row.get("measurement_units") or {})
    return {name: (value, units.get(name)) for name, value in targets.items()}


def _position_targets_changed(before, after):
    old = _cardio_target_signature(before)
    new = _cardio_target_signature(after)
    if old is not None and new is not None:
        return old != new
    if old is not None or new is not None:
        # Legacy strength-style cardio rows have no known cardio targets.
        return before.get("exercise_id") != after.get("exercise_id")
    return _strength_signature(before) != _strength_signature(after)


def _strength_signature(row):
    return (
        row.get("sets") or 0,
        row.get("reps") or 0,
        row.get("seconds") or 0,
        row.get("side", "together"),
        row.get("load_kg", -1),
    )


def _cardio_prescription_targets(rows):
    cardio_ids = {
        row["exercise_id"] for row in rows if isinstance(row.get("targets"), dict)
    }
    by_exercise = defaultdict(list)
    for row in rows:
        if row.get("exercise_id") not in cardio_ids:
            continue
        signature = _cardio_target_signature(row)
        by_exercise[row["exercise_id"]].append(
            (row.get("workout_exercise_id"), signature)
        )
    return by_exercise


def _cardio_targets_changed(old, new) -> bool:
    if len(old) == len(new):
        # Compare prescription order even when the plan rows were replaced.
        pairs = ((before[1], after[1]) for before, after in zip(old, new, strict=True))
    else:
        # A removal or addition can shift positions; compare only retained rows.
        before_by_id = dict(old)
        pairs = (
            (before_by_id.get(occurrence_id), target)
            for occurrence_id, target in new
            if occurrence_id is not None
        )
    return any(
        before is not None and after is not None and before != after
        for before, after in pairs
    )
