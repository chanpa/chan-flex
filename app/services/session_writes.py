from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import new_uuid
from app.db.models import (
    CardioResult,
    SessionSet,
    WorkoutSession,
)
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.session import CardioTimerChange, SessionSetLog, UndoResult
from app.services import program_runs, session_order, visits
from app.services.cardio_results import (
    CardioOccurrence,
    parse_cardio_actuals,
)
from app.services.cardio_timers import (
    change_timer,
    discard_timer,
    finish_timers,
    timer_snapshot,
)
from app.services.program_status import start_blocker
from app.services.workout_publication import WorkoutPublications
from app.services.user_writes import lock_user_writes
from app.services.workout_prescriptions import (
    capture_prescription,
    cardio_occurrences,
    choose_occurrence,
    discard_pending_choices,
    current_selection_id,
    preselect_choices,
    performed,
    prescribed_occurrences,
)


def _check_selection(
    session: WorkoutSession, occurrence_id: str, selection_id: str | None
) -> None:
    if current_selection_id(session, occurrence_id) != selection_id:
        raise SessionStateConflict("The selection changed. Refresh the session.")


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


class WorkoutHasNoExercises(Exception):
    pass


class ActiveSessionsExist(Exception):
    def __init__(self, sessions: list[WorkoutSession]):
        self.sessions = sessions


@dataclass(frozen=True)
class ResultState:
    revision: int
    undo_result_id: str | None
    completion_index: int | None = None


def _result_state(session: WorkoutSession, index: int | None = None) -> ResultState:
    return ResultState(session.result_revision, session.undo_result_id, index)


def _result_changed(session: WorkoutSession, undo_id: str | None = None) -> None:
    # Called under the same lock as the write. Concurrent requests and replies
    # can each arrive in a different order. A replay leaves the revision alone.
    session.result_revision += 1
    session.undo_result_id = undo_id


def _undo_target(
    session: WorkoutSession, expected: UndoResult
) -> SessionSet | CardioResult:
    # Corrections preserve completion time and may restore the original values.
    # Only a fresh log makes a result eligible for Undo.
    if not session.is_finished and session.undo_result_id == expected.result_id:
        for row in session.sets:
            if row.id == expected.result_id and row.completed:
                return row
        for result in session.cardio_results:
            if result.workout_exercise_id == expected.result_id:
                _check_selection(session, expected.result_id, expected.selection_id)
                return result
    raise SessionStateConflict("The last result changed. Refresh the session.")


class SessionWrites:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def start(
        self,
        user_id: str,
        program_id: str | None = None,
        workout_id: str | None = None,
        *,
        choices=None,
        token=None,
        publication: tuple[str, str] | None = None,
    ) -> str:
        await lock_user_writes(self.db, user_id)
        queue = None
        preferences = []
        if token:
            queue = await visits.pending(self.db, user_id, token, starting=True)
        elif choices is not None:
            queue, preferences = await visits.arrange(
                self.db, user_id, program_id, workout_id, choices
            )
        if queue:
            program_id, workout_id = queue[0]["program"], queue[0]["workout"]
        program = None
        if program_id is not None:
            program = await ProgramRepository(self.db).get_by_id(
                program_id, user_id, fresh=True
            )
            if not program:
                raise SessionWriteNotFound("Program not found")

        active_sessions = await SessionRepository(self.db).get_active_for_user(user_id)
        if publication:
            listing_id, revision = publication
            if active_sessions:
                for active in active_sessions:
                    if (
                        active.workout.session_listing
                        and active.workout.catalog_origin["id"] == listing_id
                    ):
                        session_id = active.id
                        await self.db.commit()
                        return session_id
                raise ActiveSessionsExist(active_sessions)
            workout_id = await WorkoutPublications(self.db, user_id).session_workout(
                listing_id, revision
            )
        workout = await WorkoutRepository(self.db).get_by_id(
            workout_id,
            program_id,
            user_id=user_id,
            fresh=True,
            session_only=bool(publication),
        )
        if not workout:
            raise SessionWriteNotFound("Workout not found")

        if queue and workout.role != queue[0]["role"]:
            raise visits.VisitChanged
        blocker = start_blocker(program, workout)
        if blocker:
            raise WorkoutUnavailable(blocker)

        for active_session in active_sessions:
            if active_session.workout_id == workout_id:
                session_id = active_session.id
                await self.db.commit()
                return session_id
        if active_sessions:
            await self.db.commit()
            raise ActiveSessionsExist(active_sessions)

        exercises = workout.exercises
        if not exercises:
            raise WorkoutHasNoExercises("This workout has no exercises")

        session = WorkoutSession(
            user_id=user_id,
            workout_id=workout_id,
            workout_name=workout.name,
            workout_role=workout.role,
            started_at=datetime.now(timezone.utc).replace(tzinfo=None),
            sets=[],
            cardio_results=[],
        )
        capture_prescription(session, exercises)
        if session.pending_choices:
            history = await SessionRepository(self.db).performed_options(
                user_id, [workout_id]
            )
            preselect_choices(
                session,
                history,
                exercises,
                program.equipment_setup if program else None,
            )
        if program:
            await program_runs.start_session(self.db, program, session)
        else:
            self.db.add(session)
            await self.db.flush()
        for occurrence in session.prescription:
            self._add_sets(session, occurrence)
        session_id = session.id
        visits.remember(preferences)
        await visits.save(
            self.db,
            user_id,
            {"queue": queue, "active": session_id, "started_from": token}
            if queue
            else None,
        )
        await self.db.commit()
        return session_id

    def _add_sets(self, session: WorkoutSession, occurrence: dict[str, object]) -> None:
        count = occurrence["sets"]
        if isinstance(count, int) and occurrence.get("targets") is None:
            session.sets.extend(
                SessionSet(
                    workout_exercise_id=occurrence["workout_exercise_id"],
                    set_number=number,
                    side=side,
                    completed=False,
                )
                for number in range(1, count + 1)
                for side in (
                    ("left", "right")
                    if occurrence.get("side") == "separate"
                    else (occurrence.get("side", "together"),)
                )
            )

    async def choose(
        self,
        user_id: str,
        session_id: str,
        option_id: str,
        previous_id: str | None = None,
        timer_revision: int = 0,
        selection_id: str | None = None,
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("This session has already been finished.")
        if previous_id:
            _check_selection(session, previous_id, selection_id)
        # Before the first save, every change increases this sum. Switching
        # after a save is already forbidden by the selection lock.
        previous_timers = {
            key: timer
            for key, timer in (session.cardio_timers or {}).items()
            if key == previous_id or key.startswith(f"hold:{previous_id}:")
        }
        if timer_revision != sum(
            timer["revision"] for timer in previous_timers.values()
        ):
            raise SessionStateConflict("The timer changed. Review it before switching.")
        occurrence = choose_occurrence(session, option_id, previous_id)
        if occurrence is None:
            raise SessionStateConflict("This option is no longer available.")
        if previous_id:
            for key in previous_timers:
                discard_timer(session, key)
            session.sets = [
                row for row in session.sets if row.workout_exercise_id != previous_id
            ]
        self._add_sets(session, occurrence)
        await self.db.commit()

    async def rate_discomfort(
        self,
        user_id: str,
        session_id: str,
        occurrence_id: str,
        rating: int | None,
        *,
        effort_ids: list[str] | None = None,
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        saved = {
            row.id
            for row in session.sets
            if row.workout_exercise_id == occurrence_id and row.completed
        }
        if any(r.workout_exercise_id == occurrence_id for r in session.cardio_results):
            saved.add(current_selection_id(session, occurrence_id) or occurrence_id)
        if session.is_finished or not saved:
            raise SessionStateConflict("Log the exercise in an active session first.")
        # Ratings belong to the exercise. Undo can remove one side or set
        # without invalidating a rating for another effort still on the card.
        if effort_ids is not None and saved.isdisjoint(effort_ids):
            raise SessionStateConflict("The result changed. Review it before rating.")
        self._apply_discomfort(session, occurrence_id, rating)
        await self.db.commit()

    @staticmethod
    def _apply_discomfort(
        session: WorkoutSession, occurrence_id: str, rating: int | None
    ) -> None:
        ratings = dict(session.discomfort or {})
        if rating is None:
            ratings.pop(occurrence_id, None)
        else:
            ratings[occurrence_id] = rating
        session.discomfort = ratings or None

    async def undo_result(
        self, user_id: str, session_id: str, expected: UndoResult
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        latest = _undo_target(session, expected)
        _result_changed(session)
        key = latest.workout_exercise_id
        session_order.reopen(session, key, expected.previous_index)
        # Invalidate the original write address so a delayed retry cannot log
        # the undone effort again. Cardio writes use the selection as their key.
        if isinstance(latest, CardioResult):
            session.cardio_results.remove(latest)
            session.prescription = [
                {**entry, "selection_id": new_uuid()}
                if entry["workout_exercise_id"] == key
                else entry
                for entry in session.prescription or []
            ]
        else:
            latest.id = new_uuid()
            latest.completed_at = None
            latest.completed = False
            latest.weight_kg = latest.duration_seconds = latest.reps_completed = None
            latest.notes = None
        if key not in performed(session):
            self._apply_discomfort(session, key, None)
        await self.db.commit()

    async def reorder_exercises(
        self, user_id: str, session_id: str, exercise_ids: list[str]
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("Finished Sessions cannot be reordered.")

        try:
            session_order.reorder(session, exercise_ids)
        except session_order.CompletedExerciseMoved as exc:
            raise SessionStateConflict(str(exc)) from exc
        await self.db.commit()

    async def record_cardio(
        self,
        user_id: str,
        session_id: str,
        occurrence_id: str,
        read_form: Callable[[], Awaitable[Mapping]],
        *,
        edit: bool,
    ) -> tuple[CardioResult, CardioOccurrence, ResultState]:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        occurrence = cardio_occurrences(session).get(occurrence_id)
        if occurrence is None:
            raise SessionWriteNotFound()
        form = await read_form()
        _check_selection(session, occurrence_id, form.get("selection_id"))
        saved = next(
            (
                result
                for result in session.cardio_results
                if result.workout_exercise_id == occurrence_id
            ),
            None,
        )
        if saved is not None and not edit:
            return (
                saved,
                occurrence,
                _result_state(
                    session,
                    session_order.completion_positions(session).get(occurrence_id),
                ),
            )
        if saved is None and (edit or session.is_finished):
            raise SessionWriteNotFound()
        if session.is_finished:
            raise CardioResultEditConflict(saved, occurrence)

        actuals = parse_cardio_actuals(form, occurrence.supported_measurements)
        notes = form.get("notes", "")
        if not isinstance(notes, str):
            raise ValueError("Notes must be text.")
        if saved is None:
            saved, completion_index = self._complete_cardio(session, occurrence_id)
            discard_timer(session, occurrence_id)
        else:
            completion_index = session_order.completion_positions(session).get(
                occurrence_id
            )
        saved.duration_seconds = actuals.pop("duration")
        saved.measurements = actuals
        saved.notes = notes.strip() or None
        _result_changed(session, None if edit else occurrence_id)
        await self.db.commit()
        return saved, occurrence, _result_state(session, completion_index)

    @staticmethod
    def _complete_cardio(
        session: WorkoutSession, occurrence_id: str
    ) -> tuple[CardioResult, int | None]:
        saved = CardioResult(
            workout_exercise_id=occurrence_id,
            completed_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        session.cardio_results.append(saved)
        return saved, session_order.place_after_log(session, occurrence_id)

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

        change_timer(session, occurrence_id, change)
        await self.db.commit()
        return timer_snapshot(session)

    async def change_hold_timer(
        self, user_id: str, session_id: str, set_id: str, change: CardioTimerChange
    ):
        session, row = await self._locked_set(user_id, session_id, set_id)
        occurrence = row.workout_exercise_id
        if not prescribed_occurrences(session).get(occurrence, {}).get("seconds"):
            raise SessionWriteNotFound()
        if session.is_finished or row.completed:
            raise SessionStateConflict("This hold is already finished.")
        change_timer(session, f"hold:{occurrence}:{row.id}", change)
        await self.db.commit()
        return timer_snapshot(session)

    async def log_set(
        self,
        user_id: str,
        session_id: str,
        set_id: str,
        read_log: Callable[[], Awaitable[SessionSetLog]],
    ) -> tuple[SessionSet, ResultState]:
        session, session_set = await self._locked_set(user_id, session_id, set_id)
        exercise_id = session_set.workout_exercise_id

        if session_set.completed:
            return session_set, _result_state(
                session, session_order.completion_positions(session).get(exercise_id)
            )
        if session.is_finished:
            raise SessionWriteNotFound()

        values = await read_log()
        key = f"hold:{exercise_id}:{set_id}"
        timer = (session.cardio_timers or {}).get(key)
        if values.timer_revision != (timer["revision"] if timer else 0) or (
            timer and timer["state"] != "stopped"
        ):
            raise SessionStateConflict(
                "Refresh and stop the current hold before saving."
            )
        self._apply_set_values(session, session_set, values)
        if timer:
            discard_timer(session, key)
        session_set.completed = True
        session_set.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        _result_changed(session, set_id)
        completion_index = session_order.place_after_log(session, exercise_id)
        await self.db.commit()
        return session_set, _result_state(session, completion_index)

    async def edit_set(
        self,
        user_id: str,
        session_id: str,
        set_id: str,
        read_edit: Callable[[], Awaitable[SessionSetLog]],
    ) -> tuple[SessionSet, ResultState]:
        session, session_set = await self._locked_set(user_id, session_id, set_id)
        if session.is_finished:
            raise SessionSetEditConflict(session_set)
        if not session_set.completed:
            raise SessionWriteNotFound()

        self._apply_set_values(session, session_set, await read_edit())
        _result_changed(session)
        await self.db.commit()
        return session_set, _result_state(session)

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
    def _apply_set_values(
        session: WorkoutSession, session_set: SessionSet, values: SessionSetLog
    ) -> None:
        target = prescribed_occurrences(session).get(
            session_set.workout_exercise_id, {}
        )
        timed = target.get("seconds") is not None
        if timed != (values.duration_seconds is not None) or (
            timed and values.reps_completed is not None
        ):
            raise ValueError("Record the set in its prescribed unit.")
        session_set.duration_seconds = values.duration_seconds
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
        if recorded := finish_timers(session, form):
            occurrence_id, duration = recorded
            saved, _ = self._complete_cardio(session, occurrence_id)
            saved.duration_seconds = duration
            saved.measurements = {}

        discard_pending_choices(session, recorded[0] if recorded else None)
        _result_changed(session)
        session.notes = form.get("notes") or None
        session.finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
        await program_runs.finish_session(self.db, session)
        await visits.transition(self.db, session)
        await self.db.commit()

    async def abandon(self, user_id: str, session_id: str) -> bool:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("This session has already been finished.")
        await program_runs.abandon_session(self.db, session)
        retry = await visits.transition(self.db, session, abandoned=True)
        await self.db.delete(session)
        await self.db.commit()

        return retry

    async def end_visit(self, user_id, token):
        await lock_user_writes(self.db, user_id)
        await visits.pending(self.db, user_id, token)
        await visits.save(self.db, user_id, None)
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
