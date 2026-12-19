from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Workout, WorkoutListing
from app.repositories.workout_repo import WorkoutRepository
from app.services.community_publication import PublicationPreview, review_exercises
from app.services.personal_programs import validate_publication
from app.services.plan_writes import PlanNotFound, PlanUnavailable
from app.services.published_workouts import (
    build_workouts,
    published_workouts,
    snapshot_workout,
)
from app.services.user_writes import lock_user_writes


@dataclass(frozen=True)
class WorkoutDetails:
    display_name: str
    usage: str
    frequency: str
    approved: tuple[str, ...]


class WorkoutPublications:
    def __init__(self, db: AsyncSession, user_id: str):
        self.db = db
        self.user_id = user_id

    async def published(self):
        return (
            await self.db.execute(
                select(WorkoutListing, Workout.is_archived)
                .join(Workout, Workout.id == WorkoutListing.source_workout_id)
                .where(WorkoutListing.author_id == self.user_id)
            )
        ).all()

    async def public(self, listing_id: str, *, lock=False) -> WorkoutListing:
        listing = await self.db.get(
            WorkoutListing, listing_id, with_for_update=lock, populate_existing=True
        )
        if not listing or listing.withdrawn:
            raise PlanNotFound("Workout not found")
        return listing

    async def draft(self, workout_id):
        workout = await WorkoutRepository(self.db).get_by_id(
            workout_id, None, user_id=self.user_id, fresh=True
        )
        if not workout or workout.is_archived:
            raise PlanNotFound("Workout not found")
        listing = await self.db.scalar(
            select(WorkoutListing)
            .filter_by(source_workout_id=workout_id, author_id=self.user_id)
            .execution_options(populate_existing=True)
        )
        return workout, listing

    async def preview(
        self, workout_id: str, details: WorkoutDetails, *, lock=False
    ) -> PublicationPreview:
        workout, listing = await self.draft(workout_id)
        author = details.display_name.strip()
        if not 1 <= len(author) <= 100:
            raise PlanUnavailable("Choose a public author name.")
        releases = await review_exercises(
            self.db,
            self.user_id,
            [(workout.id, item) for item in workout.exercises],
            details.approved,
            author,
            lock=lock,
            has_listing=listing is not None,
        )
        prescription = snapshot_workout(
            workout, {release.draft.id: release.details for release in releases}
        )
        snapshot = {
            "workouts": [{k: prescription[k] for k in ("name", "notes", "exercises")}],
            "display_name": author,
            "origin": workout.catalog_origin,
            "usage": details.usage.strip(),
            "frequency": details.frequency.strip(),
        }
        return PublicationPreview(snapshot, listing, releases=releases)

    async def publish(
        self, workout_id: str, details: WorkoutDetails, digest: str
    ) -> str:
        await lock_user_writes(self.db, self.user_id)
        preview = await self.preview(workout_id, details, lock=True)
        if preview.digest != digest:
            raise PlanUnavailable("Workout or listing changed. Review a new preview.")
        for release in preview.releases:
            release.apply(self.db)
        listing = preview.listing
        if listing:
            listing.revisions = [*listing.revisions, listing.snapshot]
            listing.revision += 1
        else:
            listing = WorkoutListing(
                author_id=self.user_id, source_workout_id=workout_id
            )
            self.db.add(listing)
        listing.snapshot = preview.snapshot
        listing.withdrawn = False
        await self.db.flush()
        identity = listing.id
        await self.db.commit()
        return identity

    async def withdraw(self, listing_id, revision):
        await lock_user_writes(self.db, self.user_id)
        listing = await self.public(listing_id)
        if listing.author_id != self.user_id:
            raise PlanNotFound("Workout not found")
        if str(listing.revision) != revision:
            raise PlanUnavailable("Listing changed. Review Published again.")
        listing.withdrawn = True
        await self.db.commit()

    async def copy(self, listing_id, revision):
        await lock_user_writes(self.db, self.user_id)
        listing = await self.public(listing_id, lock=True)
        if str(listing.revision) != revision:
            raise PlanUnavailable("Review the current Workout before copying.")
        snapshot = listing.snapshot
        [workout] = published_workouts(snapshot)
        legacy = await validate_publication(
            self.db,
            list(workout.options().values()),
            "community" if listing.author_id else "official",
        )
        [copy] = build_workouts(None, [workout], legacy)
        copy.library_user_id = self.user_id
        copy.catalog_origin = {
            "id": listing.id,
            "revision": listing.revision,
            "name": workout.name,
            "author": snapshot["display_name"],
        }
        self.db.add(copy)
        await self.db.flush()
        identity = copy.id
        await self.db.commit()
        return identity

    async def available(self):
        return (
            await self.db.scalars(
                select(WorkoutListing)
                .filter_by(withdrawn=False)
                .order_by(WorkoutListing.id)
            )
        ).all()
