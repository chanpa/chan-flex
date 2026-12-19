"""Stage an Exercise release without changing the catalog until confirmation."""

from dataclasses import dataclass
from uuid import NAMESPACE_URL, uuid5
import hashlib
import json

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Exercise, ExerciseMuscle
from app.services.exercise_revisions import reviewed_exercise


@dataclass
class Release:
    draft: Exercise
    listing: Exercise | None
    author: str

    @property
    def action(self):
        if not self.listing:
            return "Publish"
        return "Republish" if self.listing.is_archived else "Update"

    @property
    def details(self):
        identity = str(
            uuid5(NAMESPACE_URL, f"chan-flex/community-exercises/{self.draft.id}")
        )
        return reviewed_exercise(self.draft, listing_id=identity, author=self.author)

    @property
    def digest(self):
        content = [
            self.details,
            self.action,
            self.listing.revision_number if self.listing else 0,
        ]
        return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()

    def apply(self, db):
        listing = self.listing
        if not listing:
            listing = Exercise(
                id=self.details["id"],
                source_id=self.draft.id,
                created_by=self.draft.created_by,
                is_shared=True,
                muscles=[
                    ExerciseMuscle(muscle=m.muscle, role=m.role)
                    for m in self.draft.muscles
                ],
            )
            db.add(listing)
        for key in (
            "name",
            "description",
            "instructions",
            "video_url",
            "equipment",
            "requirements",
            "category",
            "strength_unit",
            "exercise_type",
            "activity_type",
            "supported_measurements",
        ):
            setattr(listing, key, getattr(self.draft, key))
        listing.is_archived = False
        listing.public_author = self.author
        listing.revisions = [*(listing.revisions or []), self.details]
        return listing


async def publication(db, draft_id):
    return await db.scalar(
        select(Exercise)
        .options(selectinload(Exercise.muscles))
        .where(Exercise.source_id == draft_id)
    )
