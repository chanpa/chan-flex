"""Following, Run controls and retirement of a personal Program."""

from datetime import date
from typing import Literal

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program, Workout, WorkoutSession
from app.services.plan_writes import (
    PlanHasActiveSession,
    PlanUnavailable,
    lock_owned_program,
)
from app.services.program_runs import end_run, ensure_open_run, matches_attempt


PauseAction = Literal["pause", "resume"]
FollowingAction = Literal["start", "stop"]


async def restore_program(
    db: AsyncSession, program: Program, ended_run: str | None
) -> None:
    """Apply a reviewed restart in the caller's locked transaction."""
    program.is_archived = False
    program.following_paused = False
    if ended_run:
        await ensure_open_run(db, program)


class ProgramLifecycle:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def complete_run(self, user_id: str, program_id: str, run_id: str) -> None:
        program = await lock_owned_program(self.db, user_id, program_id)
        if program.is_archived:
            return
        if await self._has_active_session(program_id):
            raise PlanHasActiveSession(
                "Finish or abandon the Active Session before completing this Run."
            )
        if program.following_paused or not matches_attempt(program, run_id):
            raise PlanUnavailable("The current Run has changed.")
        await end_run(self.db, program, completed=True)
        program.is_archived = True
        await self.db.commit()

    async def archive_program(
        self, user_id: str, program_id: str, *, expected_run: str | None = None
    ) -> None:
        program = await lock_owned_program(self.db, user_id, program_id)
        if not program.is_archived:
            if await self._has_active_session(program_id):
                raise PlanHasActiveSession(
                    "Finish or abandon the Active Session before archiving this plan."
                )
            if not matches_attempt(program, expected_run):
                raise PlanUnavailable("The current Run has changed.")
            if not program.following_paused:
                await end_run(self.db, program)
            program.is_archived = True
        await self.db.commit()

    async def change_run_pause(
        self, user_id: str, program_id: str, *, action: PauseAction, today: date
    ) -> None:
        program = await lock_owned_program(self.db, user_id, program_id)
        run = program.current_run
        if action == "pause" and await self._has_active_session(program_id):
            raise PlanHasActiveSession(
                "Finish or abandon the Active Session before pausing."
            )
        if (
            program.is_archived
            or program.following_paused
            or not run
            or not run.started_on
        ):
            raise PlanUnavailable(
                "Only a started, followed Program can be paused or resumed."
            )
        if action == "pause":
            run.pause(today)
        else:
            run.resume(today)
        await self.db.commit()

    async def change_following(
        self,
        user_id: str,
        program_id: str,
        *,
        action: FollowingAction,
        expected_run: str | None = None,
    ) -> None:
        program = await lock_owned_program(self.db, user_id, program_id)
        if program.is_archived or not program.is_created:
            raise PlanUnavailable(
                "Only an unarchived Program you created can change following here."
            )
        stopping = action == "stop"
        if program.following_paused == stopping:
            await self.db.commit()
            return

        if not matches_attempt(program, expected_run):
            raise PlanUnavailable("The current Run has changed.")
        if stopping:
            if await self._has_active_session(program_id):
                raise PlanHasActiveSession(
                    "Finish or abandon the Active Session before stopping following."
                )
            await end_run(self.db, program)
        else:
            await ensure_open_run(self.db, program)
        program.following_paused = stopping
        await self.db.commit()

    async def _has_active_session(self, program_id: str) -> bool:
        active = (
            select(WorkoutSession.id)
            .join(WorkoutSession.workout)
            .where(
                Workout.program_id == program_id,
                WorkoutSession.finished_at.is_(None),
            )
        )
        return bool(await self.db.scalar(select(exists(active))))
