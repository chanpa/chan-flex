from collections.abc import Iterable

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    Program,
    Workout,
    WorkoutSession,
)
from app.db.models.program import WEEKDAYS
from app.repositories.workout_repo import WorkoutRepository
from app.schemas.workout import WorkoutCreate, WorkoutExerciseCreate, WorkoutSubmission
from app.services.plan_writes import (
    PlanHasActiveSession,
    PlanNotFound,
    PlanUnavailable,
    draft_identity,
    lock_owned_program,
)
from app.services.program_lifecycle import ProgramLifecycle
from app.services.user_writes import lock_user_writes
from app.services.workout_drafts import apply_choices, build_draft, edit_revision
from app.services.workout_editing import WorkoutEditor


class InvalidProgramSetting(Exception):
    pass


class InvalidWorkout(Exception):
    def __init__(self, program: Program | None, message: str):
        super().__init__(message)
        self.program = program


class InvalidWorkoutExercise(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class PlanMutations:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def set_setup(self, user_id: str, program_id: str, setup: str | None) -> None:
        program = await lock_owned_program(self.db, user_id, program_id)
        program.equipment_setup = setup
        await self.db.commit()

    async def set_schedule(
        self, user_id: str, program_id: str, assignments: Iterable[tuple[str, object]]
    ) -> None:
        program = await self._lock_program_for_settings(user_id, program_id)
        available = {
            workout.id
            for workout in program.available_workouts
            if workout.role == "regular"
        }
        schedule = {}
        for day, workout_id in assignments:
            if (
                day not in WEEKDAYS
                or not isinstance(workout_id, str)
                or (workout_id and workout_id not in available)
            ):
                raise InvalidProgramSetting("Invalid weekday or Workout")
            if workout_id:
                schedule[day] = workout_id
        program.schedule = schedule
        await self.db.commit()

    async def set_progression(self, user_id: str, program_id: str, value: str):
        program = await self._lock_program_for_settings(user_id, program_id)
        if await ProgramLifecycle(self.db).has_active_session(program.id):
            raise PlanHasActiveSession(
                "Finish or abandon the Active Session before changing progression."
            )
        program.progression = value.strip() or None
        await self.db.commit()

    async def set_rest_days(self, user_id: str, program_id: str, value: object) -> None:
        program = await self._lock_program_for_settings(user_id, program_id)
        if not isinstance(value, str) or (
            value and (not value.isdecimal() or len(value) > 6)
        ):
            raise InvalidProgramSetting("Enter 0 to 999999 whole rest days")
        program.rest_days = int(value) if value else None
        await self.db.commit()

    async def _lock_owner(self, user_id: str, program_id: str | None) -> Program | None:
        if program_id is None:
            await lock_user_writes(self.db, user_id)
            return None
        return await lock_owned_program(self.db, user_id, program_id)

    async def edit_workout(
        self,
        user_id: str,
        program_id: str | None,
        workout_id: str,
        submission: WorkoutSubmission,
        *,
        draft: bool = False,
    ):
        editor = await self._lock_editable_workout(user_id, program_id, workout_id)
        try:
            fields = submission.fields()
            values = WorkoutCreate.from_form(fields)
            if draft:
                if fields.get("edit_revision") != edit_revision(editor.workout):
                    raise PlanUnavailable("Workout changed. Reopen it before editing.")
                if await self.db.scalar(
                    select(
                        exists().where(
                            WorkoutSession.workout_id == workout_id,
                            WorkoutSession.finished_at.is_(None),
                        )
                    )
                ):
                    raise PlanUnavailable(
                        "Finish your active session before editing this Workout."
                    )
                if "positions" not in fields:
                    raise ValueError("Missing Exercise order.")
                updated = await build_draft(
                    self.db, user_id, fields, current=editor.workout
                )

        except ValueError as exc:
            raise InvalidWorkout(None, str(exc)) from exc
        role = submission.fields().get("role")
        if role is not None:
            if not program_id or role not in ("regular", "supplementary"):
                raise InvalidWorkout(None, "Invalid Program role")
            editor.workout.role = role
            if role == "supplementary":
                program = await self.db.get(Program, program_id)
                program.schedule = {
                    day: assigned
                    for day, assigned in (program.schedule or {}).items()
                    if assigned != workout_id
                }
        if draft:
            apply_choices(self.db, editor.workout, updated)
            if updated.catalog_origin:
                editor.workout.catalog_origin = updated.catalog_origin
        if values.cover is not None:
            editor.workout.cover = values.cover
        editor.workout.name = values.name
        editor.workout.notes = values.notes
        await self.db.commit()

    async def create_workout(
        self,
        user_id: str,
        program_id: str | None,
        submission: WorkoutSubmission,
    ) -> str:
        program = await self._lock_owner(user_id, program_id)
        if program and program.is_archived:
            raise PlanUnavailable("This program is archived.")

        try:
            fields = submission.fields()
            if token := fields.get("draft_id"):
                identity = draft_identity(f"workout/{user_id}/{program_id}", fields)
                if await self.db.get(Workout, identity):
                    return identity
            workout = await build_draft(self.db, user_id, fields)
            if token:
                workout.id = identity
            if program:
                workout.program_id = program.id
                workout.day_number = len(program.workouts) + 1
            else:
                workout.library_user_id = user_id
        except ValueError as exc:
            raise InvalidWorkout(program, str(exc)) from exc

        role = submission.fields().get("role")
        if role is not None:
            if not program or role not in ("regular", "supplementary"):
                raise InvalidWorkout(program, "Invalid Program role")
            workout.role = role
        self.db.add(workout)
        await self.db.flush()
        workout_id = workout.id
        await self.db.commit()
        return workout_id

    async def append_exercise(
        self,
        user_id: str,
        program_id: str | None,
        workout_id: str,
        submission: WorkoutSubmission,
    ) -> None:
        editor = await self._lock_editable_workout(user_id, program_id, workout_id)
        try:
            values = WorkoutExerciseCreate.from_form(submission.fields())
            await editor.prescribe(values, user_id)
        except ValueError as exc:
            raise InvalidWorkoutExercise(str(exc)) from exc
        await self.db.commit()

    async def adopt_exercise(
        self,
        user_id: str,
        program_id: str | None,
        workout_id: str,
        option_id: str,
        revision: str,
    ):
        editor = await self._lock_editable_workout(user_id, program_id, workout_id)
        editor.adopt(option_id, revision)
        await self.db.commit()

    async def move_position(
        self,
        user_id: str,
        program_id: str | None,
        workout_id: str,
        anchor_id: str,
        *,
        up: bool,
    ) -> None:
        editor = await self._lock_editable_workout(user_id, program_id, workout_id)
        editor.move(anchor_id, up=up)
        await self.db.commit()

    async def remove_exercise(
        self,
        user_id: str,
        program_id: str | None,
        workout_id: str,
        workout_exercise_id: str,
    ) -> None:
        editor = await self._lock_editable_workout(user_id, program_id, workout_id)
        await editor.remove(workout_exercise_id)
        await self.db.commit()

    async def remove_from_program(self, user_id: str, program_id: str, workout_id: str):
        program = await self._lock_program_for_settings(user_id, program_id)
        workout = await self._get_workout(user_id, workout_id, program_id)
        if workout.is_archived:
            raise PlanUnavailable("Restore this Workout first.")
        await self._require_inactive(workout_id)
        program.schedule = {
            day: assigned
            for day, assigned in (program.schedule or {}).items()
            if assigned != workout_id
        }
        workout.program_id = None
        workout.library_user_id = user_id
        workout.role = workout.day_number = None
        workout.reminder = workout.recommendation = None
        workout.publication_key = None
        for day, remaining in enumerate(
            (w for w in program.workouts if w.id != workout_id), 1
        ):
            remaining.day_number = day
        await self.db.commit()

    async def _require_inactive(self, workout_id: str):
        active = select(WorkoutSession.id).where(
            WorkoutSession.workout_id == workout_id,
            WorkoutSession.finished_at.is_(None),
        )
        if await self.db.scalar(select(exists(active))):
            raise PlanHasActiveSession(
                "Finish or abandon the Active Session before changing this plan."
            )

    async def set_workout_archived(
        self, user_id: str, program_id: str | None, *, workout_id: str, archived: bool
    ) -> None:
        await self._lock_owner(user_id, program_id)
        workout = await self._get_workout(user_id, workout_id, program_id)
        if archived and not workout.is_archived:
            await self._require_inactive(workout_id)
        workout.is_archived = archived
        await self.db.commit()

    async def _lock_editable_workout(
        self, user_id: str, program_id: str | None, workout_id: str
    ) -> WorkoutEditor:
        program = await self._lock_owner(user_id, program_id)
        workout = await self._get_workout(user_id, workout_id, program_id)
        if not workout.is_available_in(program):
            raise PlanUnavailable("Restore the plan before editing it.")
        return WorkoutEditor(self.db, workout)

    async def _lock_program_for_settings(
        self, user_id: str, program_id: str
    ) -> Program:
        program = await lock_owned_program(self.db, user_id, program_id)
        if program.is_archived:
            raise PlanNotFound("Program not found")
        return program

    async def _get_workout(
        self, user_id: str, workout_id: str, program_id: str | None
    ) -> Workout:
        workout = await WorkoutRepository(self.db).get_by_id(
            workout_id, program_id, user_id=user_id, fresh=True
        )
        if workout is None:
            raise PlanNotFound("Workout not found")
        return workout
