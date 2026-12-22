from dataclasses import dataclass
from datetime import datetime
from itertools import groupby

from sqlalchemy import JSON, and_, case, func, or_, select, true, type_coerce
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    CardioResult,
    Exercise,
    Program,
    ProgramRun,
    SessionSet,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)


def qualifying_finish(user_id: str):
    return and_(
        WorkoutSession.user_id == user_id,
        WorkoutSession.finished_at.is_not(None),
        or_(
            WorkoutSession.sets.any(SessionSet.completed.is_(True)),
            WorkoutSession.cardio_results.any(),
        ),
    )


@dataclass(frozen=True)
class WorkoutExerciseAppearance:
    finished_at: datetime
    sets: list[SessionSet]


class SessionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self):
        return select(WorkoutSession).options(
            selectinload(WorkoutSession.workout),
            selectinload(WorkoutSession.sets)
            .selectinload(SessionSet.workout_exercise)
            .selectinload(WorkoutExercise.exercise)
            .selectinload(Exercise.muscles),
        )

    async def get_by_id(self, session_id: str, user_id: str) -> WorkoutSession | None:
        result = await self.session.execute(
            self._base_query()
            .execution_options(populate_existing=True)
            .options(
                selectinload(WorkoutSession.workout).joinedload(Workout.program),
                selectinload(WorkoutSession.cardio_results),
            )
            .where(
                WorkoutSession.id == session_id,
                WorkoutSession.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def performed_options(
        self, user_id: str, workout_ids: list[str]
    ) -> list[tuple[str, list[str]]]:
        """Rank captured alternatives across the requested Workouts, including removed choices."""
        if not workout_ids:
            return []

        def efforts(model):
            return (
                select(
                    model.workout_exercise_id,
                    model.session_id,
                    WorkoutSession.finished_at,
                )
                .join(WorkoutSession, WorkoutSession.id == model.session_id)
                .where(
                    WorkoutSession.user_id == user_id,
                    WorkoutSession.workout_id.in_(workout_ids),
                    WorkoutSession.finished_at.is_not(None),
                )
            )

        work = (
            efforts(SessionSet)
            .where(SessionSet.completed.is_(True))
            .union(efforts(CardioResult))
            .subquery()
        )
        # Expand in SQL so only the latest group IDs per performed option
        # cross the database boundary. Legacy snapshots may contain JSON null.
        snapshot = WorkoutSession.prescription
        if self.session.get_bind().dialect.name == "postgresql":
            rows = func.json_array_elements(
                case((func.json_typeof(snapshot) == "array", snapshot))
            ).table_valued("value")
        else:
            rows = func.json_each(snapshot).table_valued("value")
        option = type_coerce(rows.c.value, JSON)
        siblings = option["alternative_ids"]
        ranked = (
            select(
                work,
                siblings.label("siblings"),
                func.row_number()
                .over(
                    partition_by=work.c.workout_exercise_id,
                    order_by=(work.c.finished_at.desc(), work.c.session_id),
                )
                .label("rank"),
            )
            .select_from(work)
            .join(WorkoutSession, WorkoutSession.id == work.c.session_id)
            .join(rows, true())
            .where(
                option["workout_exercise_id"].as_string() == work.c.workout_exercise_id,
                siblings[1].as_string().is_not(None),
            )
            .subquery()
        )
        latest = await self.session.execute(
            select(ranked.c.workout_exercise_id, ranked.c.siblings)
            .where(ranked.c.rank == 1)
            .order_by(ranked.c.finished_at.desc(), ranked.c.session_id)
        )
        return [(key, group) for key, group in latest if group]

    async def get_recent_cardio_results(
        self, user_id: str, occurrence_ids: list[str], *, limit: int = 1
    ) -> dict[str, list[CardioResult]]:
        if not occurrence_ids:
            return {}

        ranked = (
            select(
                CardioResult.session_id,
                CardioResult.workout_exercise_id,
                func.row_number()
                .over(
                    partition_by=CardioResult.workout_exercise_id,
                    order_by=(WorkoutSession.finished_at.desc(), WorkoutSession.id),
                )
                .label("rank"),
            )
            .join(WorkoutSession, CardioResult.session_id == WorkoutSession.id)
            .where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                CardioResult.workout_exercise_id.in_(occurrence_ids),
            )
            .subquery()
        )
        results = await self.session.scalars(
            select(CardioResult)
            .join(
                ranked,
                (ranked.c.session_id == CardioResult.session_id)
                & (ranked.c.workout_exercise_id == CardioResult.workout_exercise_id),
            )
            .where(ranked.c.rank <= limit)
            .order_by(ranked.c.rank)
            .options(selectinload(CardioResult.session))
        )
        grouped: dict[str, list[CardioResult]] = {}
        for result in results:
            grouped.setdefault(result.workout_exercise_id, []).append(result)
        return grouped

    async def get_occurrences(self, ids: list[str]) -> dict[str, WorkoutExercise]:
        if not ids:
            return {}
        rows = await self.session.scalars(
            select(WorkoutExercise)
            .where(WorkoutExercise.id.in_(ids))
            .options(
                selectinload(WorkoutExercise.exercise).selectinload(Exercise.muscles)
            )
        )
        return {row.id: row for row in rows}

    async def get_recent_workout_exercise_appearances(
        self,
        workout_id: str,
        user_id: str,
        workout_exercise_ids: list[str],
        *,
        for_suggestions: bool = False,
        with_prescription: bool = False,
    ) -> dict[str, list[WorkoutExerciseAppearance]]:
        if not workout_exercise_ids:
            return {}

        chronology = (
            WorkoutSession.finished_at
            if for_suggestions or with_prescription
            else WorkoutSession.started_at
        )
        # Dense rank gives every qualifying set in one appearance the same rank.
        query = (
            select(
                SessionSet.id.label("set_id"),
                WorkoutSession.finished_at,
                func.dense_rank()
                .over(
                    partition_by=SessionSet.workout_exercise_id,
                    order_by=(chronology.desc(), WorkoutSession.id),
                )
                .label("appearance_rank"),
            )
            .join(WorkoutSession, SessionSet.session_id == WorkoutSession.id)
            .where(
                WorkoutSession.workout_id == workout_id,
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                SessionSet.workout_exercise_id.in_(workout_exercise_ids),
                SessionSet.completed.is_(True),
            )
        )
        # A weight alone can guide the next set, but summaries need reps or seconds.
        if not for_suggestions:
            query = query.where(
                SessionSet.reps_completed.is_not(None)
                | SessionSet.duration_seconds.is_not(None)
            )
        ranked_sets = query.subquery()
        statement = select(SessionSet, ranked_sets.c.finished_at)
        if with_prescription:
            statement = statement.options(selectinload(SessionSet.session))
        result = await self.session.execute(
            statement.join(ranked_sets, ranked_sets.c.set_id == SessionSet.id)
            .where(
                ranked_sets.c.appearance_rank
                <= (1 if for_suggestions or with_prescription else 2)
            )
            .order_by(
                SessionSet.workout_exercise_id,
                ranked_sets.c.appearance_rank,
                SessionSet.set_number,
                SessionSet.side,
            )
        )
        appearances: dict[str, list[WorkoutExerciseAppearance]] = {}
        for (workout_exercise_id, _), rows in groupby(
            result.tuples(),
            key=lambda row: (row[0].workout_exercise_id, row[0].session_id),
        ):
            first_set, finished_at = next(rows)
            appearances.setdefault(workout_exercise_id, []).append(
                WorkoutExerciseAppearance(
                    finished_at=finished_at,
                    sets=[first_set, *(session_set for session_set, _ in rows)],
                )
            )
        return appearances

    async def history(self, user_id: str) -> list[WorkoutSession]:
        when = func.coalesce(WorkoutSession.finished_at, WorkoutSession.started_at)
        result = await self.session.scalars(
            select(WorkoutSession)
            .where(WorkoutSession.user_id == user_id)
            .options(
                selectinload(WorkoutSession.workout).joinedload(Workout.program),
                selectinload(WorkoutSession.sets)
                .selectinload(SessionSet.workout_exercise)
                .selectinload(WorkoutExercise.exercise),
                selectinload(WorkoutSession.cardio_results)
                .selectinload(CardioResult.workout_exercise)
                .selectinload(WorkoutExercise.exercise),
            )
            .order_by(when.desc(), WorkoutSession.id)
        )
        return list(result)

    async def recent_finished(
        self, user_id: str, limit: int = 4
    ) -> list[WorkoutSession]:
        result = await self.session.execute(
            self._base_query()
            .options(selectinload(WorkoutSession.cardio_results))
            .where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
            )
            .order_by(WorkoutSession.finished_at.desc(), WorkoutSession.id.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_followed_program_activity(self, user_id: str) -> dict[str, datetime]:
        rows = await self.session.execute(
            select(
                Program.id,
                func.max(
                    func.coalesce(WorkoutSession.finished_at, WorkoutSession.started_at)
                ),
            )
            .select_from(WorkoutSession)
            .join(Workout)
            .outerjoin(ProgramRun, ProgramRun.id == WorkoutSession.program_run_id)
            .join(
                Program,
                Program.id == func.coalesce(ProgramRun.program_id, Workout.program_id),
            )
            .where(
                WorkoutSession.user_id == user_id,
                Program.user_id == user_id,
                Program.is_archived.is_(False),
            )
            .group_by(Program.id)
        )
        return {program_id: activity for program_id, activity in rows}

    async def get_current_run_last_workouts(
        self, user_id: str
    ) -> dict[str, tuple[str, datetime]]:
        finishes = (
            select(
                ProgramRun.program_id,
                WorkoutSession.workout_id,
                WorkoutSession.finished_at,
                func.row_number()
                .over(
                    partition_by=ProgramRun.program_id,
                    order_by=(
                        WorkoutSession.finished_at.desc(),
                        WorkoutSession.id.desc(),
                    ),
                )
                .label("finish_rank"),
            )
            .select_from(WorkoutSession)
            .join(ProgramRun, ProgramRun.id == WorkoutSession.program_run_id)
            .join(Program, Program.id == ProgramRun.program_id)
            .where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_not(None),
                Program.user_id == user_id,
                Program.is_archived.is_(False),
                ProgramRun.is_closed.is_(False),
                WorkoutSession.workout_role == "regular",
            )
            .subquery()
        )
        rows = await self.session.execute(
            select(
                finishes.c.program_id, finishes.c.workout_id, finishes.c.finished_at
            ).where(finishes.c.finish_rank == 1)
        )
        return {
            program_id: (workout_id, finished_at)
            for program_id, workout_id, finished_at in rows
        }

    async def get_active_for_user(
        self, user_id: str, *, with_progress: bool = False
    ) -> list[WorkoutSession]:
        query = select(WorkoutSession).options(selectinload(WorkoutSession.workout))
        if with_progress:
            query = query.options(
                selectinload(WorkoutSession.workout).joinedload(Workout.program),
                selectinload(WorkoutSession.sets),
                selectinload(WorkoutSession.cardio_results),
            )
        result = await self.session.scalars(
            query.where(
                WorkoutSession.user_id == user_id,
                WorkoutSession.finished_at.is_(None),
            ).order_by(WorkoutSession.started_at.desc(), WorkoutSession.id)
        )
        return list(result)

    async def get_last_completed_for_workout(
        self,
        workout_id: str,
        user_id: str,
        exclude_session_id: str,
        before_finished_at: datetime | None = None,
    ) -> WorkoutSession | None:
        """Return the latest qualifying finish, optionally before a given finish time."""
        query = (
            select(WorkoutSession)
            .options(
                selectinload(WorkoutSession.cardio_results),
                selectinload(WorkoutSession.sets).selectinload(
                    SessionSet.workout_exercise
                ),
            )
            .where(
                WorkoutSession.workout_id == workout_id,
                qualifying_finish(user_id),
                WorkoutSession.id != exclude_session_id,
            )
        )
        if before_finished_at is not None:
            query = query.where(WorkoutSession.finished_at < before_finished_at)

        result = await self.session.execute(
            query.order_by(
                WorkoutSession.finished_at.desc(), WorkoutSession.id.desc()
            ).limit(1)
        )
        return result.scalar_one_or_none()
