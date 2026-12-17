from collections.abc import Awaitable, Callable, Mapping
from datetime import datetime, timezone
from itertools import groupby
from operator import itemgetter

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    CardioResult,
    ProgramRun,
    SessionSet,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.session import CardioTimerState
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.session import CardioTimerChange, SessionSetLog
from app.services.activity_types import (
    Measurement,
    exercise_supported_measurements,
    measurement_unit,
)
from app.services.cardio_results import (
    CardioOccurrence,
    cardio_occurrences,
    parse_cardio_actuals,
)
from app.services.cardio_timers import (
    elapsed_ms,
    running_timer,
    timer_now_ms,
    timer_snapshot,
)
from app.services.user_writes import lock_user_writes


class SessionWriteNotFound(Exception):
    pass


class SessionStateConflict(Exception):
    pass


class WorkoutUnavailable(Exception):
    pass


class SessionSetEditConflict(Exception):
    def __init__(self, saved: SessionSet):
        self.saved = saved


class CardioResultEditConflict(Exception):
    def __init__(self, saved: CardioResult, occurrence: CardioOccurrence):
        self.saved = saved
        self.occurrence = occurrence


class CardioTimerConflict(SessionStateConflict):
    def __init__(self, message: str, timers: dict[str, CardioTimerState], now_ms: int):
        super().__init__(message)
        self.timers = timer_snapshot(timers, now_ms)


class WorkoutHasNoExercises(Exception):
    pass


class ActiveSessionsExist(Exception):
    def __init__(self, sessions: list[WorkoutSession]):
        self.sessions = sessions


def _snapshot_occurrence(row: WorkoutExercise) -> dict[str, object]:
    exercise = row.exercise
    activity_type = exercise.activity_type
    measurements = exercise_supported_measurements(
        activity_type, exercise.supported_measurements
    )
    if not measurements and row.targets is not None:
        measurements = (Measurement.DURATION,)
    return {
        "workout_exercise_id": row.id,
        "exercise_id": row.exercise_id,
        "position": row.position,
        "exercise_type": exercise.exercise_type.value,
        "activity_type": activity_type.value if activity_type is not None else None,
        "supported_measurements": [item.value for item in measurements] or None,
        "measurement_units": {
            item.value: measurement_unit(item, activity_type) for item in measurements
        }
        | (row.measurement_units or {})
        or None,
        "targets": dict(row.targets) if row.targets is not None else None,
        "sets": row.sets,
        "reps": row.reps,
        "rest_seconds": row.rest_seconds,
        "notes": row.notes,
    }


def _session_exercise_order(
    session: WorkoutSession, session_sets: list[SessionSet]
) -> list[str]:
    if session.exercise_order:
        return list(session.exercise_order)
    positions = {
        session_set.workout_exercise_id: session_set.workout_exercise.position
        for session_set in session_sets
    }
    return sorted(positions, key=positions.__getitem__)


def _move_completed_to_end(session: WorkoutSession, occurrence_id: str) -> None:
    current_order = _session_exercise_order(session, session.sets)
    session.exercise_order = [
        item for item in current_order if item != occurrence_id
    ] + [occurrence_id]


def _completed_exercise_order(session: WorkoutSession) -> list[str]:
    sets = session.sets
    unfinished = {item.workout_exercise_id for item in sets if not item.completed}
    completed = {item.workout_exercise_id for item in sets} - unfinished
    completed.update(result.workout_exercise_id for result in session.cardio_results)
    return [
        item for item in _session_exercise_order(session, sets) if item in completed
    ]


def _completion_index(session: WorkoutSession, occurrence_id: str) -> int | None:
    return next(
        (
            index
            for index, item in enumerate(_completed_exercise_order(session))
            if item == occurrence_id
        ),
        None,
    )


class SessionWrites:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def start(self, user_id: str, program_id: str, workout_id: str) -> str:
        await lock_user_writes(self.db, user_id)
        program = await ProgramRepository(self.db).get_by_id(
            program_id, user_id, fresh=True
        )
        if not program:
            raise SessionWriteNotFound("Program not found")

        workouts = WorkoutRepository(self.db)
        workout = await workouts.get_by_id(workout_id, program_id)
        if not workout:
            raise SessionWriteNotFound("Workout not found")

        if not workout.is_available_in(program):
            raise WorkoutUnavailable(
                "This workout is archived or belongs to an archived program."
            )

        if program.run_paused:
            raise WorkoutUnavailable("Resume this Program before starting a Workout.")
        if program.following_paused:
            raise WorkoutUnavailable("Follow this Program before starting a Workout.")

        active_sessions = await SessionRepository(self.db).get_active_for_user(user_id)
        for active_session in active_sessions:
            if active_session.workout_id == workout_id:
                session_id = active_session.id
                await self.db.commit()
                return session_id
        if active_sessions:
            await self.db.commit()
            raise ActiveSessionsExist(active_sessions)

        exercises = await workouts.get_exercises(workout_id)
        if not exercises:
            raise WorkoutHasNoExercises("This workout has no exercises")

        run = program.current_run
        if run is None:
            run = ProgramRun(program_id=program.id)
            self.db.add(run)
            self.db.expire(program, ["current_run"])
            await self.db.flush()
        session = WorkoutSession(
            user_id=user_id, workout_id=workout_id, program_run_id=run.id
        )
        session.exercise_order = []
        session.prescription = []
        pending = {}
        for _, group in groupby(exercises, key=lambda row: row.position):
            options = list(group)
            first = options[0]
            session.exercise_order.append(first.id)
            if len(options) == 1:
                session.prescription.append(_snapshot_occurrence(first))
            else:
                pending[first.id] = [
                    _snapshot_occurrence(row) | {"name": row.exercise.name}
                    for row in options
                ]
        session.pending_choices = pending or None
        self.db.add(session)
        await self.db.flush()
        if run.started_on is None and run.provisional_started_at is None:
            run.provisional_started_at = session.started_at
        for occurrence in session.prescription:
            self._add_sets(session.id, occurrence)
        session_id = session.id
        await self.db.commit()
        return session_id

    def _add_sets(self, session_id: str, occurrence: dict[str, object]) -> None:
        count = occurrence["sets"]
        if isinstance(count, int):
            self.db.add_all(
                SessionSet(
                    session_id=session_id,
                    workout_exercise_id=occurrence["workout_exercise_id"],
                    set_number=number,
                    completed=False,
                )
                for number in range(1, count + 1)
            )

    async def choose(self, user_id: str, session_id: str, option_id: str) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("This session has already been finished.")
        pending = dict(session.pending_choices or {})
        for key, options in pending.items():
            for option in options:
                if option["workout_exercise_id"] != option_id:
                    continue
                occurrence = dict(option)
                del occurrence["name"]
                session.prescription = sorted(
                    [*(session.prescription or []), occurrence],
                    key=itemgetter("position"),
                )
                session.exercise_order = [
                    option_id if item == key else item
                    for item in session.exercise_order or []
                ]
                del pending[key]
                session.pending_choices = pending or None
                self._add_sets(session_id, occurrence)
                await self.db.commit()
                return
        raise SessionStateConflict("This option is no longer available.")

    async def reorder_exercises(
        self, user_id: str, session_id: str, exercise_ids: list[str]
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("Finished Sessions cannot be reordered.")

        session_sets = session.sets
        occurrences = {item.workout_exercise_id for item in session_sets}
        occurrences.update(cardio_occurrences(session))
        occurrences.update(session.pending_choices or {})
        if (
            len(exercise_ids) != len(occurrences)
            or len(set(exercise_ids)) != len(exercise_ids)
            or set(exercise_ids) != occurrences
        ):
            raise ValueError("Order must contain each Session Exercise exactly once.")

        current_order = _session_exercise_order(session, session_sets)
        completed_order = _completed_exercise_order(session)
        completed_ids = set(completed_order)
        unfinished_order = [
            exercise_id
            for exercise_id in current_order
            if exercise_id in occurrences and exercise_id not in completed_ids
        ]
        if completed_order and exercise_ids[-len(completed_order) :] != completed_order:
            raise SessionStateConflict(
                "Completed Exercise cards cannot be moved and must remain last."
            )
        requested_unfinished = exercise_ids[: len(unfinished_order)]
        if set(requested_unfinished) != set(unfinished_order):
            raise SessionStateConflict(
                "Completed Exercise cards cannot be moved and must remain last."
            )

        session.exercise_order = exercise_ids
        await self.db.commit()

    async def record_cardio(
        self,
        user_id: str,
        session_id: str,
        occurrence_id: str,
        read_form: Callable[[], Awaitable[Mapping]],
        *,
        edit: bool,
    ) -> tuple[CardioResult, CardioOccurrence, int | None]:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        occurrence = cardio_occurrences(session).get(occurrence_id)
        if occurrence is None:
            raise SessionWriteNotFound()
        saved = next(
            (
                result
                for result in session.cardio_results
                if result.workout_exercise_id == occurrence_id
            ),
            None,
        )
        if saved is not None and not edit:
            return saved, occurrence, _completion_index(session, occurrence_id)
        if saved is None and (edit or session.is_finished):
            raise SessionWriteNotFound()
        if session.is_finished:
            raise CardioResultEditConflict(saved, occurrence)

        form = await read_form()
        actuals = parse_cardio_actuals(form, occurrence.supported_measurements)
        notes = form.get("notes", "")
        if not isinstance(notes, str):
            raise ValueError("Notes must be text.")
        if saved is None:
            completion_index = len(_completed_exercise_order(session))
            saved = self._complete_cardio(session, occurrence_id)
            timers = dict(session.cardio_timers or {})
            timers.pop(occurrence_id, None)
            session.cardio_timers = timers or None
        else:
            completion_index = _completion_index(session, occurrence_id)
        saved.duration_seconds = actuals.pop("duration")
        saved.measurements = actuals
        saved.notes = notes.strip() or None
        await self.db.commit()
        return saved, occurrence, completion_index

    def _complete_cardio(
        self, session: WorkoutSession, occurrence_id: str
    ) -> CardioResult:
        saved = CardioResult(
            session_id=session.id,
            workout_exercise_id=occurrence_id,
            completed_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        self.db.add(saved)
        _move_completed_to_end(session, occurrence_id)
        return saved

    async def change_cardio_timer(
        self,
        user_id: str,
        session_id: str,
        occurrence_id: str,
        change: CardioTimerChange,
    ) -> dict[str, dict[str, int | str]]:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if occurrence_id not in cardio_occurrences(session):
            raise SessionWriteNotFound()
        if session.is_finished or any(
            result.workout_exercise_id == occurrence_id
            for result in session.cardio_results
        ):
            raise SessionStateConflict(
                "Timers can only be changed on incomplete cardio in an Active Session."
            )

        timers = dict(session.cardio_timers or {})
        current = timers.get(occurrence_id)
        revision = current["revision"] if current else 0
        state = current["state"] if current else None
        action = change.action
        now = timer_now_ms()
        allowed = {
            "start": (None, "stopped"),
            "pause": ("running",),
            "resume": ("paused",),
            "stop": ("running", "paused"),
        }
        if change.revision != revision or state not in allowed[action]:
            raise CardioTimerConflict(
                "The timer changed. Review its current state and try again.",
                timers,
                now,
            )

        if action in ("start", "resume"):
            previous = running_timer(timers)
            if previous:
                previous_id, timer = previous
                timers[previous_id] = {
                    "state": "paused",
                    "revision": timer["revision"] + 1,
                    "elapsed_ms": elapsed_ms(timer, now),
                    "started_ms": None,
                }
            timers[occurrence_id] = {
                "state": "running",
                "revision": revision + 1,
                "elapsed_ms": current["elapsed_ms"]
                if current and action == "resume"
                else 0,
                "started_ms": now,
            }
        elif current is not None:
            timers[occurrence_id] = {
                "state": "paused" if action == "pause" else "stopped",
                "revision": revision + 1,
                "elapsed_ms": elapsed_ms(current, now),
                "started_ms": None,
            }
        session.cardio_timers = timers
        await self.db.commit()
        return timer_snapshot(timers, timer_now_ms())

    async def log_set(
        self,
        user_id: str,
        session_id: str,
        set_id: str,
        read_log: Callable[[], Awaitable[SessionSetLog]],
    ) -> tuple[SessionSet, int | None]:
        session, session_set = await self._locked_set(user_id, session_id, set_id)
        exercise_id = session_set.workout_exercise_id

        if session_set.completed:
            return session_set, _completion_index(session, exercise_id)
        if session.is_finished:
            raise SessionWriteNotFound()

        self._apply_set_values(session_set, await read_log())
        session_set.completed = True
        session_set.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        if all(
            item.completed
            for item in session.sets
            if item.workout_exercise_id == exercise_id
        ):
            _move_completed_to_end(session, exercise_id)
        completion_index = _completion_index(session, exercise_id)
        await self.db.commit()
        return session_set, completion_index

    async def edit_set(
        self,
        user_id: str,
        session_id: str,
        set_id: str,
        read_edit: Callable[[], Awaitable[SessionSetLog]],
    ) -> SessionSet:
        session, session_set = await self._locked_set(user_id, session_id, set_id)
        if session.is_finished:
            raise SessionSetEditConflict(session_set)
        if not session_set.completed:
            raise SessionWriteNotFound()

        self._apply_set_values(session_set, await read_edit())
        await self.db.commit()
        return session_set

    async def _locked_set(
        self, user_id: str, session_id: str, set_id: str
    ) -> tuple[WorkoutSession, SessionSet]:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        session_set = await self.db.scalar(
            select(SessionSet).where(
                SessionSet.id == set_id, SessionSet.session_id == session_id
            )
        )
        if session_set is None:
            raise SessionWriteNotFound()
        return session, session_set

    @staticmethod
    def _apply_set_values(session_set: SessionSet, values: SessionSetLog) -> None:
        session_set.weight_kg = values.weight_kg
        session_set.reps_completed = values.reps_completed
        session_set.notes = values.notes

    async def finish(
        self,
        user_id: str,
        session_id: str,
        read_form: Callable[[], Awaitable[Mapping]],
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            return

        form = await read_form()
        timers = session.cardio_timers or {}
        running = running_timer(timers)
        choice = form.get("timer_choice")
        now = timer_now_ms()
        if running:
            occurrence_id, timer = running
            if (
                choice not in ("record", "discard")
                or form.get("timer_occurrence") != occurrence_id
                or form.get("timer_revision") != str(timer["revision"])
            ):
                raise CardioTimerConflict(
                    "Choose whether to record or discard the running timer.",
                    timers,
                    now,
                )
            if choice == "record":
                duration = elapsed_ms(timer, now) // 1000
                if duration < 1:
                    raise CardioTimerConflict(
                        "Time at least one second before recording the timer.",
                        timers,
                        now,
                    )
                saved = self._complete_cardio(session, occurrence_id)
                saved.duration_seconds = duration
                saved.measurements = {}
        elif choice:
            raise CardioTimerConflict(
                "The timer is no longer running. Confirm Finish again.", timers, now
            )

        session.cardio_timers = None
        if session.pending_choices:
            session.exercise_order = [
                item
                for item in session.exercise_order or []
                if item not in session.pending_choices
            ]
            session.pending_choices = None
        session.notes = form.get("notes") or None
        session.finished_at = datetime.now(timezone.utc)
        if session.program_run_id:
            run = await self.db.get(ProgramRun, session.program_run_id)
            if run and run.started_on is None:
                run.started_on = session.started_at
                run.provisional_started_at = None
        await self.db.commit()

    async def abandon(self, user_id: str, session_id: str) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("This session has already been finished.")
        if session.program_run_id:
            run = await self.db.get(ProgramRun, session.program_run_id)
            if run and run.started_on is None:
                remaining = await self.db.scalar(
                    select(WorkoutSession.id)
                    .where(
                        WorkoutSession.program_run_id == run.id,
                        WorkoutSession.id != session.id,
                    )
                    .limit(1)
                )
                if remaining is None:
                    run.provisional_started_at = None
        await self.db.delete(session)
        await self.db.commit()

    async def delete(self, user_id: str, session_id: str) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if not session.is_finished:
            raise SessionStateConflict("Use Abandon to discard an Active Session.")
        await self.db.delete(session)
        await self.db.commit()

    async def _owned_session(self, user_id: str, session_id: str) -> WorkoutSession:
        session = await SessionRepository(self.db).get_by_id(session_id, user_id)
        if not session:
            raise SessionWriteNotFound()
        return session
