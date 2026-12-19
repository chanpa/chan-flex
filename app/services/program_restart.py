from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program, Workout
from app.repositories.program_repo import ListingKey, ProgramRepository
from app.services.personal_programs import apply_listing
from app.services.plan_writes import PlanNotFound, PlanUnavailable
from app.services.program_catalog import CatalogListing, ProgramCatalog
from app.services.program_lifecycle import restore_program
from app.services.published_workouts import snapshot_workout
from app.services.restart_review import restart_review
from app.services.user_writes import lock_user_writes


def _prescription(value):
    # Copies sort equipment requirements. Position and alternative order matter.
    if isinstance(value, list):
        return [_prescription(item) for item in value]
    if isinstance(value, dict):
        return {
            key: sorted(item)
            if key == "requirements" and isinstance(item, list)
            else _prescription(item)
            for key, item in value.items()
        }
    return value


def _previous_placements(
    program: Program, listing: CatalogListing
) -> dict[str, Workout]:
    active = [
        w for w in program.workouts if not w.is_archived and w.role == "supplementary"
    ]
    previous = {w.publication_key: w for w in active if w.publication_key}
    if all(w.publication_key or not w.reminder for w in active):
        return previous

    # Before placement keys, only carry an unchanged, unique prescription
    # through all three plans. A private addition has no published counterpart.
    copied = next(
        (
            row.get("snapshot")
            for row in listing.revisions
            if row.get("revision") == program.source_revision
        ),
        None,
    )
    personal = [snapshot_workout(w, {}) for w in active]

    def unique_match(plan, target):
        prescription = _prescription(target["exercises"])
        matches = [
            row
            for row in plan
            if row.get("role") == "supplementary"
            and row["name"] == target["name"]
            and _prescription(row["exercises"]) == prescription
        ]
        return matches[0] if len(matches) == 1 else None

    for workout, target in zip(active, personal, strict=True):
        if workout.publication_key or not workout.reminder:
            continue
        original = unique_match((copied or {}).get("workouts", []), target)
        if (
            not original
            or original.get("publication_key")
            or not unique_match(personal, target)
        ):
            continue
        updated = unique_match(listing.snapshot["workouts"], target)
        if updated and (key := updated.get("publication_key")):
            previous.setdefault(key, workout)
    return previous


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
    defaults: frozenset[str] = frozenset()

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
        previous = _previous_placements(program, listing) if listing else {}
        update = restart_review(program, ended_run, listing, previous)
        if self.choice != "adopt":
            if update is None:
                return None
            return RestartReview(program.name, ended_run, update, stale=False)
        if (
            listing is None
            or update is None
            or self.token != update["review"]
            or not self.defaults.issubset(update["overrides"])
        ):
            return RestartReview(program.name, ended_run, update, stale=True)

        program.schedule = {}
        for key in self.defaults:
            del previous[key]
        for workout in program.workouts:
            workout.is_archived = True
        await apply_listing(db, program, listing, previous)
        program.source_revision = listing.revision
        return None
