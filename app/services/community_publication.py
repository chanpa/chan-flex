import hashlib
import json
from dataclasses import dataclass
from itertools import groupby

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommunityProgram, OfficialProgram, Program, WorkoutExercise
from app.repositories.program_repo import ProgramRepository
from app.services.cardio_targets import target_units
from app.services.community_revisions import capture_revision
from app.services.plan_writes import PlanNotFound, PlanUnavailable
from app.services.program_catalog import EXPERIENCE, GOALS, ProgramCatalog
from app.services.user_writes import lock_user_writes


def _publication_units(item: WorkoutExercise) -> dict[str, str] | None:
    if item.measurement_units is not None:
        return item.measurement_units
    if not item.targets:
        return None
    return target_units(item.exercise, item.targets)


def _snapshot_position(options: list[WorkoutExercise]) -> dict:
    first, *alternatives = [
        {
            "name": item.exercise.name,
            "sets": item.sets,
            "reps": item.reps,
            "rest_seconds": item.rest_seconds,
            "targets": item.targets,
            "measurement_units": _publication_units(item),
            "notes": item.notes or "",
            "equipment": item.exercise.equipment.value
            if item.exercise.equipment
            else None,
        }
        for item in options
    ]
    if alternatives:
        first["alternatives"] = alternatives
    return first


def snapshot_program(program: Program) -> dict:
    return {
        "name": program.name,
        "description": program.description or "",
        "progression": program.progression or "",
        "rest_days": program.rest_days,
        "duration_weeks": program.duration_weeks,
        "workouts": [
            {
                "name": workout.name,
                "day_number": workout.day_number,
                "notes": workout.notes or "",
                "exercises": [
                    _snapshot_position(list(options))
                    for _, options in groupby(
                        workout.exercises, key=lambda row: row.position
                    )
                ],
            }
            for workout in program.workouts
            if not workout.is_archived
        ],
    }


@dataclass(frozen=True)
class PublicationPreview:
    snapshot: dict
    listing: CommunityProgram | None
    source_id: str | None = None
    source_author: str | None = None

    @property
    def digest(self) -> str:
        content = [self.snapshot, self.source_id, self.source_author]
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

    async def preview(self, program_id: str) -> PublicationPreview:
        program = await ProgramRepository(self.db).get_for_publication(
            program_id, self.author_id
        )
        if not program or program.is_archived:
            raise PlanNotFound("Program not found")
        listing = await ProgramCatalog(self.db).publication(self.author_id, program_id)
        snapshot = snapshot_program(program)
        if program.source_listing_id:
            official = await self.db.get(OfficialProgram, program.source_listing_id)
            if official:
                snapshot["source_name"] = official.name
                return PublicationPreview(snapshot, listing, official.id, "Chan Flex")
        elif program.source_community_id:
            source = await self.db.get(CommunityProgram, program.source_community_id)
            if source:
                snapshot["source_name"] = source.name
                return PublicationPreview(
                    snapshot, listing, source.id, source.display_name
                )
        return PublicationPreview(snapshot, listing)

    async def _reviewed_preview(
        self, program_id: str, digest: str
    ) -> PublicationPreview:
        preview = await self.preview(program_id)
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
        try:
            frequency = int(details.frequency)
            if not 1 <= frequency <= 7:
                raise ValueError
        except ValueError:
            frequency = 0
            errors["weekly_frequency"] = "Choose 1 to 7 sessions per week"

        if not errors:
            await lock_user_writes(self.db, self.author_id)
        preview = await self._reviewed_preview(program_id, digest)
        if errors:
            return PublicationCorrection(preview, errors)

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
        listing.weekly_frequency = [frequency, frequency]
        listing.display_name = display_name
        listing.source_catalog_listing_id = preview.source_id
        listing.source_author = preview.source_author
        listing.withdrawn = False
        await self.db.commit()
        return None
