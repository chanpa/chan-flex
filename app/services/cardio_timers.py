from time import time_ns

from app.db.models.session import CardioTimerState


def timer_now_ms() -> int:
    return time_ns() // 1_000_000


def elapsed_ms(timer: CardioTimerState, now_ms: int) -> int:
    started_ms = timer["started_ms"]
    return timer["elapsed_ms"] + (
        max(0, now_ms - started_ms) if started_ms is not None else 0
    )


def timer_snapshot(
    timers: dict[str, CardioTimerState] | None, now_ms: int
) -> dict[str, dict[str, int | str]]:
    return {
        occurrence_id: {
            "state": timer["state"],
            "revision": timer["revision"],
            "elapsed_ms": elapsed_ms(timer, now_ms),
        }
        for occurrence_id, timer in (timers or {}).items()
    }


def running_timer(timers: dict[str, CardioTimerState]):
    return next(
        ((key, timer) for key, timer in timers.items() if timer["state"] == "running"),
        None,
    )
