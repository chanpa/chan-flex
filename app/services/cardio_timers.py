from collections.abc import Mapping
from time import time_ns
from typing import Literal

from app.db.models.session import CardioTimerState, WorkoutSession
from app.schemas.session import CardioTimerChange
from app.services.workout_prescriptions import current_selection_id


class CardioTimerConflict(Exception):
    def __init__(self, message: str, session: WorkoutSession, now_ms: int):
        super().__init__(message)
        self.timers = timer_snapshot(session, now_ms)


def _now_ms() -> int:
    return time_ns() // 1_000_000


def _elapsed_ms(timer: CardioTimerState, now_ms: int) -> int:
    started_ms = timer["started_ms"]
    return timer["elapsed_ms"] + (
        max(0, now_ms - started_ms) if started_ms is not None else 0
    )


def _occurrence(key: str) -> str:
    # Each Session Set row identifies a numbered set and prescribed side.
    return key.split(":")[1] if key.startswith("hold:") else key


def timer_snapshot(
    session: WorkoutSession, now_ms: int | None = None
) -> dict[str, dict[str, int | str]]:
    if now_ms is None:
        now_ms = _now_ms()
    snapshot = {
        occurrence_id: {
            "state": timer["state"],
            "revision": timer["revision"],
            "elapsed_ms": _elapsed_ms(timer, now_ms),
        }
        for occurrence_id, timer in (session.cardio_timers or {}).items()
    }
    for occurrence_id, timer in snapshot.items():
        if timer["state"] == "running":
            if selection := current_selection_id(session, _occurrence(occurrence_id)):
                timer["selection_id"] = selection
    return snapshot


def _running_timer(timers: dict[str, CardioTimerState]):
    return next(
        ((key, timer) for key, timer in timers.items() if timer["state"] == "running"),
        None,
    )


def _freeze(
    timer: CardioTimerState, state: Literal["paused", "stopped"], now_ms: int
) -> CardioTimerState:
    return {
        "state": state,
        "revision": timer["revision"] + 1,
        "elapsed_ms": _elapsed_ms(timer, now_ms),
        "started_ms": None,
    }


def change_timer(
    session: WorkoutSession, occurrence_id: str, change: CardioTimerChange
) -> None:
    timers = dict(session.cardio_timers or {})
    current = timers.get(occurrence_id)
    revision = current["revision"] if current else 0
    state = current["state"] if current else None
    allowed = {
        "start": (None, "stopped"),
        "pause": ("running",),
        "resume": ("paused",),
        "stop": ("running", "paused"),
    }
    now = _now_ms()
    if change.selection_id != current_selection_id(session, _occurrence(occurrence_id)):
        raise CardioTimerConflict(
            "The selection changed. Refresh the session.", session, now
        )
    if change.revision != revision or state not in allowed[change.action]:
        raise CardioTimerConflict(
            "The timer changed. Review its current state and try again.", session, now
        )

    if change.action in ("start", "resume"):
        if previous := _running_timer(timers):
            previous_id, timer = previous
            timers[previous_id] = _freeze(timer, "paused", now)
        timers[occurrence_id] = {
            "state": "running",
            "revision": revision + 1,
            "elapsed_ms": current["elapsed_ms"]
            if current and change.action == "resume"
            # Negative elapsed tracks remaining preparation across pauses.
            else (
                -change.preparation * 1000 if occurrence_id.startswith("hold:") else 0
            ),
            "started_ms": now,
        }
    elif current is not None:
        timers[occurrence_id] = _freeze(
            current, "paused" if change.action == "pause" else "stopped", now
        )
    session.cardio_timers = timers


def discard_timer(session: WorkoutSession, occurrence_id: str) -> None:
    timers = dict(session.cardio_timers or {})
    timers.pop(occurrence_id, None)
    session.cardio_timers = timers or None


def finish_timers(session: WorkoutSession, form: Mapping) -> tuple[str, int] | None:
    """Clear timers after review and return only the effort chosen for recording."""
    now = _now_ms()
    running = _running_timer(session.cardio_timers or {})
    choice = form.get("timer_choice")
    recorded = None
    if running:
        occurrence_id, timer = running
        if (
            choice not in ("record", "discard")
            or form.get("selection_id")
            != current_selection_id(session, _occurrence(occurrence_id))
            or form.get("timer_occurrence") != occurrence_id
            or form.get("timer_revision") != str(timer["revision"])
        ):
            raise CardioTimerConflict(
                "Choose whether to record or discard the running timer.", session, now
            )
        if choice == "record" and occurrence_id.startswith("hold:"):
            raise CardioTimerConflict(
                "Stop and review this hold before recording it.", session, now
            )
        if choice == "record":
            duration = _elapsed_ms(timer, now) // 1000
            if duration < 1:
                raise CardioTimerConflict(
                    "Time at least one second before recording the timer.", session, now
                )
            recorded = occurrence_id, duration
    elif choice:
        raise CardioTimerConflict(
            "The timer is no longer running. Confirm Finish again.", session, now
        )

    session.cardio_timers = None
    return recorded
