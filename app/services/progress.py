from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    Program,
    SessionSet,
    Workout,
    WorkoutSession,
)
from app.services.timezones import DEFAULT_TIMEZONE, local_datetime


RANGES = {"4w", "3m", "6m", "1y", "all", "custom"}
WORKOUT_METRICS = {"volume", "sets", "reps", "duration"}
WORKOUT_METRIC_LABELS = {
    "volume": "Training volume",
    "sets": "Completed sets",
    "reps": "Total reps",
    "duration": "Duration",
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
        zone_name = timezone_name or DEFAULT_TIMEZONE
        local_now = local_datetime(datetime.now(timezone.utc), zone_name)
        assert local_now is not None
        today = today or local_now.date()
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
            (session, _local_date(session.finished_at, zone_name))
            for session in sessions
        ]
        activity_start = today - timedelta(days=364)
        activity_counts = {
            activity_start + timedelta(days=offset): 0 for offset in range(365)
        }
        active_weeks: set[date] = set()
        for _, finished in dated:
            week_start = finished - timedelta(days=finished.weekday())
            active_weeks.add(week_start)
            if finished in activity_counts:
                activity_counts[finished] += 1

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

        current_week = today - timedelta(days=today.weekday())
        if current_week in active_weeks:
            streak_anchor = current_week
        elif current_week - timedelta(days=7) in active_weeks:
            streak_anchor = current_week - timedelta(days=7)
        else:
            streak_anchor = None
        current_streak = 0
        while streak_anchor and streak_anchor in active_weeks:
            current_streak += 1
            streak_anchor -= timedelta(days=7)

        grid_start = activity_start - timedelta(days=activity_start.weekday())
        grid_end = today + timedelta(days=6 - today.weekday())
        activity_weeks = (grid_end - grid_start).days // 7 + 1
        activity_days = []
        month_labels = []
        prior_month: tuple[int, int] | None = None
        for offset in range(365):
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
        activity_week_starts = {
            day - timedelta(days=day.weekday()) for day in activity_counts
        }
        average_sessions_per_week = round(
            sum(activity_counts.values()) / len(activity_week_starts), 1
        )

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
        focus_session_dates = {}
        if focus_start and focus_end:
            focus_sessions = [
                session
                for session, finished in dated
                if focus_start <= finished <= focus_end
            ]
            focus_sessions.sort(key=lambda session: session.finished_at, reverse=True)
            focus_session_dates = {
                session.id: finished
                for session, finished in dated
                if focus_start <= finished <= focus_end
            }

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
            "focus_session_dates": focus_session_dates,
            "activity_start": activity_start,
            "activity_end": today,
            "activity_days": activity_days,
            "activity_weeks": activity_weeks,
            "month_labels": month_labels,
            "average_sessions_per_week": average_sessions_per_week,
            "current_streak": current_streak,
            "longest_streak": longest_streak,
        }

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
        if metric not in WORKOUT_METRICS:
            metric = "volume"

        workouts_result = await self.session.scalars(
            select(Workout)
            .join(Program)
            .options(selectinload(Workout.program))
            .where(Program.user_id == user_id)
            .order_by(Program.name, Workout.day_number, Workout.name, Workout.id)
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
                select(WorkoutSession)
                .options(
                    selectinload(WorkoutSession.sets).selectinload(
                        SessionSet.workout_exercise
                    ),
                )
                .where(
                    WorkoutSession.user_id == user_id,
                    WorkoutSession.workout_id == workout.id,
                    WorkoutSession.finished_at.is_not(None),
                    WorkoutSession.sets.any(SessionSet.completed.is_(True)),
                )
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
        start, end = _progress_period(
            range_key,
            today=today,
            start_date=start_date,
            end_date=end_date,
            dates=[finished for _, finished in dated_sessions],
        )

        previous: WorkoutSession | None = None
        all_attempts = []
        for session, finished in dated_sessions:
            sets = [row for row in session.sets if row.completed]
            reps_values = [
                row.reps_completed for row in sets if row.reps_completed is not None
            ]
            volume_values = [
                row.weight_kg * row.reps_completed
                for row in sets
                if row.weight_kg is not None and row.reps_completed is not None
            ]
            values = {
                "volume": sum(volume_values) if volume_values else None,
                "sets": len(sets),
                "reps": sum(reps_values) if reps_values else None,
                "duration": session.duration_minutes,
            }
            change_summary = (
                _prescription_changes(previous, session) if previous is not None else []
            )
            previous_finished_date = (
                _local_date(previous.finished_at, zone_name)
                if previous is not None and previous.finished_at is not None
                else None
            )
            value = values[metric]
            all_attempts.append(
                {
                    "id": session.id,
                    "session": session,
                    "finished_at": session.finished_at,
                    "local_date": finished,
                    "value": value,
                    "value_display": _workout_metric_display(metric, value),
                    "completed_sets": len(sets),
                    "total_reps": sum(reps_values) if reps_values else None,
                    "duration_minutes": session.duration_minutes,
                    "prescription_change": bool(change_summary),
                    "change_summary": change_summary,
                    "previous_finished_date": previous_finished_date,
                }
            )
            previous = session

        attempts = [
            attempt for attempt in all_attempts if start <= attempt["local_date"] <= end
        ]
        known_values = [
            attempt["value"] for attempt in attempts if attempt["value"] is not None
        ]
        chart_points, chart_segments = _workout_chart(attempts, known_values)
        for attempt, point in zip(attempts, chart_points, strict=True):
            attempt.update(point)

        return {
            "workouts": workouts,
            "workout": workout,
            "attempts": attempts,
            "metric": metric,
            "metric_label": WORKOUT_METRIC_LABELS[metric],
            "range_key": range_key,
            "start_date": start,
            "end_date": end,
            "has_matches": bool(attempts),
            "has_metric_values": bool(known_values),
            "chart_segments": chart_segments,
            "chart_ticks": [
                round(max(known_values, default=0) * guide / 3, 1) for guide in range(4)
            ],
            "timezone_name": zone_name,
        }


def _progress_period(
    range_key: str,
    *,
    today: date,
    start_date: date | None,
    end_date: date | None,
    dates: list[date],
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
        return min(dates, default=today), today
    start = start_date or (today - timedelta(days=89))
    end = end_date or today
    return (end, start) if end < start else (start, end)


def _workout_metric_display(metric: str, value: float | int | None) -> str:
    if value is None:
        return "Unknown"
    if metric == "volume":
        return f"{value:g} kg"
    if metric == "duration":
        return f"{value} min"
    return str(value)


def _session_exercise_counts(session: WorkoutSession) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for session_set in session.sets:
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

    old_targets = [
        (str(row.get("exercise_id", "")), row.get("sets"), row.get("reps"))
        for row in old
    ]
    new_targets = [
        (str(row.get("exercise_id", "")), row.get("sets"), row.get("reps"))
        for row in new
    ]
    if sorted(old_targets) != sorted(new_targets) or (
        old_ids == new_ids and old_targets != new_targets
    ):
        changes.append("Targets changed")
    old_rest = [
        (
            str(row.get("exercise_id", "")),
            -1 if row.get("rest_seconds") is None else int(row["rest_seconds"]),
        )
        for row in old
    ]
    new_rest = [
        (
            str(row.get("exercise_id", "")),
            -1 if row.get("rest_seconds") is None else int(row["rest_seconds"]),
        )
        for row in new
    ]
    if sorted(old_rest) != sorted(new_rest) or (
        old_ids == new_ids and old_rest != new_rest
    ):
        changes.append("Rest instructions changed")
    return changes


def _workout_chart(attempts: list[dict], known_values: list[float | int]):
    max_value = max(known_values, default=0)
    points = []
    segments: list[list[dict[str, int]]] = []
    segment: list[dict[str, int]] = []
    count = len(attempts)
    for index, attempt in enumerate(attempts):
        x = round(48 + index * 624 / max(count - 1, 1)) if count > 1 else 360
        if attempt["value"] is None:
            points.append({"x": x, "y": None})
            if segment:
                segments.append(segment)
                segment = []
            continue
        y = round(188 - (attempt["value"] / max_value * 140)) if max_value else 188
        point = {"x": x, "y": y}
        points.append(point)
        segment.append(point)
    if segment:
        segments.append(segment)
    return points, segments
