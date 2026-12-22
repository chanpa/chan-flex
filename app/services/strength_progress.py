from collections import defaultdict
from decimal import Decimal
from itertools import groupby
from operator import attrgetter

from sqlalchemy.orm import selectinload
from sqlalchemy import case, func, select

from app.repositories.workout_repo import owned_workouts
from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment
from app.services.timezones import local_datetime

STRENGTH_VALUE_KEYS = {
    "weight": "max_weight",
    "reps": "max_reps",
    "e1rm": "best_e1rm",
    "volume": "volume",
}
HOLD_LABELS = {
    "hold_time": "Total hold time",
    "hold_sets": "Completed sets",
    "longest": "Longest hold",
    "heaviest": "Highest weight",
    "at_target": "Highest weight at target",
}
HOLD_UNITS = {
    "hold_time": "seconds",
    "hold_sets": "sets",
    "longest": "seconds",
    "heaviest": "kg",
    "at_target": "kg",
}
RECORD_LABELS = {
    "weight": "Weight",
    "reps": "Reps",
    "e1rm": "Estimated 1RM",
    "volume": "Training volume",
}


def completed_set_query(user_id: str):
    return owned_workouts(
        select(
            SessionSet.session_id,
            SessionSet.workout_exercise_id,
            SessionSet.set_number,
            WorkoutExercise.position,
            case(
                (SessionSet.duration_seconds.is_not(None), WorkoutSession.prescription)
            ).label("prescription"),
            WorkoutSession.finished_at,
            Exercise.id.label("exercise_id"),
            Exercise.name.label("exercise_name"),
            Exercise.equipment,
            SessionSet.weight_kg,
            SessionSet.duration_seconds,
            SessionSet.side,
            SessionSet.reps_completed.label("reps"),
        )
        .select_from(SessionSet)
        .join(WorkoutSession, WorkoutSession.id == SessionSet.session_id)
        .join(WorkoutExercise, WorkoutExercise.id == SessionSet.workout_exercise_id)
        .join(Exercise, Exercise.id == WorkoutExercise.exercise_id)
        .join(Workout, Workout.id == WorkoutSession.workout_id)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.finished_at.is_not(None),
            SessionSet.completed.is_(True),
            WorkoutExercise.workout_id == Workout.id,
        ),
        user_id,
    )


def _strength_metrics(sets):
    # Compare like performances without turning decimal ties into records.
    paired = [
        (Decimal(str(row.weight_kg)), row.reps)
        for row in sets
        if row.weight_kg is not None and row.reps is not None
    ]
    estimates = []
    if sets[0].equipment != Equipment.BODYWEIGHT:
        for weight, reps in paired:
            if weight <= 0:
                continue
            if reps == 1:
                estimates.append(weight)
            elif 2 <= reps <= 10:
                estimates.append(weight * (30 + reps) / 30)
    return {
        "max_weight": max(
            (row.weight_kg for row in sets if row.weight_kg is not None), default=None
        ),
        "max_reps": max(
            (row.reps for row in sets if row.reps is not None), default=None
        ),
        "best_e1rm": float(max(estimates)) if estimates else None,
        "volume": float(sum(weight * reps for weight, reps in paired))
        if paired
        else None,
    }


def _hold_metrics(sets):
    targets = {r["workout_exercise_id"]: r for r in sets[0].prescription or []}
    sides = defaultdict(set)
    winners = {}
    values = dict.fromkeys(HOLD_LABELS)
    for row in sets:
        key = row.workout_exercise_id
        sides[key, row.set_number].add(row.side)
        candidates = {"longest": row.duration_seconds, "heaviest": row.weight_kg}
        seconds = targets.get(key, {}).get("seconds")
        if seconds and row.duration_seconds >= seconds:
            candidates["at_target"] = row.weight_kg
        for metric, value in candidates.items():
            if value is not None and (values[metric] is None or value > values[metric]):
                values[metric] = value
                context = row.side.title()
                if metric != "longest":
                    context += f" · {row.duration_seconds} seconds"
                winners[metric] = {"context": context, "workout_exercise_id": key}
    values["hold_sets"] = sum(
        targets.get(key, {}).get("side") != "separate" or len(done) == 2
        for (key, _), done in sides.items()
    )
    values["hold_time"] = sum(row.duration_seconds for row in sets)
    return values | {"winners": winners}


def _records(point, previous):
    winners = point.get("winners", {})
    metrics = {key: key for key in winners} or STRENGTH_VALUE_KEYS
    for metric, key in metrics.items():
        value = point[key]
        if value is None:
            continue
        best = previous.setdefault(metric, value)
        if value <= best:
            continue
        previous[metric] = value
        label = HOLD_LABELS[metric] if winners else RECORD_LABELS[metric]
        if metric == "weight" and point["equipment"] == Equipment.BODYWEIGHT:
            label = "Added weight"
        yield {
            "session_id": point["session_id"],
            "finished_at": point["finished_at"],
            "exercise_id": point["exercise_id"],
            "exercise_name": point["exercise_name"],
            "date": point["date"],
            "metric": metric,
            "label": label,
            **winners.get(metric, {}),
            "unit": HOLD_UNITS.get(metric, "reps" if metric == "reps" else "kg"),
            "value": value,
            "previous_best": best,
            "improvement": value - best,
        }


def _performances(rows, timezone_name):
    """Group completed sets by session and Exercise before applying display filters."""
    previous = defaultdict(dict)
    for _, group in groupby(rows, attrgetter("session_id", "exercise_id")):
        sets = list(group)
        first = sets[0]
        point = {
            "session_id": first.session_id,
            "finished_at": first.finished_at,
            "date": local_datetime(first.finished_at, timezone_name).date(),
            "exercise_id": first.exercise_id,
            "exercise_name": first.exercise_name,
            "equipment": first.equipment,
            **_strength_metrics(sets),
        }
        if first.duration_seconds:
            point.update(_hold_metrics(sets))
        point["records"] = list(_records(point, previous[first.exercise_id]))
        yield point, sets


def _chronological_sets(user_id):
    return completed_set_query(user_id).order_by(
        WorkoutSession.finished_at,
        SessionSet.session_id,
        Exercise.id,
        WorkoutExercise.position,
        SessionSet.set_number,
        SessionSet.side,
    )


async def strength_records(db, user_id, timezone_name, *, exercise_ids=None):
    statement = _chronological_sets(user_id)
    if exercise_ids is not None:
        statement = statement.where(Exercise.id.in_(exercise_ids))
    rows = await db.execute(statement)
    return [
        record
        for point, _ in _performances(rows, timezone_name)
        for record in point["records"]
    ]


async def strength_exercise_history(db, user_id, exercise_id, timezone_name):
    rows = await db.execute(
        _chronological_sets(user_id)
        .where(Exercise.id == exercise_id)
        .add_columns(
            Workout.id.label("workout_id"),
            func.coalesce(WorkoutSession.workout_name, Workout.name).label(
                "workout_name"
            ),
            Program.id.label("program_id"),
            Program.name.label("program_name"),
            SessionSet.notes,
            WorkoutSession.discomfort,
        )
    )
    points = []
    for point, sets in _performances(rows, timezone_name):
        first = sets[0]
        point.update(
            workout_id=first.workout_id,
            workout_name=first.workout_name,
            program_id=first.program_id,
            program_name=first.program_name or "Standalone",
            sets=[
                {
                    "workout_exercise_id": row.workout_exercise_id,
                    "position": row.position,
                    "set_number": row.set_number,
                    "weight_kg": row.weight_kg,
                    "reps": row.reps,
                    "duration_seconds": row.duration_seconds,
                    "side": row.side,
                    "notes": row.notes,
                    "rating": (row.discomfort or {}).get(row.workout_exercise_id),
                }
                for row in sets
            ],
        )
        point["records"].sort(key=lambda record: record["metric"])
        points.append(point)
    return points


def _meets_targets(session, targets):
    results = {
        (row.workout_exercise_id, row.set_number, row.side): row
        for row in session.sets
        if row.completed
    }
    for target in targets:
        side = target.get("side", "together")
        sides = ("left", "right") if side == "separate" else (side,)
        for number in range(1, target["sets"] + 1):
            for side in sides:
                row = results.get((target["workout_exercise_id"], number, side))
                if not row or (row.duration_seconds or 0) < target["seconds"]:
                    return False
                load = target.get("load_kg")
                if load is not None and (row.weight_kg is None or row.weight_kg < load):
                    return False
    return True


async def resistance_reviews(db, user_id, exercise_ids):
    """Check the latest three prescriptions, including skipped and partial holds."""
    if not exercise_ids:
        return set()
    sessions = await db.scalars(
        owned_workouts(select(WorkoutSession).join(Workout), user_id)
        .where(
            WorkoutSession.user_id == user_id,
            WorkoutSession.finished_at.is_not(None),
            WorkoutSession.sets.any(
                SessionSet.workout_exercise.has(
                    WorkoutExercise.exercise_id.in_(exercise_ids)
                )
            ),
        )
        .options(selectinload(WorkoutSession.sets))
        .order_by(WorkoutSession.finished_at.desc(), WorkoutSession.id.desc())
    )
    recent = defaultdict(list)
    for session in sessions:
        grouped = defaultdict(list)
        for target in session.prescription or ():
            if target.get("seconds") and target["exercise_id"] in exercise_ids:
                grouped[target["exercise_id"]].append(target)
        for exercise_id, targets in grouped.items():
            attempts = recent[exercise_id]
            if len(attempts) >= 3:
                continue
            ratings = session.discomfort or {}
            worst = max(
                (
                    ratings[t["workout_exercise_id"]]
                    for t in targets
                    if t["workout_exercise_id"] in ratings
                ),
                default=None,
            )
            attempts.append((_meets_targets(session, targets), worst))
    eligible = set()
    for exercise_id, attempts in recent.items():
        ratings = [rating for _, rating in attempts if rating is not None]
        if (
            len(attempts) == 3
            and all(met for met, _ in attempts)
            and ratings == sorted(ratings)
        ):
            eligible.add(exercise_id)
    return eligible
