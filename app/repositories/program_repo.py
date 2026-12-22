from dataclasses import dataclass
from typing import Literal

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    Exercise,
    Program,
    ProgramRun,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.repositories.session_repo import qualifying_finish


def program_runs(program_id: str):
    """Use the same chronological run numbers on the Program and in Progress."""
    return (
        select(ProgramRun)
        .where(ProgramRun.program_id == program_id)
        .order_by(
            ProgramRun.is_closed.desc(),
            ProgramRun.ended_at.asc().nulls_first(),
            ProgramRun.started_on,
            ProgramRun.id,
        )
    )


@dataclass(frozen=True)
class ListingKey:
    source: Literal["official", "community"]
    id: str

    @classmethod
    def from_copy(cls, program: Program) -> "ListingKey | None":
        if program.source_listing_id is not None:
            return cls("official", program.source_listing_id)
        if program.source_community_id is not None:
            return cls("community", program.source_community_id)
        return None

    @property
    def copy_fields(self) -> dict[str, str]:
        column = (
            "source_community_id" if self.source == "community" else "source_listing_id"
        )
        return {column: self.id}


class ProgramRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _base_query(self, *, include_exercises: bool = False):
        items = selectinload(Program.workouts).selectinload(
            Workout.exercises.and_(WorkoutExercise.is_archived.is_(False))
        )
        if include_exercises:
            items = items.joinedload(WorkoutExercise.exercise).selectinload(
                Exercise.muscles
            )
        return select(Program).options(items, selectinload(Program.current_run))

    @staticmethod
    def _ownership_filters(program_id: str, user_id: str):
        return Program.id == program_id, Program.user_id == user_id

    async def get_all_for_user(
        self, user_id: str, *, archived: bool = False
    ) -> list[Program]:
        query = self._base_query().where(
            Program.user_id == user_id, Program.is_archived.is_(archived)
        )
        if not archived:
            query = query.where(Program.following_paused.is_(False))
        return list(
            await self.session.scalars(query.order_by(Program.created_at.desc()))
        )

    async def library(
        self, user_id: str, *, created_only: bool = False
    ) -> list[Program]:
        query = self._base_query().where(
            Program.user_id == user_id, Program.is_archived.is_(False)
        )
        if created_only:
            query = query.where(
                Program.source_listing_id.is_(None),
                Program.source_community_id.is_(None),
            )
        return list(
            await self.session.scalars(query.order_by(Program.created_at.desc()))
        )

    async def get_followed_copy(self, user_id: str, listing: ListingKey) -> str | None:
        return await self.session.scalar(
            select(Program.id).filter_by(
                user_id=user_id, is_archived=False, **listing.copy_fields
            )
        )

    async def get_listing_copies(
        self, user_id: str, listing: ListingKey
    ) -> list[tuple[Program, str | None]]:
        ended_run = self._last_closed_run_query(Program.id).scalar_subquery()
        copies = await self.session.execute(
            select(Program, ended_run)
            .filter_by(user_id=user_id, **listing.copy_fields)
            .order_by(Program.created_at.desc(), Program.id)
        )
        return list(copies.tuples())

    async def get_by_id(
        self, program_id: str, user_id: str, *, fresh: bool = False
    ) -> Program | None:
        query = self._base_query().where(*self._ownership_filters(program_id, user_id))
        if fresh:
            query = query.execution_options(populate_existing=True)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_for_publication(
        self,
        program_id: str,
        user_id: str,
        *,
        from_listing: ListingKey | None = None,
    ) -> Program | None:
        query = self._base_query(include_exercises=True).where(
            *self._ownership_filters(program_id, user_id)
        )
        if from_listing is not None:
            query = query.filter_by(**from_listing.copy_fields)
        return await self.session.scalar(
            query.execution_options(populate_existing=True)
        )

    async def get_owned_program(self, program_id: str, user_id: str) -> Program | None:
        result = await self.session.execute(
            select(Program)
            .options(selectinload(Program.current_run))
            .where(*self._ownership_filters(program_id, user_id))
        )
        return result.scalar_one_or_none()

    async def latest_outcomes(self, user_id: str) -> dict[str, ProgramRun]:
        rows = await self.session.scalars(
            select(ProgramRun)
            .join(ProgramRun.program)
            .where(
                Program.user_id == user_id,
                Program.is_archived.is_(True),
                ProgramRun.ended_at.is_not(None),
            )
            .order_by(ProgramRun.ended_at)
        )
        return {run.program_id: run for run in rows}

    async def run_history(self, program: Program) -> list[tuple[ProgramRun, int]]:
        query = (
            program_runs(program.id)
            .add_columns(func.count(WorkoutSession.id))
            .outerjoin(
                WorkoutSession,
                and_(
                    WorkoutSession.program_run_id == ProgramRun.id,
                    qualifying_finish(program.user_id),
                ),
            )
            .group_by(ProgramRun.id)
        )
        return [(run, count) for run, count in await self.session.execute(query)]

    @staticmethod
    def _last_closed_run_query(program_id):
        # Legacy archives can have a closed Run without an explicit end date.
        return (
            select(ProgramRun.id)
            .where(ProgramRun.program_id == program_id, ProgramRun.is_closed.is_(True))
            .order_by(ProgramRun.ended_at.desc().nulls_last(), ProgramRun.id)
            .limit(1)
        )

    async def last_closed_run_id(self, program_id: str) -> str | None:
        return await self.session.scalar(self._last_closed_run_query(program_id))

    async def create(
        self,
        user_id: str,
        name: str,
        description: str | None,
        duration_weeks: int | None,
    ) -> Program:
        program = Program(
            user_id=user_id,
            name=name,
            description=description,
            duration_weeks=duration_weeks,
        )
        self.session.add(program)
        await self.session.flush()
        await self.session.refresh(program)
        return program
