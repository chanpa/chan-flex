from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Workout, WorkoutSession
from app.repositories.program_repo import ProgramRepository
from app.repositories.workout_repo import WorkoutRepository
from app.services.plan_mutations import PlanNotFound as PlanNotFound
from app.services.user_writes import lock_user_writes


class PlanHasActiveSession(Exception):
    pass


class PlanArchives:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def set_archived(
        self,
        user_id: str,
        program_id: str,
        *,
        archived: bool,
        workout_id: str | None = None,
    ) -> None:
        await lock_user_writes(self.db, user_id)
        program = await ProgramRepository(self.db).get_by_id(program_id, user_id)
        if program is None:
            raise PlanNotFound("Program not found")

        plan = program
        if workout_id is not None:
            plan = await WorkoutRepository(self.db).get_by_id(workout_id, program_id)
            if plan is None:
                raise PlanNotFound("Workout not found")

        if archived and not plan.is_archived:
            active = (
                select(WorkoutSession.id)
                .join(WorkoutSession.workout)
                .where(
                    Workout.program_id == program_id,
                    WorkoutSession.finished_at.is_(None),
                )
            )
            if workout_id is not None:
                active = active.where(Workout.id == workout_id)
            if await self.db.scalar(select(exists(active))):
                raise PlanHasActiveSession(
                    "Finish or abandon the Active Session before archiving this plan."
                )

        plan.is_archived = archived
        await self.db.commit()
