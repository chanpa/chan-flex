from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommunityProgram, Program
from app.repositories.program_repo import ProgramRepository
from app.services.plan_mutations import PlanNotFound, PlanUnavailable
from app.services.program_catalog import ProgramCatalog
from app.services.program_following import apply_prescription
from app.services.program_runs import ensure_open_run
from app.services.restart_review import restart_review
from app.services.user_writes import lock_user_writes


async def _check_followed_copy(repo: ProgramRepository, program: Program) -> None:
    if program.source_listing_id is not None:
        followed = await repo.get_followed_copy(
            program.user_id, program.source_listing_id
        )
    elif program.source_community_id:
        followed = await repo.get_followed_community_copy(
            program.user_id, program.source_community_id
        )
    else:
        return
    if followed:
        raise PlanUnavailable("You already follow another copy of this Program.")


@dataclass(frozen=True)
class RestartReview:
    program_name: str
    ended_run: str | None
    update: dict | None
    stale: bool


@dataclass(frozen=True)
class ProgramRestart:
    program_id: str
    ended_run: str | None
    listing_id: str | None
    choice: str
    token: str

    async def apply(self, db: AsyncSession, user_id: str) -> RestartReview | None:
        try:
            await lock_user_writes(db, user_id)
            review = await self._restart(db, user_id)
            await db.commit()
            return review
        except Exception:
            await db.rollback()
            raise

    async def _restart(self, db: AsyncSession, user_id: str) -> RestartReview | None:
        repo = ProgramRepository(db)
        catalog = ProgramCatalog(db)
        preview = None
        if self.listing_id is not None:
            preview = await catalog.public_listing(self.listing_id, for_update=True)

        program = await repo.get_for_publication(
            self.program_id, user_id, from_listing=preview
        )
        if program is None:
            raise PlanNotFound("Program not found")
        if not program.is_archived:
            return None

        ended_run = await repo.last_closed_run_id(program.id)
        if self.ended_run is not None and self.ended_run != ended_run:
            raise PlanUnavailable("The archived Run has changed.")

        await _check_followed_copy(repo, program)
        if self.choice != "keep":
            listing = preview if isinstance(preview, CommunityProgram) else None
            if program.source_community_id and listing is None:
                listing = await catalog.public_community(
                    program.source_community_id, for_update=True
                )
            review = await self._review_or_adopt(db, program, ended_run, listing)
            if review:
                return review

        program.is_archived = False
        program.following_paused = False
        if ended_run:
            await ensure_open_run(db, program)
        return None

    async def _review_or_adopt(
        self,
        db: AsyncSession,
        program: Program,
        ended_run: str | None,
        listing: CommunityProgram | None,
    ) -> RestartReview | None:
        update = restart_review(program, ended_run, listing)
        if self.choice != "adopt":
            if update is None:
                return None
            return RestartReview(program.name, ended_run, update, stale=False)
        if listing is None or update is None or self.token != update["review"]:
            return RestartReview(program.name, ended_run, update, stale=True)

        program.schedule = {}
        for workout in program.workouts:
            workout.is_archived = True
        await apply_prescription(db, program, listing.snapshot, community=True)
        program.source_revision = listing.revision
        return None
