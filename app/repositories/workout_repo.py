from sqlalchemy import exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only, selectinload

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.services.workout_prescriptions import references_occurrence


class WorkoutRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self):
        return select(Workout).options(
            selectinload(Workout.exercises)
            .selectinload(WorkoutExercise.exercise)
            .selectinload(Exercise.muscles),
        )

    async def get_by_id(
        self, workout_id: str, program_id: str, *, fresh: bool = False
    ) -> Workout | None:
        query = self._base_query().where(
            Workout.id == workout_id,
            Workout.program_id == program_id,
        )
        if fresh:
            query = query.execution_options(populate_existing=True)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_exercises(self, workout_id: str) -> list[WorkoutExercise]:
        result = await self.session.execute(
            select(WorkoutExercise)
            .where(
                WorkoutExercise.workout_id == workout_id,
                WorkoutExercise.is_archived.is_(False),
            )
            .options(selectinload(WorkoutExercise.exercise))
            .order_by(WorkoutExercise.position, WorkoutExercise.option_index)
        )
        return result.scalars().all()

    async def get_workout_count(self, user_id: str) -> int:
        return await self.session.scalar(
            select(func.count(Workout.id))
            .join(Program)
            .where(
                Program.user_id == user_id,
                Program.is_archived.is_(False),
                Workout.is_archived.is_(False),
            )
        )

    async def add_exercise(
        self,
        workout_id: str,
        exercise_id: str,
        sets: int | None,
        reps: int | None,
        rest_seconds: int | None,
        notes: str | None,
        targets: dict[str, int | float] | None = None,
        *,
        position: int | None = None,
        option_index: int = 0,
    ) -> WorkoutExercise:
        if position is None:
            rows = await self.get_exercises(workout_id)
            position = rows[-1].position + 1 if rows else 1
        we = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercise_id,
            position=position,
            option_index=option_index,
            sets=sets,
            reps=reps,
            rest_seconds=rest_seconds,
            targets=targets,
            notes=notes,
        )
        self.session.add(we)
        await self.session.flush()
        return we

    async def create(
        self,
        program_id: str,
        name: str,
        day_number: int,
        notes: str | None = None,
    ) -> Workout:
        workout = Workout(
            program_id=program_id,
            name=name,
            day_number=day_number,
            notes=notes,
        )
        self.session.add(workout)
        await self.session.flush()
        await self.session.refresh(workout)
        return workout

    async def remove_exercise(self, workout_exercise_id: str, workout_id: str) -> bool:
        result = await self.session.execute(
            select(WorkoutExercise).where(
                WorkoutExercise.id == workout_exercise_id,
                WorkoutExercise.workout_id == workout_id,
                WorkoutExercise.is_archived.is_(False),
            )
        )
        we = result.scalar_one_or_none()
        if not we:
            return False
        if await self._referenced_by_session(workout_exercise_id, workout_id):
            we.is_archived = True
        else:
            await self.session.delete(we)
        await self.session.flush()
        positions = {}
        for exercise in await self.get_exercises(workout_id):
            exercise.position = positions.setdefault(
                exercise.position, len(positions) + 1
            )
        return True

    async def _referenced_by_session(
        self, workout_exercise_id: str, workout_id: str
    ) -> bool:
        recorded = await self.session.scalar(
            select(
                exists().where(SessionSet.workout_exercise_id == workout_exercise_id)
                | exists().where(
                    CardioResult.workout_exercise_id == workout_exercise_id
                )
            )
        )
        if recorded:
            return True

        sessions = await self.session.scalars(
            select(WorkoutSession)
            .where(WorkoutSession.workout_id == workout_id)
            .options(
                load_only(
                    WorkoutSession.exercise_order,
                    WorkoutSession.prescription,
                    WorkoutSession.pending_choices,
                )
            )
        )
        return any(
            references_occurrence(session, workout_exercise_id) for session in sessions
        )
