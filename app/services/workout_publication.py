from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Workout, WorkoutListing
from app.db.models.program import WEEKDAYS, SavedWorkout
from app.repositories.workout_repo import WorkoutRepository
from app.services.catalog_covers import listing_cover
from app.services.community_publication import PublicationPreview, review_exercises
from app.services.equipment import fits_setup
from app.services.personal_programs import validate_publication
from app.services.plan_writes import (
    PlanNotFound,
    PlanUnavailable,
    lock_owned_program,
    set_copy_role,
)
from app.services.program_status import start_blocker
from app.services.published_workouts import (
    build_workouts,
    published_workouts,
    snapshot_workout,
)
from app.services.reminders import placement_dates
from app.services.timezones import local_today
from app.services.user_writes import lock_user_writes


@dataclass(frozen=True)
class WorkoutDetails:
    display_name: str
    usage: str
    frequency: str
    approved: tuple[str, ...]


def fits_workout(workout, setup):
    return bool(workout.positions) and all(
        any(fits_setup(setup, option.requirements) for option in choices)
        for choices in workout.positions
    )


def matches_listing(listing, query):
    source = "community" if listing.author_id else "official"
    if query.get("source") and query["source"] != source:
        return False
    [workout] = published_workouts(listing.snapshot)
    if query.get("setup") and not fits_workout(workout, query["setup"]):
        return False
    fields = [
        workout.name,
        listing.snapshot["display_name"],
        workout.notes or "",
        *(option.name for option in workout.options().values()),
    ]
    return any(
        query.get("q", "").strip().casefold() in field.casefold() for field in fields
    )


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
            "workouts": [
                {k: prescription[k] for k in ("name", "notes", "cover", "exercises")}
            ],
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

    async def template_copy(self, listing: WorkoutListing, revision, program_id=None):
        if str(listing.revision) != revision:
            raise PlanUnavailable("Review the current Workout before continuing.")
        snapshot = listing.snapshot
        [workout] = published_workouts(snapshot)
        legacy = await validate_publication(
            self.db,
            list(workout.options().values()),
            "community" if listing.author_id else "official",
        )
        [copy] = build_workouts(program_id, [workout], legacy)
        copy.cover = listing_cover(listing)
        if program_id is None:
            copy.library_user_id = self.user_id
        copy.catalog_origin = {
            "id": listing.id,
            "revision": listing.revision,
            "name": workout.name,
            "author": snapshot["display_name"],
        }
        return copy

    async def session_workout(self, listing_id, revision):
        # Caller holds the user write lock. Revalidate even on a repeat visit.
        listing = await self.public(listing_id, lock=True)
        copy = await self.template_copy(listing, revision)
        key = f"{listing_id}:{revision}"
        existing = await self.db.scalar(
            select(Workout.id).filter_by(
                library_user_id=self.user_id, session_listing=key
            )
        )
        if existing:
            return existing
        copy.session_listing = key
        self.db.add(copy)
        await self.db.flush()
        return copy.id

    async def copy(self, listing_id, revision, program_id=None, *, role=None):
        program = None
        if program_id is not None:
            program = await lock_owned_program(self.db, self.user_id, program_id)
            if program.is_archived or program.following_paused:
                raise PlanUnavailable("Choose a current Program.")
        else:
            await lock_user_writes(self.db, self.user_id)
        listing = await self.public(listing_id, lock=True)
        if program_id is None and listing.author_id == self.user_id:
            raise PlanUnavailable("You already own the original Workout.")
        copy = await self.template_copy(listing, revision, program_id)
        if program:
            copy.day_number = len(program.workouts) + 1
        set_copy_role(copy, role)
        self.db.add(copy)
        await self.db.flush()
        identity = copy.id
        await self.db.commit()
        return identity

    async def scheduled(self, listing_id, programs, zone):
        today = local_today(zone)
        extras = []
        matches = []
        for program in programs:
            for workout in program.available_workouts:
                if (
                    (workout.catalog_origin or {}).get("id") != listing_id
                    or start_blocker(program, workout)
                    or not workout.exercises
                ):
                    continue
                if workout.role == "regular":
                    days = [
                        day
                        for day, key in (program.schedule or {}).items()
                        if key == workout.id
                    ]
                    if days:
                        label = (
                            "Due today"
                            if WEEKDAYS[today.weekday()] in days
                            else "Scheduled"
                        )
                        matches.append(
                            (program, workout, label + " · " + ", ".join(days))
                        )
                elif workout.reminder and workout.reminder["rule"]["mode"] != "manual":
                    extras.append((program, workout))
        due, upcoming = await placement_dates(
            self.db, self.user_id, zone, extras, today
        )
        for label, entries in (("Due", due), ("Upcoming", upcoming)):
            for day, program, workout in entries:
                matches.append(
                    (program, workout, f"{label} {day}" if day else "Not yet due")
                )
        return matches

    async def bookmark(self, listing_id):
        return await self.db.get(SavedWorkout, (self.user_id, listing_id))

    async def set_saved(self, listing_id, saved):
        await lock_user_writes(self.db, self.user_id)
        existing = await self.bookmark(listing_id)
        if saved:
            listing = await self.public(listing_id, lock=True)
            if listing.author_id == self.user_id:
                raise PlanUnavailable("You cannot bookmark your own Workout.")
            if not existing:
                self.db.add(SavedWorkout(user_id=self.user_id, listing_id=listing_id))
        elif existing:
            await self.db.delete(existing)
        await self.db.commit()

    async def saved(self):
        return (
            await self.db.scalars(
                select(WorkoutListing)
                .join(SavedWorkout)
                .where(SavedWorkout.user_id == self.user_id)
                .order_by(WorkoutListing.id)
            )
        ).all()

    async def available(self):
        return (
            await self.db.scalars(
                select(WorkoutListing)
                .filter_by(withdrawn=False)
                .order_by(WorkoutListing.id)
            )
        ).all()
