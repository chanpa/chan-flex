from collections.abc import Awaitable, Callable
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import SessionSet, WorkoutExercise, WorkoutSession
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.session import SessionSetLog
from app.services.activity_types import (
    Measurement,
    exercise_supported_measurements,
    measurement_unit,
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


class SessionWrites:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def start(self, user_id: str, program_id: str, workout_id: str) -> str:
        await lock_user_writes(self.db, user_id)
        program = await ProgramRepository(self.db).get_by_id(program_id, user_id)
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

        session = WorkoutSession(user_id=user_id, workout_id=workout_id)
        session.exercise_order = [exercise.id for exercise in exercises]
        session.prescription = [_snapshot_occurrence(row) for row in exercises]
        self.db.add(session)
        await self.db.flush()
        for exercise in exercises:
            for set_number in range(1, (exercise.sets or 0) + 1):
                self.db.add(
                    SessionSet(
                        session_id=session.id,
                        workout_exercise_id=exercise.id,
                        set_number=set_number,
                        completed=False,
                    )
                )
        session_id = session.id
        await self.db.commit()
        return session_id

    async def reorder_exercises(
        self, user_id: str, session_id: str, exercise_ids: list[str]
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("Finished Sessions cannot be reordered.")

        session_sets = session.sets
        exercise_sets: dict[str, list[SessionSet]] = {}
        for session_set in session_sets:
            exercise_sets.setdefault(session_set.workout_exercise_id, []).append(
                session_set
            )

        if (
            len(exercise_ids) != len(exercise_sets)
            or len(set(exercise_ids)) != len(exercise_ids)
            or set(exercise_ids) != set(exercise_sets)
        ):
            raise ValueError("Order must contain each Session Exercise exactly once.")

        current_order = _session_exercise_order(session, session_sets)
        completed_order = [
            exercise_id
            for exercise_id in current_order
            if exercise_id in exercise_sets
            and all(session_set.completed for session_set in exercise_sets[exercise_id])
        ]
        unfinished_order = [
            exercise_id
            for exercise_id in current_order
            if exercise_id in exercise_sets and exercise_id not in completed_order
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

        # Until cardio logging is available, only strength rows are reorderable.
        reordered = iter(exercise_ids)
        session.exercise_order = [
            next(reordered) if item in exercise_sets else item for item in current_order
        ]
        await self.db.commit()

    async def log_set(
        self,
        user_id: str,
        session_id: str,
        set_id: str,
        read_log: Callable[[], Awaitable[SessionSetLog]],
    ) -> SessionSet:
        session, session_set = await self._locked_set(user_id, session_id, set_id)

        if session_set.completed:
            return session_set
        if session.is_finished:
            raise SessionWriteNotFound()

        self._apply_set_values(session_set, await read_log())
        session_set.completed = True
        session_set.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        exercise_id = session_set.workout_exercise_id
        if all(
            item.completed
            for item in session.sets
            if item.workout_exercise_id == exercise_id
        ):
            current_order = _session_exercise_order(session, session.sets)
            session.exercise_order = [
                item for item in current_order if item != exercise_id
            ] + [exercise_id]
        await self.db.commit()
        return session_set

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
        read_notes: Callable[[], Awaitable[str | None]],
    ) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            return

        session.notes = await read_notes()
        session.finished_at = datetime.now(timezone.utc)
        await self.db.commit()

    async def abandon(self, user_id: str, session_id: str) -> None:
        await lock_user_writes(self.db, user_id)
        session = await self._owned_session(user_id, session_id)
        if session.is_finished:
            raise SessionStateConflict("This session has already been finished.")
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
