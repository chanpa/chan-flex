from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program
from app.repositories.program_repo import ListingKey, ProgramRepository
from app.services.personal_programs import apply_listing
from app.services.plan_writes import PlanNotFound, PlanUnavailable
from app.services.program_catalog import CatalogListing, ProgramCatalog
from app.services.program_lifecycle import restore_program
from app.services.restart_review import restart_review
from app.services.user_writes import lock_user_writes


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
    defaults: bool = False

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
            self.program_id, user_id, from_listing=preview.key if preview else None
        )
        if program is None:
            raise PlanNotFound("Program not found")
        if not program.is_archived:
            return None

        ended_run = await repo.last_closed_run_id(program.id)
        if self.ended_run is not None and self.ended_run != ended_run:
            raise PlanUnavailable("The archived Run has changed.")

        key = ListingKey.from_copy(program)
        if key and await repo.get_followed_copy(user_id, key):
            raise PlanUnavailable("You already follow another copy of this Program.")
        if self.choice != "keep":
            listing = preview
            if key and listing is None:
                lookup = (
                    catalog.public_community
                    if key.source == "community"
                    else catalog.public_official
                )
                listing = await lookup(key.id, for_update=True)
            review = await self._review_or_adopt(db, program, ended_run, listing)
            if review:
                return review

        await restore_program(db, program, ended_run)
        return None

    async def _review_or_adopt(
        self,
        db: AsyncSession,
        program: Program,
        ended_run: str | None,
        listing: CatalogListing | None,
    ) -> RestartReview | None:
        update = restart_review(program, ended_run, listing)
        if self.choice != "adopt":
            if update is None:
                return None
            return RestartReview(program.name, ended_run, update, stale=False)
        if listing is None or update is None or self.token != update["review"]:
            return RestartReview(program.name, ended_run, update, stale=True)

        program.schedule = {}
        previous = {
            w.publication_key: w
            for w in program.workouts
            if not w.is_archived
            and w.publication_key
            and w.role == "supplementary"
            and not self.defaults
        }
        for workout in program.workouts:
            workout.is_archived = True
        await apply_listing(db, program, listing, previous)
        program.source_revision = listing.revision
        return None
