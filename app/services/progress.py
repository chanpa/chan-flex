from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment
from app.services.timezones import DEFAULT_TIMEZONE, local_datetime


RANGES = {"4w", "3m", "6m", "1y", "all", "custom"}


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

        exercise_query = (
            select(Exercise)
            .join(WorkoutExercise, WorkoutExercise.exercise_id == Exercise.id)
            .join(Workout, Workout.id == WorkoutExercise.workout_id)
            .join(Program, Program.id == Workout.program_id)
            .join(WorkoutSession, WorkoutSession.workout_id == Workout.id)
            .join(
                SessionSet,
                SessionSet.session_id == WorkoutSession.id,
            )
            .where(
                WorkoutSession.user_id == user_id,
                Program.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                SessionSet.completed.is_(True),
                WorkoutExercise.workout_id == Workout.id,
            )
        )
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

        selected_exercise = next(
            (exercise for exercise in exercise_choices if exercise.id == exercise_id),
            None,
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
        rows = (await self.session.execute(statement)).all()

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
            start = min((point["date"] for point in points), default=today)
            end = max((today, *(point["date"] for point in points)))
        else:
            start = start_date or (today - timedelta(days=89))
            end = end_date or today
            if end < start:
                start, end = end, start
        points = [point for point in points if start <= point["date"] <= end]
        for point in points:
            point["sets"].sort(key=lambda item: (item["position"], item["set_number"]))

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
        chart_segments, area_segments = _exercise_chart_segments(
            points,
            values_by_metric[selected_metric],
            start,
            end,
            max(chart_values, default=0),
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
