from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, Program, SessionSet, Workout, WorkoutExercise


class WorkoutRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self):
        return select(Workout).options(
            selectinload(Workout.exercises)
            .selectinload(WorkoutExercise.exercise)
            .selectinload(Exercise.muscles),
        )

    async def get_by_id(self, workout_id: str, program_id: str) -> Workout | None:
        result = await self.session.execute(
            self._base_query().where(
                Workout.id == workout_id,
                Workout.program_id == program_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_exercises(self, workout_id: str) -> list[WorkoutExercise]:
        result = await self.session.execute(
            select(WorkoutExercise)
            .where(
                WorkoutExercise.workout_id == workout_id,
                WorkoutExercise.is_archived.is_(False),
            )
            .options(selectinload(WorkoutExercise.exercise))
            .order_by(WorkoutExercise.position)
        )
        return result.scalars().all()

    async def get_workout_count(self, user_id: str) -> int:
        return await self.session.scalar(
            select(func.count(Workout.id))
            .join(Program)
            .where(Program.user_id == user_id)
        )

    async def add_exercise(
        self,
        workout_id: str,
        exercise_id: str,
        position: int,
        sets: int,
        reps: int,
        rest_seconds: int | None,
        notes: str | None,
    ) -> WorkoutExercise:
        we = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercise_id,
            position=position,
            sets=sets,
            reps=reps,
            rest_seconds=rest_seconds,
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
        session_set_count = await self.session.scalar(
            select(func.count(SessionSet.id)).where(
                SessionSet.workout_exercise_id == workout_exercise_id
            )
        )
        if session_set_count:
            we.is_archived = True
        else:
            await self.session.delete(we)
        return True

    async def reorder_exercises(self, workout_id: str) -> None:
        """Fix position numbers after a removal."""
        result = await self.session.execute(
            select(WorkoutExercise)
            .where(
                WorkoutExercise.workout_id == workout_id,
                WorkoutExercise.is_archived.is_(False),
            )
            .order_by(WorkoutExercise.position)
        )
        for i, we in enumerate(result.scalars().all(), start=1):
            we.position = i

    async def delete(self, workout: Workout) -> None:
        await self.session.delete(workout)
