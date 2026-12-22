from sqlalchemy import exists, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only, selectinload

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutListing,
    WorkoutSession,
)
from app.services.workout_prescriptions import references_occurrence


def owned_workouts(statement, user_id: str):
    """Include both Library Workouts and Program placements in a Workout query."""
    return statement.outerjoin(Program, Program.id == Workout.program_id).where(
        or_(Program.user_id == user_id, Workout.library_user_id == user_id)
    )


class WorkoutRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self):
        return select(Workout).options(
            selectinload(Workout.exercises)
            .selectinload(WorkoutExercise.exercise)
            .selectinload(Exercise.muscles),
        )

    def _editable_targets(self, user_id: str):
        return owned_workouts(select(Workout, Program.name), user_id).where(
            Workout.session_listing.is_(None),
            Workout.is_archived.is_(False),
            or_(Workout.program_id.is_(None), Program.is_archived.is_(False)),
            Workout.exercises.any(),
        )

    async def can_review_targets(self, workout_id: str, user_id: str) -> bool:
        query = self._editable_targets(user_id).where(Workout.id == workout_id)
        return await self.session.scalar(query.exists().select())

    async def resistance_options(self, user_id: str, exercise_id: str):
        query = (
            self._editable_targets(user_id)
            .where(Workout.exercises.any(WorkoutExercise.exercise_id == exercise_id))
            .order_by(Program.name, Workout.name)
        )
        return (await self.session.execute(query)).all()

    async def library(
        self,
        user_id: str,
        archived: bool = False,
        *,
        with_counts: bool = False,
        with_prescriptions: bool = False,
    ):
        query = (
            (self._base_query() if with_prescriptions else select(Workout))
            .where(
                Workout.library_user_id == user_id,
                Workout.session_listing.is_(None),
                Workout.is_archived.is_(archived),
            )
            .order_by(Workout.name, Workout.id)
        )
        if with_counts:
            query = query.options(
                selectinload(Workout.exercises).load_only(
                    WorkoutExercise.position,
                    WorkoutExercise.sets,
                    WorkoutExercise.reps,
                    WorkoutExercise.seconds,
                    WorkoutExercise.side,
                    WorkoutExercise.rest_seconds,
                    WorkoutExercise.targets,
                )
            )
        return (await self.session.scalars(query)).all()

    async def published_source_ids(
        self, user_id: str, workout_ids: list[str]
    ) -> set[str]:
        query = select(WorkoutListing.source_workout_id).where(
            WorkoutListing.author_id == user_id,
            ~WorkoutListing.withdrawn,
            WorkoutListing.source_workout_id.in_(workout_ids),
        )
        return set(await self.session.scalars(query))

    async def get_by_id(
        self,
        workout_id: str,
        program_id: str | None,
        *,
        user_id: str | None = None,
        fresh: bool = False,
        session_only: bool = False,
    ) -> Workout | None:
        query = self._base_query().where(
            Workout.id == workout_id,
            Workout.program_id == program_id,
        )
        if program_id is None:
            if user_id is None:
                return None
            query = query.where(
                Workout.library_user_id == user_id,
                Workout.session_listing.is_not(None)
                if session_only
                else Workout.session_listing.is_(None),
            )
        if fresh:
            query = query.execution_options(populate_existing=True)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_workout_count(self, user_id: str) -> int:
        return await self.session.scalar(
            select(func.count(Workout.id)).where(
                Workout.library_user_id == user_id,
                Workout.session_listing.is_(None),
                Workout.is_archived.is_(False),
            )
        )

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

    async def remove_exercise(self, option: WorkoutExercise) -> None:
        if await self._referenced_by_session(option.id, option.workout_id):
            option.is_archived = True
        else:
            await self.session.delete(option)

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
