from __future__ import annotations

import calendar
from collections import Counter, defaultdict
from collections.abc import Iterable
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    Exercise,
    Program,
    ProgramRun,
    SessionSet,
    Workout,
    WorkoutExercise,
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
    "volume": "Volume",
    "sets": "Completed sets",
    "time": "Training time",
    **PLAN_CARDIO_METRICS,
}
WORKOUT_METRIC_LABELS = {
    "volume": "Training volume",
    "sets": "Completed sets",
    "reps": "Total reps",
    "duration": "Duration",
    **PLAN_CARDIO_METRICS,
}
RECORD_VALUE_KEYS = {
    "weight": "max_weight",
    "reps": "max_reps",
    "e1rm": "best_e1rm",
    "volume": "volume",
}
RECORD_LABELS = {
    "weight": "Weight",
    "reps": "Reps",
    "e1rm": "Estimated 1RM",
    "volume": "Training volume",
}
RECORD_UNITS = {"weight": "kg", "reps": "reps", "e1rm": "kg", "volume": "kg"}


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


def _qualifying_finish(user_id: str):
    return and_(
        WorkoutSession.user_id == user_id,
        WorkoutSession.finished_at.is_not(None),
        or_(
            WorkoutSession.sets.any(SessionSet.completed.is_(True)),
            WorkoutSession.cardio_results.any(),
        ),
    )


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
        finishes = await self.session.scalars(
            select(WorkoutSession.finished_at).where(
                WorkoutSession.finished_at >= start,
                WorkoutSession.finished_at < end,
                _qualifying_finish(user_id),
            )
        )
        return {
            "timezone_name": zone_name,
            **_activity_calendar(
                (_local_date(finish, zone_name) for finish in finishes), today
            ),
        }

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
        today = today or local_today(zone_name)
        if range_key not in RANGES:
            range_key = "3m"
        if bucket not in {"weekly", "monthly"}:
            bucket = "weekly"

        result = await self.session.scalars(
            select(WorkoutSession)
            .options(
                selectinload(WorkoutSession.workout),
                selectinload(WorkoutSession.sets),
                selectinload(WorkoutSession.cardio_results),
            )
            .where(_qualifying_finish(user_id))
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

        record_data = await self.get_personal_records(user_id, timezone_name=zone_name)

        start, end = _resolve_date_range(
            range_key,
            today=today,
            start_date=start_date,
            end_date=end_date,
            history_dates=[finished for _, finished in dated],
        )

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
        comparison_days = (end - start).days + 1
        previous_start = start - timedelta(days=comparison_days)
        previous_end = start - timedelta(days=1)
        previous_filtered = [
            (session, finished)
            for session, finished in dated
            if previous_start <= finished <= previous_end
        ]
        comparisons_available = range_key != "all" and bool(dated)

        def summarize_sessions(items: list[tuple[WorkoutSession, date]]) -> dict:
            volume = 0.0
            has_volume = False
            duration = 0
            cardio = cardio_totals(session for session, _ in items)
            session_ids = set()
            for session, _ in items:
                session_ids.add(session.id)
                duration += session.duration_minutes or 0
                for session_set in session.sets:
                    if (
                        session_set.completed
                        and session_set.weight_kg is not None
                        and session_set.reps_completed is not None
                    ):
                        volume += session_set.weight_kg * session_set.reps_completed
                        has_volume = True
            measured_volume = volume if has_volume else 0 if not items else None
            records = sum(
                len(record_data["by_session"].get(session_id, []))
                for session_id in session_ids
            )
            return {
                "sessions": len(items),
                "volume": measured_volume,
                "duration": duration,
                "records": records,
                "cardio_duration": cardio.get("duration"),
                "cardio_distance": cardio.get("distance"),
                "cardio_calories": cardio.get("calories"),
            }

        current_summary = summarize_sessions(filtered)
        previous_summary = summarize_sessions(previous_filtered)
        statistics = []
        for key, label, unit in (
            ("sessions", "Finished sessions", "sessions"),
            ("volume", "Training volume", "kg"),
            ("duration", "Training time", "minutes"),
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
                round(change / previous * 100, 1)
                if change is not None and previous is not None and previous > 0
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
            "focus_session_dates": focus_session_dates,
            **activity,
            "average_sessions_per_week": round(
                sum(day["count"] for day in activity["activity_days"])
                / activity["activity_weeks"],
                1,
            ),
            "current_streak": current_streak,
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
        result = await self.session.execute(
            select(SessionSet, WorkoutSession, WorkoutExercise, Exercise)
            .join(WorkoutSession, WorkoutSession.id == SessionSet.session_id)
            .join(
                WorkoutExercise,
                WorkoutExercise.id == SessionSet.workout_exercise_id,
            )
            .join(Exercise, Exercise.id == WorkoutExercise.exercise_id)
            .join(Workout, Workout.id == WorkoutSession.workout_id)
            .join(Program, Program.id == Workout.program_id)
            .where(
                WorkoutSession.user_id == user_id,
                Program.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                SessionSet.completed.is_(True),
                WorkoutExercise.workout_id == Workout.id,
            )
        )
        by_session_exercise: dict[str, dict[str, list[dict]]] = {}
        by_session: dict[str, list[dict]] = {}
        grouped: dict[tuple[str, str], dict] = {}
        for session_set, session, occurrence, exercise in result.all():
            key = (session.id, exercise.id)
            item = grouped.setdefault(
                key,
                {
                    "session_id": session.id,
                    "finished_at": session.finished_at,
                    "date": _local_date(session.finished_at, zone_name),
                    "exercise_id": exercise.id,
                    "exercise_name": exercise.name,
                    "equipment": exercise.equipment,
                    "max_weight": None,
                    "max_reps": None,
                    "best_e1rm": None,
                    "volume": None,
                },
            )
            weight = session_set.weight_kg
            reps = session_set.reps_completed
            if weight is not None:
                item["max_weight"] = (
                    weight
                    if item["max_weight"] is None
                    else max(item["max_weight"], weight)
                )
            if reps is not None:
                item["max_reps"] = (
                    reps if item["max_reps"] is None else max(item["max_reps"], reps)
                )
            if weight is not None and reps is not None:
                item["volume"] = (item["volume"] or 0) + weight * reps
            if (
                exercise.equipment != Equipment.BODYWEIGHT
                and weight is not None
                and weight > 0
                and reps is not None
                and reps > 0
            ):
                estimated = (
                    weight
                    if reps == 1
                    else weight * (1 + reps / 30)
                    if 2 <= reps <= 10
                    else None
                )
                if estimated is not None:
                    item["best_e1rm"] = max(item["best_e1rm"] or estimated, estimated)

        previous: dict[str, dict[str, float | int]] = {}
        achievements = []
        chronological = sorted(
            grouped.values(),
            key=lambda item: (item["finished_at"], item["session_id"]),
        )
        for item in chronological:
            best_for_exercise = previous.setdefault(item["exercise_id"], {})
            for metric, value_key in RECORD_VALUE_KEYS.items():
                value = item[value_key]
                if value is None:
                    continue
                if metric not in best_for_exercise:
                    best_for_exercise[metric] = value
                    continue
                previous_best = best_for_exercise[metric]
                if value <= previous_best:
                    continue
                label = RECORD_LABELS[metric]
                if metric == "weight" and item["equipment"] == Equipment.BODYWEIGHT:
                    label = "Added weight"
                achievement = {
                    "session_id": item["session_id"],
                    "finished_at": item["finished_at"],
                    "exercise_id": item["exercise_id"],
                    "exercise_name": item["exercise_name"],
                    "date": item["date"],
                    "metric": metric,
                    "label": label,
                    "unit": RECORD_UNITS[metric],
                    "value": value,
                    "previous_best": previous_best,
                    "improvement": value - previous_best,
                }
                achievements.append(achievement)
                best_for_exercise[metric] = value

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

        programs = list(
            await self.session.scalars(
                select(Program)
                .where(Program.user_id == user_id)
                .order_by(Program.name, Program.id)
            )
        )
        selected_program = next(
            (program for program in programs if program.id == program_id), None
        )

        runs = []
        if selected_program is not None:
            runs = list(
                await self.session.scalars(
                    select(ProgramRun)
                    .where(ProgramRun.program_id == selected_program.id)
                    .order_by(
                        ProgramRun.is_closed.desc(),
                        ProgramRun.ended_at.asc().nulls_first(),
                        ProgramRun.started_on,
                        ProgramRun.id,
                    )
                )
            )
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
                "focus_session_dates": {},
            }

        statement = (
            select(WorkoutSession)
            .options(
                selectinload(WorkoutSession.workout),
                selectinload(WorkoutSession.sets),
                selectinload(WorkoutSession.cardio_results),
            )
            .join(Workout, Workout.id == WorkoutSession.workout_id)
            .join(Program, Program.id == Workout.program_id)
            .where(
                WorkoutSession.user_id == user_id,
                Program.user_id == user_id,
                Program.id == selected_program.id,
                WorkoutSession.finished_at.is_not(None),
                or_(
                    WorkoutSession.sets.any(SessionSet.completed.is_(True)),
                    WorkoutSession.cardio_results.any(),
                ),
            )
        )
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
        available_cardio_metrics = set()
        has_strength = False
        for week in week_starts:
            week_sessions = sessions_by_week[week]
            completed_sets = [
                session_set
                for session in week_sessions
                for session_set in session.sets
                if session_set.completed
            ]
            valid_volume_sets = [
                session_set
                for session_set in completed_sets
                if session_set.weight_kg is not None
                and session_set.reps_completed is not None
            ]
            week_cardio = _plan_cardio_values(week_sessions)
            available_cardio_metrics.update(week_cardio)
            has_strength |= bool(completed_sets)
            seconds = sum(
                max(0, (session.finished_at - session.started_at).total_seconds())
                for session in week_sessions
                if session.finished_at is not None
            )
            values = {
                "sessions": len(week_sessions),
                "sets": len(completed_sets),
                "volume": (
                    round(
                        sum(
                            session_set.weight_kg * session_set.reps_completed
                            for session_set in valid_volume_sets
                        ),
                        2,
                    )
                    if valid_volume_sets
                    else (None if week_sessions else 0)
                ),
                "time": round(seconds / 60, 1),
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
            available_cardio_metrics,
            has_strength or not filtered,
        )
        if metric not in metric_options:
            metric = "sessions"
        for point in points:
            point["value"] = point["values"].get(metric)
            point["cardio_display"] = _plan_cardio_display(metric, point["value"])

        focus_sessions = []
        focus_session_dates = {}
        if focus_start and focus_end:
            focus_sessions = [
                session
                for session, finished in filtered
                if focus_start <= finished <= focus_end
            ]
            focus_sessions.sort(key=lambda session: session.finished_at, reverse=True)
            focus_session_dates = {
                session.id: finished
                for session, finished in filtered
                if focus_start <= finished <= focus_end
            }

        return {
            "programs": programs,
            "program": selected_program,
            "runs": runs,
            "run_id": run_id,
            "range_key": range_key,
            "start_date": start,
            "end_date": end,
            "metric": metric,
            "metric_label": PROGRAM_METRIC_LABELS[metric],
            "metric_options": metric_options,
            "unit": self._program_metric_unit(metric),
            "points": points,
            "total_sessions": len(filtered),
            "has_matches": bool(filtered),
            "focus_start": focus_start,
            "focus_end": focus_end,
            "focus_sessions": focus_sessions,
            "focus_session_dates": focus_session_dates,
        }

    @staticmethod
    def _program_metric_unit(metric: str) -> str:
        return {
            "sessions": "sessions",
            "volume": "kg",
            "sets": "sets",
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
        query: str = "",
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

        base_rows = (
            select(
                SessionSet, WorkoutSession, WorkoutExercise, Exercise, Workout, Program
            )
            .select_from(SessionSet)
            .join(WorkoutSession, WorkoutSession.id == SessionSet.session_id)
            .join(
                WorkoutExercise,
                WorkoutExercise.id == SessionSet.workout_exercise_id,
            )
            .join(Exercise, Exercise.id == WorkoutExercise.exercise_id)
            .join(Workout, Workout.id == WorkoutSession.workout_id)
            .join(Program, Program.id == Workout.program_id)
            .where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                SessionSet.completed.is_(True),
                Program.user_id == user_id,
                WorkoutExercise.workout_id == Workout.id,
            )
        )

        exercise_query = base_rows.with_only_columns(Exercise)
        if query.strip():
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
        workouts_statement = (
            select(Workout)
            .join(Program, Program.id == Workout.program_id)
            .where(Program.user_id == user_id)
        )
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

        selected_exercise = (
            await self.session.get(Exercise, exercise_id) if exercise_id else None
        )
        if selected_exercise and query.strip():
            if query.strip().casefold() not in selected_exercise.name.casefold():
                selected_exercise = None

        cardio_points = []
        if (
            selected_exercise is None
            or selected_exercise.exercise_type is ExerciseType.CARDIO
        ):
            cardio_ids, cardio_points = await cardio_exercise_history(
                self.session, user_id, selected_exercise, zone_name
            )
            cardio_choices = await self.session.scalars(
                select(Exercise).where(
                    Exercise.id.in_(cardio_ids),
                    Exercise.name.ilike(f"%{query.strip()}%"),
                )
            )
            choices = {
                exercise.id: exercise
                for exercise in (*exercise_choices, *cardio_choices)
            }
            exercise_choices = sorted(
                choices.values(), key=lambda exercise: exercise.name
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

        statement = base_rows.where(Exercise.id == selected_exercise.id)
        if selected_program_id:
            statement = statement.where(Program.id == selected_program_id)
        if selected_workout_id:
            statement = statement.where(Workout.id == selected_workout_id)
        rows = [] if cardio_points else (await self.session.execute(statement)).all()
        # A legacy cardio-labelled plan can still have genuine Session Sets.
        if cardio_points or (
            selected_exercise.exercise_type is ExerciseType.CARDIO and not rows
        ):
            points = [
                point
                for point in cardio_points
                if (
                    not selected_program_id
                    or point["program_id"] == selected_program_id
                )
                and (
                    not selected_workout_id
                    or point["workout_id"] == selected_workout_id
                )
            ]
            start, end = _resolve_date_range(
                range_key,
                today=today,
                start_date=start_date,
                end_date=end_date,
                history_dates=[point["date"] for point in points],
            )
            points = [point for point in points if start <= point["date"] <= end]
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
            maximum = max(values, default=0)
            chart_segments, area_segments = _exercise_chart_segments(
                points, selected_metric, start, end, maximum
            )
            result.update(
                is_cardio=True,
                start_date=start,
                end_date=end,
                metric=selected_metric,
                metrics=metrics,
                metric_labels={key: details[key][0] for key in metrics},
                metric_label=label,
                metric_unit=unit,
                chart_ticks=[
                    format_duration(round(maximum * guide / 3))
                    if selected_metric in {"duration", "pace"}
                    else f"{maximum * guide / 3:.3g}"
                    for guide in range(4)
                ],
                points=points,
                session_count=len(points),
                chart_segments=chart_segments,
                area_segments=area_segments,
                chart_has_values=bool(values),
                has_matches=bool(points),
            )
            return result
        grouped: dict[str, dict] = {}
        for session_set, session, occurrence, exercise, workout, program in rows:
            local_finished = local_datetime(session.finished_at, zone_name)
            assert local_finished is not None
            point = grouped.setdefault(
                session.id,
                {
                    "session_id": session.id,
                    "date": local_finished.date(),
                    "finished_at": session.finished_at,
                    "workout_id": workout.id,
                    "workout_name": workout.name,
                    "program_id": program.id,
                    "program_name": program.name,
                    "max_weight": None,
                    "max_reps": None,
                    "best_e1rm": None,
                    "volume": None,
                    "sets": [],
                },
            )
            weight = session_set.weight_kg
            reps = session_set.reps_completed
            if weight is not None:
                point["max_weight"] = (
                    weight
                    if point["max_weight"] is None
                    else max(point["max_weight"], weight)
                )
            if reps is not None:
                point["max_reps"] = (
                    reps if point["max_reps"] is None else max(point["max_reps"], reps)
                )
            if weight is not None and reps is not None:
                volume = point["volume"]
                point["volume"] = (volume or 0) + weight * reps
            if (
                selected_exercise.equipment != Equipment.BODYWEIGHT
                and weight is not None
                and weight > 0
                and reps is not None
                and reps > 0
            ):
                estimated = None
                if reps == 1:
                    estimated = weight
                elif 2 <= reps <= 10:
                    estimated = weight * (1 + reps / 30)
                if estimated is not None:
                    point["best_e1rm"] = max(point["best_e1rm"] or estimated, estimated)
            point["sets"].append(
                {
                    "workout_exercise_id": occurrence.id,
                    "position": occurrence.position,
                    "set_number": session_set.set_number,
                    "weight_kg": weight,
                    "reps": reps,
                    "notes": session_set.notes,
                }
            )

        points = sorted(
            grouped.values(),
            key=lambda point: (
                point["date"],
                point["finished_at"],
                point["session_id"],
            ),
        )
        start, end = _resolve_date_range(
            range_key,
            today=today,
            start_date=start_date,
            end_date=end_date,
            history_dates=[point["date"] for point in points],
        )
        points = [point for point in points if start <= point["date"] <= end]
        record_data = await self.get_personal_records(user_id, timezone_name=zone_name)
        for point in points:
            point["sets"].sort(key=lambda item: (item["position"], item["set_number"]))
            point["records"] = (
                record_data["by_session_exercise"]
                .get(point["session_id"], {})
                .get(selected_exercise.id, [])
            )

        is_bodyweight = selected_exercise.equipment == Equipment.BODYWEIGHT
        metrics = (
            ["reps", "weight", "volume"]
            if is_bodyweight
            else ["weight", "reps", "e1rm", "volume"]
        )
        selected_metric = (
            metric if metric in metrics else ("reps" if is_bodyweight else "weight")
        )
        values_by_metric = {
            "weight": "max_weight",
            "reps": "max_reps",
            "e1rm": "best_e1rm",
            "volume": "volume",
        }
        metric_label = {
            "weight": "Heaviest weight",
            "reps": "Most reps",
            "e1rm": "Estimated 1RM",
            "volume": "Training volume",
        }[selected_metric]
        metric_unit = "reps" if selected_metric == "reps" else "kg"

        chart_values = [
            point[values_by_metric[selected_metric]]
            for point in points
            if point[values_by_metric[selected_metric]] is not None
        ]
        chart_maximum = max(chart_values, default=0)
        chart_segments, area_segments = _exercise_chart_segments(
            points,
            values_by_metric[selected_metric],
            start,
            end,
            chart_maximum,
        )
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
                "chart_ticks": [
                    round(chart_maximum * guide / 3, 1) for guide in range(4)
                ],
                "default_metric": "reps" if is_bodyweight else "weight",
                "metrics": metrics,
                "points": points,
                "session_count": len(points),
                "best_weight": best_weight,
                "best_reps": best_reps,
                "best_e1rm": best_e1rm,
                "chart_segments": chart_segments,
                "area_segments": area_segments,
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
                    selectinload(WorkoutSession.cardio_results),
                )
                .where(
                    WorkoutSession.user_id == user_id,
                    WorkoutSession.workout_id == workout.id,
                    WorkoutSession.finished_at.is_not(None),
                    or_(
                        WorkoutSession.sets.any(SessionSet.completed.is_(True)),
                        WorkoutSession.cardio_results.any(),
                    ),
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
                **_plan_cardio_values([session]),
            }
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
                    "completed_sets": len(sets),
                    "total_reps": sum(reps_values) if reps_values else None,
                    "duration_minutes": session.duration_minutes,
                    "prescription_change": bool(change_summary),
                    "change_summary": change_summary,
                    "previous_finished_date": previous_finished_date,
                }
            )
            previous = session

        metric_options = _plan_metric_options(
            WORKOUT_METRIC_LABELS,
            {key for attempt in attempts for key in attempt["values"]},
            not attempts or any(attempt["completed_sets"] for attempt in attempts),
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
        chart_points, chart_segments = _workout_chart(attempts, known_values)
        for attempt, point in zip(attempts, chart_points, strict=True):
            attempt.update(point)

        return {
            "workouts": workouts,
            "workout": workout,
            "attempts": attempts,
            "metric": metric,
            "metric_label": WORKOUT_METRIC_LABELS[metric],
            "metric_options": metric_options,
            "range_key": range_key,
            "start_date": start,
            "end_date": end,
            "has_matches": bool(attempts),
            "has_metric_values": bool(known_values),
            "chart_segments": chart_segments,
            "chart_ticks": [
                f"{max(known_values, default=0) * guide / 3:.3g}" for guide in range(4)
            ],
            "timezone_name": zone_name,
        }


def _exercise_chart_segments(
    points: list[dict],
    value_key: str,
    start: date,
    end: date,
    maximum: float,
) -> tuple[list[list[dict[str, float]]], list[list[dict[str, float]]]]:
    left, right, top, baseline = 58.0, 704.0, 18.0, 202.0
    span_days = max((end - start).days, 1)
    maximum = maximum or 1.0
    dated_counts: dict[date, int] = {}
    dated_positions: dict[date, int] = {}
    for point in points:
        dated_counts[point["date"]] = dated_counts.get(point["date"], 0) + 1
    segments: list[list[dict[str, float]]] = []
    current: list[dict[str, float]] = []
    for point in points:
        value = point[value_key]
        if value is None:
            if current:
                segments.append(current)
                current = []
            continue
        day_index = dated_positions.get(point["date"], 0)
        dated_positions[point["date"]] = day_index + 1
        count = dated_counts[point["date"]]
        date_x = left + ((point["date"] - start).days / span_days) * (right - left)
        x = date_x + (day_index - (count - 1) / 2) * 5
        y = baseline - (float(value) / maximum) * (baseline - top)
        point["chart_x"] = round(x, 2)
        point["chart_y"] = round(y, 2)
        current.append({"x": round(x, 2), "y": round(y, 2)})
    if current:
        segments.append(current)
    areas = [
        [
            *segment,
            {"x": segment[-1]["x"], "y": baseline},
            {"x": segment[0]["x"], "y": baseline},
        ]
        for segment in segments
    ]
    return segments, areas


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
        if (key not in PLAN_CARDIO_METRICS or key in available)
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
    return f"{value:g} {unit}"


def _workout_metric_display(metric: str, value: float | int | None) -> str:
    if metric in PLAN_CARDIO_METRICS:
        return _plan_cardio_display(metric, value)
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
        (str(row.get("exercise_id", "")), row.get("sets"), row.get("reps"))
        for row in old
        if row.get("exercise_id") not in cardio_ids
    ]
    new_targets = [
        (str(row.get("exercise_id", "")), row.get("sets"), row.get("reps"))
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
    units = row.get("measurement_units") or {}
    return {name: (value, units.get(name)) for name, value in targets.items()}


def _position_targets_changed(before, after):
    old = _cardio_target_signature(before)
    new = _cardio_target_signature(after)
    if old is not None and new is not None:
        return old != new
    if old is not None or new is not None:
        # Legacy strength-style cardio rows have no known cardio targets.
        return before.get("exercise_id") != after.get("exercise_id")
    return any(before.get(key) != after.get(key) for key in ("sets", "reps"))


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
