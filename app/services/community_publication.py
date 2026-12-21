import hashlib
import json
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import CommunityProgram, Program, Exercise, WorkoutListing
from app.services.exercise_publication import Release, publication
from app.repositories.program_repo import ProgramRepository
from app.services.community_revisions import capture_revision
from app.services.plan_writes import PlanNotFound, PlanUnavailable
from app.services.program_catalog import EXPERIENCE, GOALS, ProgramCatalog
from app.services.published_workouts import snapshot_workout
from app.services.user_writes import lock_user_writes


class PrivateExercises(PlanUnavailable):
    def __init__(self, choices, drafts, *, has_listing: bool):
        super().__init__(
            "Approve publication of each private Exercise or replace it in the Workout with a catalog Exercise. Withdrawn Exercises must be replaced."
        )
        self.choices = choices
        self.drafts = drafts
        self.has_listing = has_listing


def snapshot_program(program: Program, releases: tuple[Release, ...] = ()) -> dict:
    reviewed = {release.draft.id: release.details for release in releases}
    return {
        "name": program.name,
        "description": program.description or "",
        "cover": program.cover or 0,
        "progression": program.progression or "",
        "rest_days": program.rest_days,
        "duration_weeks": program.duration_weeks,
        "workouts": [
            snapshot_workout(workout, reviewed)
            for workout in program.workouts
            if not workout.is_archived
        ],
    }


@dataclass(frozen=True)
class PublicationPreview:
    snapshot: dict
    listing: CommunityProgram | WorkoutListing | None
    source_id: str | None = None
    source_author: str | None = None
    releases: tuple[Release, ...] = ()

    @property
    def supplementary_only(self) -> bool:
        workouts = self.snapshot["workouts"]
        return bool(workouts) and all(w["role"] == "supplementary" for w in workouts)

    @property
    def digest(self) -> str:
        content = [self.snapshot, self.source_id, self.source_author]
        content.extend(r.digest for r in self.releases)
        if self.listing:
            content.extend(
                [self.listing.id, self.listing.revision, self.listing.withdrawn]
            )
        return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class PublicationDetails:
    display_name: str
    goals: list[str]
    experience: str
    frequency: str
    approved: tuple[str, ...] = ()


@dataclass(frozen=True)
class PublicationCorrection:
    preview: PublicationPreview
    errors: dict[str, str]


class CommunityPublications:
    def __init__(self, db: AsyncSession, author_id: str):
        self.db = db
        self.author_id = author_id

    async def withdraw(self, listing_id: str, revision: str) -> None:
        await lock_user_writes(self.db, self.author_id)
        listing = await self.db.get(CommunityProgram, listing_id)
        if listing is None or listing.author_id != self.author_id:
            raise PlanNotFound("Program not found")
        if revision != str(listing.revision) or listing.withdrawn:
            raise PlanUnavailable(
                "Listing changed. Review Published programs before withdrawing."
            )
        listing.withdrawn = True
        await self.db.commit()

    async def preview(
        self,
        program_id: str,
        approved: tuple[str, ...] = (),
        author: str = "",
        *,
        lock: bool = False,
    ) -> PublicationPreview:
        program = await ProgramRepository(self.db).get_for_publication(
            program_id, self.author_id
        )
        if not program or program.is_archived:
            raise PlanNotFound("Program not found")
        catalog = ProgramCatalog(self.db)
        listing = await catalog.publication(self.author_id, program_id)
        options = [
            (w.id, item) for w in program.available_workouts for item in w.exercises
        ]
        releases = await review_exercises(
            self.db,
            self.author_id,
            options,
            approved,
            author,
            lock=lock,
            has_listing=listing is not None,
        )
        snapshot = snapshot_program(program, releases)
        source = await catalog.variation_source(program)
        if source:
            snapshot["source_name"] = source.name
            return PublicationPreview(
                snapshot, listing, source.id, source.author, releases
            )
        return PublicationPreview(snapshot, listing, releases=releases)

    async def _reviewed_preview(
        self, program_id: str, digest: str, details: PublicationDetails
    ) -> PublicationPreview:
        preview = await self.preview(
            program_id, details.approved, details.display_name.strip(), lock=True
        )
        if digest != preview.digest:
            raise PlanUnavailable(
                "Program or listing changed. Review a fresh preview before publishing."
            )
        return preview

    async def confirm(
        self, program_id: str, digest: str, details: PublicationDetails
    ) -> PublicationCorrection | None:
        goals = [goal for goal in details.goals if goal in GOALS]
        display_name = details.display_name.strip()
        errors = {}
        if not display_name:
            errors["display_name"] = "Choose a public author name"
        if not goals:
            errors["goal"] = "Choose at least one training goal"
        if details.experience not in EXPERIENCE:
            errors["experience"] = "Choose an experience level"
        if not errors:
            await lock_user_writes(self.db, self.author_id)
        preview = await self._reviewed_preview(program_id, digest, details)
        weekly_frequency = []
        if not preview.supplementary_only:
            try:
                frequency = int(details.frequency)
                if not 1 <= frequency <= 7:
                    raise ValueError
                weekly_frequency = [frequency, frequency]
            except ValueError:
                errors["weekly_frequency"] = "Choose 1 to 7 sessions per week"
        if errors:
            return PublicationCorrection(preview, errors)

        for release in preview.releases:
            release.apply(self.db)
        listing = preview.listing
        if listing:
            listing.revisions = [
                *(listing.revisions or []),
                capture_revision(listing),
            ]
            listing.revision += 1
        else:
            listing = CommunityProgram(
                author_id=self.author_id, source_program_id=program_id
            )
            self.db.add(listing)
        listing.snapshot = preview.snapshot
        listing.name = preview.snapshot["name"]
        listing.description = preview.snapshot["description"]
        listing.duration_weeks = preview.snapshot["duration_weeks"]
        listing.goals = goals
        listing.experience = details.experience
        listing.weekly_frequency = weekly_frequency
        listing.display_name = display_name
        listing.source_catalog_listing_id = preview.source_id
        listing.source_author = preview.source_author
        listing.withdrawn = False
        await self.db.commit()
        return None


async def review_exercises(
    db, author_id, options, approved, author, *, lock, has_listing
):
    if lock:
        # Serialize redistribution against withdrawal by other authors.
        await db.execute(
            select(Exercise)
            .where(
                Exercise.id.in_([item.exercise_id for _, item in options]),
                Exercise.source_id.is_not(None),
            )
            .options(selectinload(Exercise.muscles))
            .order_by(Exercise.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    choices = []
    drafts = {}
    blocked = False
    for workout_id, item in options:
        exercise = item.exercise
        if exercise.is_shared and not exercise.is_archived:
            continue
        choices.append(
            (
                workout_id,
                item.id,
                item.prescribed_name,
                (item.reviewed_exercise or {}).get("author"),
            )
        )
        if exercise.is_shared or exercise.created_by != author_id:
            blocked = True
            continue
        if exercise.id not in drafts:
            release = Release(exercise, await publication(db, exercise.id), author)
            if release.listing and release.listing.is_archived:
                blocked = True
            else:
                drafts[exercise.id] = release
    if approved and not choices:
        raise PlanUnavailable("The plan no longer contains private Exercises.")
    if (
        blocked
        or sorted(approved) != sorted(drafts)
        or (drafts and not 1 <= len(author) <= 100)
    ):
        raise PrivateExercises(
            choices,
            () if blocked else drafts.values(),
            has_listing=has_listing,
        )
    return tuple(drafts.values())
