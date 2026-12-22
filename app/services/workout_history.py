from collections import defaultdict
from typing import TypedDict

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    CardioResult,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import MuscleGroup, MuscleRole, SavedExercise
from app.repositories.session_repo import (
    SessionRepository,
    WorkoutExerciseAppearance,
    qualifying_finish,
)
from app.services.activity_types import (
    MEASUREMENT_ORDER,
    Measurement,
    measurement_label,
    pace_interval,
)
from app.services.cardio_results import (
    CardioOccurrence,
    cardio_measurement_rows,
    cardio_result_rows,
)
from app.services.cardio_targets import (
    format_duration,
    format_measurement_value,
    is_cardio_prescription,
    target_rows,
)
from app.services.cardio_timers import timer_snapshot
from app.services.cardio_totals import cardio_totals
from app.services.equipment import describe_requirements, fits_setup
from app.services.exercise_revisions import reviewed_exercise
from app.services.measurements import (
    compact_number,
    format_cardio,
    format_metric,
    format_strength_target,
)
from app.services.progress import ProgressService, compare_attempts
from app.services.session_order import completion_positions
from app.services.strength_progress import resistance_reviews
from app.services.timezones import local_datetime
from app.services.workout_views import muscle_map
from app.services.workout_prescriptions import (
    Occurrence,
    cardio_occurrences,
    pending_choices,
    performance_order,
    performed,
    prescribed_occurrences,
)


class FinishedSessionSetRow(TypedDict):
    set_number: int
    completed: bool
    weight_display: str
    side: str
    duration_seconds: int | None
    reps_display: str
    notes: str | None


class ActiveSessionSetRow(TypedDict):
    set: SessionSet
    previous: str | None
    last: SessionSet | None
    suggested_weight: float | None
    suggested_reps: int | None


class FinishedSessionTotals(TypedDict):
    completed_set_count: int
    has_reps: bool
    total_reps: int
    duration_display: str | None
    volume_display: str | None
    cardio_duration_display: str | None
    cardio_distance_display: str | None
    cardio_calories_display: str | None


class SessionCard(TypedDict):
    completion_index: int | None
    workout_exercise_id: str
    workout_exercise: WorkoutExercise | None
    prescribed_name: str | None
    guide: dict
    target: Occurrence | None
    choices: list[Occurrence]
    selection_id: str | None
    switches: list[Occurrence]
    sets: list[ActiveSessionSetRow] | list[FinishedSessionSetRow]
    partial: set[int]
    comparisons: list[dict[str, str]]
    review_resistance: bool
    records: list[dict]
    cardio: dict | None


class SessionDetail(TypedDict):
    report: dict | None
    ws: WorkoutSession
    cards: list[SessionCard]
    saved_exercise_ids: set[str]
    totals: FinishedSessionTotals | None
    use_timers: bool
    cardio_timers: dict[str, dict[str, int | str]]


class WorkoutHistory:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.sessions = SessionRepository(db)
        self.progress = ProgressService(db)

    async def latest_result(self, workout_id, user_id, timezone_name):
        latest = await self.db.scalar(
            select(WorkoutSession)
            .where(WorkoutSession.workout_id == workout_id, qualifying_finish(user_id))
            .options(
                selectinload(WorkoutSession.sets),
                selectinload(WorkoutSession.cardio_results),
            )
            .order_by(WorkoutSession.finished_at.desc(), WorkoutSession.id.desc())
            .limit(1)
        )
        if latest:
            return dict(
                id=latest.id,
                name=latest.workout_name,
                hold_seconds=latest.hold_seconds,
                date=local_datetime(latest.finished_at, timezone_name).date(),
                **finished_session_totals(latest),
            )

    async def months(self, user_id: str, timezone_name: str) -> dict[str, list[dict]]:
        months = defaultdict(list)
        records = await self.progress.get_personal_records(
            user_id, timezone_name=timezone_name
        )
        for ws in await self.sessions.history(user_id):
            date = local_datetime(ws.finished_at or ws.started_at, timezone_name).date()
            months[date.strftime("%B %Y")].append(
                {
                    "session": ws,
                    "record_count": len(records["by_session"].get(ws.id, [])),
                    "date": date,
                    "search": _search_text(ws),
                    "totals": finished_session_totals(ws) if ws.is_finished else None,
                }
            )
        return dict(months)

    async def workout_progress(self, workout: Workout, user_id: str) -> dict[str, dict]:
        appearances = await self.sessions.get_recent_workout_exercise_appearances(
            workout.id, user_id, [exercise.id for exercise in workout.exercises]
        )
        return _build_exercise_progress(appearances)

    async def target_results(self, workout: Workout, user_id: str, timezone_name: str):
        recent = await self.sessions.get_recent_workout_exercise_appearances(
            workout.id,
            user_id,
            [row.id for row in workout.exercises if not is_cardio_prescription(row)],
            with_prescription=True,
        )
        results = {}
        for key, visits in recent.items():
            sets = visits[0].sets
            session = sets[0].session
            target = prescribed_occurrences(session).get(key)
            status = _target_status(target, sets)
            results[key] = dict(
                date=local_datetime(session.finished_at, timezone_name).date(),
                target=format_strength_target(
                    target["sets"],
                    target.get("reps"),
                    target.get("seconds"),
                    target.get("load_kg"),
                    target.get("side"),
                )
                if status
                else "",
                summary=" / ".join(
                    (f"{row.side.title()} · " if row.side != "together" else "")
                    + _previous_result(row)
                    for row in sets
                ),
                rating=(session.discomfort or {}).get(key),
                status=status,
            )
        cardio = await self.sessions.get_recent_cardio_results(
            user_id,
            [row.id for row in workout.exercises if is_cardio_prescription(row)],
        )
        for key, visits in cardio.items():
            result = visits[0]
            snapshot = cardio_occurrences(result.session).get(key)
            results[key] = dict(
                date=local_datetime(result.session.finished_at, timezone_name).date(),
                target=format_cardio(
                    snapshot.targets, snapshot.target_units, target=True
                )
                if snapshot
                else "",
                summary=format_cardio(
                    result.actuals, snapshot.units if snapshot else {}
                ),
                rows=cardio_result_rows(result, snapshot),
                rating=None,
                status=_cardio_target_status(snapshot, result),
            )
        return results

    async def workout_cardio_progress(
        self, workout: Workout, user_id: str, timezone_name: str
    ) -> dict[str, list[dict]]:
        recent = await self.sessions.get_recent_cardio_results(
            user_id,
            [row.id for row in workout.exercises if is_cardio_prescription(row)],
            limit=2,
        )
        return {
            occurrence_id: [
                {
                    "date": local_datetime(
                        result.session.finished_at, timezone_name
                    ).date(),
                    "rows": _historical_cardio_rows(result),
                    "targets": _historical_cardio_targets(result),
                    "notes": result.notes,
                }
                for result in efforts
            ]
            for occurrence_id, efforts in recent.items()
        }

    async def session_detail(
        self, session_id: str, user_id: str, *, timezone_name: str | None = None
    ) -> SessionDetail | None:
        session = await self.sessions.get_by_id(session_id, user_id)
        if session is None:
            return None

        previous = None
        if session.is_finished:
            previous = await self.sessions.get_last_completed_for_workout(
                workout_id=session.workout_id,
                user_id=user_id,
                exclude_session_id=session.id,
                before_finished_at=session.finished_at,
            )
            prior_sets = _sets_by_occurrence(previous)
        else:
            # Another choice may have occupied this position on the last visit.
            appearances = await self.sessions.get_recent_workout_exercise_appearances(
                session.workout_id,
                user_id,
                list(_sets_by_occurrence(session)),
                for_suggestions=True,
            )
            prior_sets = {key: visits[0].sets for key, visits in appearances.items()}
        cards = await self._session_cards(session, prior_sets, timezone_name)
        guide_ids = {
            row.exercise_id
            for card in cards
            if card["guide"] and (row := card["workout_exercise"])
        }
        saved = set()
        if guide_ids:
            saved = set(
                await self.db.scalars(
                    select(SavedExercise.exercise_id).where(
                        SavedExercise.user_id == user_id,
                        SavedExercise.exercise_id.in_(guide_ids),
                    )
                )
            )
        return {
            "ws": session,
            "saved_exercise_ids": saved,
            "report": _report(session, previous, cards)
            if session.is_finished
            else None,
            "cards": cards,
            "totals": finished_session_totals(session) if session.is_finished else None,
            "use_timers": any(
                card["cardio"]
                or card["choices"]
                or card["switches"]
                or (card["target"] and card["target"].get("seconds"))
                for card in cards
            ),
            "cardio_timers": {} if session.is_finished else timer_snapshot(session),
        }

    async def _session_cards(
        self,
        session: WorkoutSession,
        prior_sets: dict[str, list[SessionSet]],
        timezone_name: str | None,
    ) -> list[SessionCard]:
        targets = prescribed_occurrences(session)
        pending = pending_choices(session)
        locked = performed(session)
        sets = _sets_by_occurrence(session)
        cardio = cardio_occurrences(session)
        results = {row.workout_exercise_id: row for row in session.cardio_results}
        alternatives = {
            key: options
            for key, options in (session.pending_choices or {}).items()
            if not session.is_finished and key not in locked
        }
        option_ids = {
            option["workout_exercise_id"]
            for options in alternatives.values()
            for option in options
        }
        occurrences = await self.sessions.get_occurrences(
            list(cardio.keys() | results.keys() | option_ids)
        )
        reviews = set()
        recent = {}
        strength_records = {}
        occurrence_records = {}
        if session.is_finished:
            records = await self.progress.get_personal_records(
                session.user_id, timezone_name=timezone_name, session_id=session.id
            )
            strength_records = records["for_session"]
            occurrence_records = records["for_session_occurrence"]
        else:
            reviews = await resistance_reviews(
                self.sessions.session,
                session.user_id,
                {t["exercise_id"] for t in targets.values() if t.get("seconds")},
            )
            recent = await self.sessions.get_recent_cardio_results(
                session.user_id, list(cardio)
            )

        positions = {} if session.is_finished else completion_positions(session)
        cards: list[SessionCard] = []
        for key in performance_order(session):
            rows = sets.get(key, [])
            exercise = rows[0].workout_exercise if rows else occurrences.get(key)
            target = targets.get(key)
            prior = prior_sets.get(key, [])
            effort = _cardio_card(
                cardio.get(key), results.get(key), recent.get(key, []), timezone_name
            )
            if not (rows or key in pending or effort):
                continue
            options = [
                {
                    **option,
                    "guide": _exercise_guide(
                        session, occurrences.get(option["workout_exercise_id"]), option
                    ),
                }
                for option in alternatives.get(key, [])
            ]
            badges = []
            if effort:
                badges = occurrence_records.get(key, [])
            elif exercise:
                badges = occurrence_records.get(key) or strength_records.get(
                    exercise.exercise_id, []
                )
            cards.append(
                {
                    "workout_exercise_id": key,
                    "completion_index": positions.get(key),
                    "workout_exercise": exercise,
                    "guide": _exercise_guide(session, exercise, target)
                    if not session.is_finished and key not in pending
                    else {},
                    "prescribed_name": target.get("name") if target else None,
                    "choices": options if key in pending else [],
                    "selection_id": target.get("selection_id") if target else None,
                    "switches": options if target else [],
                    "target": None if effort else target,
                    "cardio": effort,
                    "partial": {r.set_number for r in rows if r.completed}
                    & {r.set_number for r in rows if not r.completed},
                    "sets": _finished_rows(rows)
                    if session.is_finished
                    else _active_rows(rows, prior, target),
                    "comparisons": _compare_exercise_sets(
                        _completed_sets(rows), _completed_sets(prior)
                    )
                    if session.is_finished
                    else [],
                    "review_resistance": bool(
                        target
                        and target.get("exercise_id") in reviews
                        and key not in locked
                    ),
                    "records": badges,
                }
            )
        return cards


def _exercise_guide(
    session: WorkoutSession, row: WorkoutExercise | None, target: Occurrence | None
) -> dict:
    """Use the session's reviewed Exercise even if the plan adopted a revision."""
    target = target or {}
    details = target.get("exercise")
    if (
        not details
        and row
        and (row.exercise.is_shared or row.exercise.created_by == session.user_id)
    ):
        details = reviewed_exercise(row.exercise)
    details = details or {}
    requirements = details.get("requirements")
    if (
        row
        and row.published_equipment
        and target.get("exercise") == row.reviewed_exercise
    ):
        requirements = row.published_equipment["requirements"]
    program = session.workout.program
    return {
        **details,
        **muscle_map(
            (MuscleGroup(name), MuscleRole(role))
            for name, role in details.get("muscles", {}).items()
        ),
        "equipment_label": describe_requirements(requirements),
        "in_setup": bool(
            program
            and program.equipment_setup
            and requirements is not None
            and fits_setup(program.equipment_setup, frozenset(requirements))
        ),
        "cardio_targets": target_rows(
            target.get("targets"),
            None,
            target.get("target_units", target.get("measurement_units") or {}),
        ),
    }


def _report(session, previous, cards):
    logged = performed(session)
    incomplete = any(not row.completed for row in session.sets) or len(logged) < len(
        cards
    )
    if not logged:
        status = "No results logged"
    elif incomplete:
        status = "Finished early"
    else:
        status = "Workout complete"
    sets = _sets_by_occurrence(session)
    targets = prescribed_occurrences(session)
    met = sum(
        _target_status(targets.get(key), _completed_sets(rows)) == "Target met"
        for key, rows in sets.items()
    )
    # A strength record may be shared by multiple occurrences of an Exercise.
    awards = {
        (record["exercise_id"], record["metric"]): (card, record)
        for card in cards
        for record in card["records"]
    }
    return {
        "status": status,
        "logged": len(logged),
        "met": met,
        "awards": list(awards.values()),
        "comparison": compare_attempts(previous, session)
        if previous and logged
        else None,
    }


def _search_text(session: WorkoutSession) -> str:
    fields = {session.display_workout_name, session.notes}
    if session.workout.program:
        fields.add(session.workout.program.name)
    targets = prescribed_occurrences(session)
    for target in targets.values():
        fields.update((target.get("name"), target.get("notes")))
    for result in (*session.sets, *session.cardio_results):
        if result.workout_exercise and not targets.get(
            result.workout_exercise_id, {}
        ).get("name"):
            fields.add(result.workout_exercise.prescribed_name)
        fields.add(result.notes)
    return " ".join(sorted(filter(None, fields)))


def _historical_cardio_targets(result: CardioResult) -> list[dict[str, str]]:
    snapshot = cardio_occurrences(result.session).get(result.workout_exercise_id)
    return (
        cardio_measurement_rows(snapshot.targets, snapshot.target_units)
        if snapshot
        else []
    )


def _historical_cardio_rows(result: CardioResult) -> list[dict[str, str]]:
    snapshot = cardio_occurrences(result.session).get(result.workout_exercise_id)
    return cardio_result_rows(result, snapshot)


def _cardio_card(
    snapshot: CardioOccurrence | None,
    result: CardioResult | None,
    recent: list[CardioResult],
    timezone_name: str | None,
) -> dict | None:
    if snapshot is None:
        # Keep recorded efforts readable without assuming current targets or units.
        if result is None:
            return None
        return {
            "editable": False,
            "result": result,
            "saved_rows": cardio_result_rows(result, None),
        }
    previous = _last_cardio(recent[0], snapshot, timezone_name) if recent else None
    pace_unit, pace_metres = pace_interval(snapshot.activity_type)
    units = snapshot.units
    targets = snapshot.targets
    fields = []
    actuals = result.actuals if result else {}
    for measurement in MEASUREMENT_ORDER:
        name = measurement.value
        if name not in snapshot.supported_measurements:
            continue
        fields.append(
            {
                "name": name,
                "label": measurement_label(measurement),
                "unit": units.get(name),
                "expanded": measurement in (Measurement.DURATION, Measurement.DISTANCE)
                or name in targets,
                "value": actuals.get(name),
            }
        )
    return {
        "editable": True,
        "targets": cardio_measurement_rows(targets, snapshot.target_units),
        "target_summary": format_cardio(targets, snapshot.target_units, target=True),
        "target_notes": snapshot.notes,
        "target_seconds": targets.get("duration"),
        "fields": fields,
        "distance_unit": units.get("distance"),
        "pace_unit": pace_unit.value,
        "pace_metres": pace_metres,
        "result": result,
        "saved_rows": cardio_result_rows(result, snapshot) if result else [],
        "previous": previous,
    }


def _last_cardio(result: CardioResult, current: CardioOccurrence, timezone_name):
    snapshot = cardio_occurrences(result.session).get(result.workout_exercise_id)
    units = snapshot.units if snapshot else {}
    actuals = result.actuals
    # A previous result retains its recorded units even if the plan has
    # changed. Never reuse a number under a different or unknown unit.
    reusable = {
        key: value
        for key, value in actuals.items()
        if key == "duration"
        or (
            key in current.supported_measurements
            and units.get(key)
            and units[key] == current.units.get(key)
        )
    }
    return {
        "date": local_datetime(result.session.finished_at, timezone_name).date(),
        "summary": format_cardio(actuals, units),
        "measurements": reusable,
        "rates": cardio_result_rows(result, snapshot)[len(actuals) :],
        "notes": result.notes,
    }


def _sets_by_occurrence(session: WorkoutSession | None) -> dict[str, list[SessionSet]]:
    groups = defaultdict(list)
    if session:
        for row in session.sets:
            groups[row.workout_exercise_id].append(row)
    return groups


def _completed_sets(rows: list[SessionSet]) -> list[SessionSet]:
    return [row for row in rows if row.completed and row.reps_completed is not None]


def _compare_exercise_sets(
    current_sets: list[SessionSet], previous_sets: list[SessionSet]
) -> list[dict[str, str]]:
    """Build the weight and total-rep comparison badges for two sessions."""
    if (
        not current_sets
        or not previous_sets
        or current_sets[0].duration_seconds
        or previous_sets[0].duration_seconds
    ):
        return []

    items = []
    if all(s.weight_kg is not None for s in current_sets) and all(
        s.weight_kg is not None for s in previous_sets
    ):
        current_average = sum(s.weight_kg for s in current_sets) / len(current_sets)
        previous_average = sum(s.weight_kg for s in previous_sets) / len(previous_sets)
        change = current_average - previous_average
        direction = "up" if change > 0 else "down" if change < 0 else "same"
        label = f"Weight {direction} {abs(change):g} kg" if change else "Weight same"
        items.append({"label": label, "direction": direction})

    reps_change = sum(s.reps_completed for s in current_sets) - sum(
        s.reps_completed for s in previous_sets
    )
    direction = "up" if reps_change > 0 else "down" if reps_change < 0 else "same"
    label = f"Reps {direction} {abs(reps_change)}" if reps_change else "Reps same"
    items.append({"label": label, "direction": direction})
    return items


def _build_exercise_progress(
    appearances_by_exercise: dict[str, list[WorkoutExerciseAppearance]],
) -> dict[str, dict]:
    progress = {}
    for workout_exercise_id, appearances in appearances_by_exercise.items():
        latest = appearances[0]
        comparison = (
            _compare_exercise_sets(latest.sets, appearances[1].sets)
            if len(appearances) > 1
            else []
        )
        progress[workout_exercise_id] = {
            "date": latest.finished_at.strftime("%b %-d"),
            "summary": _summarize_sets(latest.sets),
            "comparison": {"items": comparison} if comparison else None,
        }
    return progress


def _summarize_sets(sets: list[SessionSet]) -> str:
    first = sets[0]
    if first.duration_seconds or any(row.side != "together" for row in sets):
        efforts = []
        for row in sets:
            side = f"{row.side.title()} " if row.side != "together" else ""
            actual = (
                f"{row.duration_seconds} seconds"
                if row.duration_seconds
                else f"{row.reps_completed} reps"
            )
            load = (
                f" @ {compact_number(row.weight_kg)} kg"
                if row.weight_kg is not None
                else ""
            )
            efforts.append(f"{side}{actual}{load}")
        return " · ".join(efforts)
    if all(
        (session_set.weight_kg, session_set.reps_completed)
        == (first.weight_kg, first.reps_completed)
        for session_set in sets
    ):
        if first.weight_kg is not None:
            return f"{len(sets)} × {first.reps_completed} @ {compact_number(first.weight_kg)} kg"
        return f"{len(sets)} × {first.reps_completed} reps"

    summaries = [
        (
            f"{compact_number(session_set.weight_kg)} kg × {session_set.reps_completed}"
            if session_set.weight_kg is not None
            else f"{session_set.reps_completed} reps"
        )
        for session_set in sets[:3]
    ]
    if len(sets) > 3:
        summaries.append(f"+{len(sets) - 3} more")
    return " · ".join(summaries)


def finished_session_totals(session: WorkoutSession) -> FinishedSessionTotals:
    total_reps = 0
    volume_kg = None
    for session_set in session.sets:
        if not session_set.completed:
            continue
        reps = session_set.reps_completed
        if reps is not None:
            total_reps += reps
        if reps is not None and session_set.weight_kg is not None:
            volume_kg = (volume_kg or 0.0) + session_set.weight_kg * reps

    cardio = cardio_totals([session])

    return {
        "completed_set_count": session.completed_set_count,
        "has_reps": any(
            r.completed and r.duration_seconds is None for r in session.sets
        ),
        "total_reps": total_reps,
        "duration_display": format_duration(session.elapsed_seconds).zfill(5)
        if session.elapsed_seconds is not None
        else None,
        "volume_display": format_metric(volume_kg, "volume")
        if volume_kg is not None
        else None,
        "cardio_duration_display": format_duration(cardio["duration"])
        if "duration" in cardio
        else None,
        "cardio_distance_display": format_measurement_value(
            Measurement.DISTANCE, cardio["distance"], "km"
        )
        if "distance" in cardio
        else None,
        "cardio_calories_display": format_measurement_value(
            Measurement.CALORIES, cardio["calories"], "kcal"
        )
        if "calories" in cardio
        else None,
    }


def _finished_rows(rows: list[SessionSet]) -> list[FinishedSessionSetRow]:
    return [
        {
            "set_number": row.set_number,
            "side": row.side,
            "duration_seconds": row.duration_seconds,
            "completed": row.completed,
            "weight_display": _recorded_value_display(row.weight_kg),
            "reps_display": _recorded_value_display(row.reps_completed),
            "notes": row.notes,
        }
        for row in rows
    ]


def _previous_result(row: SessionSet) -> str:
    values = []
    if row.weight_kg is not None:
        values.append(f"{compact_number(row.weight_kg)} kg")
    if row.duration_seconds is not None:
        values.append(f"{row.duration_seconds}s")
    elif row.reps_completed is not None:
        values.append(f"{row.reps_completed} reps")
    return " · ".join(values) or "Logged"


def _active_rows(
    rows: list[SessionSet], prior: list[SessionSet], target: Occurrence | None
) -> list[ActiveSessionSetRow]:
    previous = {(row.set_number, row.side): row for row in prior}
    reps = target.get("reps") if target else None
    prescribed_reps = reps if isinstance(reps, int) else None
    suggestions: list[ActiveSessionSetRow] = []
    for row in rows:
        old = previous.get((row.set_number, row.side))
        suggestions.append(
            {
                "set": row,
                "last": old if old and old.completed else None,
                "previous": _previous_result(old) if old and old.completed else None,
                "suggested_weight": old.weight_kg
                if old
                else (target or {}).get("load_kg"),
                "suggested_reps": old.reps_completed
                if old and old.reps_completed is not None
                else prescribed_reps,
            }
        )
    return suggestions


def _recorded_value_display(value: int | float | None) -> str:
    return "—" if value is None else str(value).removesuffix(".0")


def _cardio_target_status(snapshot: CardioOccurrence | None, result: CardioResult):
    """Compare only duration and like-for-like distances captured at Session start."""
    if (
        not snapshot
        or not snapshot.targets
        or snapshot.targets.keys() - {"duration", "distance"}
    ):
        return None
    if "distance" in snapshot.targets:
        unit = snapshot.target_units.get("distance")
        if unit not in {"m", "km"} or unit != snapshot.units.get("distance"):
            return None
        if "distance" not in result.measurements:
            return None
    actuals = result.actuals
    if all(actuals[key] >= value for key, value in snapshot.targets.items()):
        return "Target met"
    return "Below target"


def _target_status(target, sets):
    if (
        not target
        or not target.get("sets")
        or not (target.get("reps") or target.get("seconds"))
    ):
        return None
    if len(sets) < target["sets"] * (2 if target.get("side") == "separate" else 1):
        return "Partial"
    load = target.get("load_kg")
    for effort in sets:
        if (
            (load is not None and (effort.weight_kg is None or effort.weight_kg < load))
            or (effort.duration_seconds or 0) < (target.get("seconds") or 0)
            or (effort.reps_completed or 0) < (target.get("reps") or 0)
        ):
            return "Below target"
    return "Target met"
