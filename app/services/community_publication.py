import hashlib
import json
from dataclasses import dataclass
from itertools import groupby

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import CommunityProgram, OfficialProgram, Program, WorkoutExercise
from app.services.activity_types import Measurement, measurement_unit
from app.services.program_catalog import CatalogListing, available_choices


def snapshot_position(options: list[WorkoutExercise]) -> dict:
    first, *alternatives = [
        {
            "name": item.exercise.name,
            "sets": item.sets,
            "reps": item.reps,
            "rest_seconds": item.rest_seconds,
            "targets": item.targets,
            "measurement_units": {
                key: measurement_unit(Measurement(key), item.exercise.activity_type)
                for key in item.targets or {}
            }
            | (item.measurement_units or {})
            or None,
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
                    snapshot_position(list(options))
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
    source_id: str | None
    source_author: str | None

    @property
    def digest(self) -> str:
        content = [self.snapshot, self.source_id, self.source_author]
        return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


async def publication_preview(db: AsyncSession, program: Program) -> PublicationPreview:
    snapshot = snapshot_program(program)
    if program.source_listing_id:
        official = await db.get(OfficialProgram, program.source_listing_id)
        if official:
            snapshot["source_name"] = official.name
            return PublicationPreview(snapshot, official.id, "Chan Flex")
    elif program.source_community_id:
        source = await db.get(CommunityProgram, program.source_community_id)
        if source:
            snapshot["source_name"] = source.name
            return PublicationPreview(snapshot, source.id, source.display_name)
    return PublicationPreview(snapshot, None, None)


def community_listing(publication):
    return CatalogListing(
        id=publication.id,
        name=publication.name,
        description=publication.description,
        source="community",
        author=publication.display_name,
        goals=tuple(publication.goals),
        experience=publication.experience,
        weekly_frequency=tuple(publication.weekly_frequency),
        duration_weeks=publication.duration_weeks,
        position_equipment=available_choices(publication.snapshot["workouts"]),
    )
