"""Bind legacy published choices once. Never retry an uncertain name."""

from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.orm.attributes import flag_modified

from alembic import context, op
from app.db.models import CommunityProgram, Exercise, OfficialProgram, WorkoutExercise
from app.services.exercise_revisions import (
    compatible,
    initial_official,
    reviewed_exercise,
)

revision = "20261219_identity"
down_revision = "20261219_shared"


def upgrade():
    if context.is_offline_mode():
        return
    with Session(bind=op.get_bind()) as db:
        shared = defaultdict(list)
        for exercise in db.scalars(select(Exercise).where(Exercise.is_shared)):
            shared[exercise.name.casefold()].append(exercise)
        for model in (OfficialProgram, CommunityProgram):
            official = model is OfficialProgram
            for listing in db.scalars(select(model)):
                workouts = (
                    listing.workouts if official else listing.snapshot["workouts"]
                )
                bind_options(workouts, shared, official)
                flag_modified(listing, "workouts" if official else "snapshot")
                for prior in listing.revisions:
                    bind_options(
                        prior.get("snapshot", {}).get("workouts", []), shared, official
                    )
                flag_modified(listing, "revisions")
        for item in db.scalars(
            select(WorkoutExercise)
            .where(WorkoutExercise.published_equipment.is_not(None))
            .options(
                selectinload(WorkoutExercise.exercise).selectinload(Exercise.muscles)
            )
        ):
            if item.exercise.is_shared and not item.reviewed_exercise:
                item.published_equipment = {
                    **item.published_equipment,
                    "exercise": reviewed_exercise(item.exercise),
                }
        db.flush()


def bind_options(workouts, shared, official):
    for workout in workouts:
        for first in workout["exercises"]:
            for option in [first, *first.get("alternatives", [])]:
                if "exercise" in option or option.get("unresolved"):
                    continue
                name = option["name"]
                candidates = shared[name.casefold()]
                if official:
                    seed = initial_official(name)
                    candidates = [
                        e
                        for e in candidates + shared[f"{name} (Official)".casefold()]
                        if e.created_by is None
                        and seed
                        and compatible(e, reviewed_exercise(seed))
                    ]
                    if not candidates and seed:
                        candidates = [seed]
                if len(candidates) != 1:
                    option["unresolved"] = True
                    continue
                details = reviewed_exercise(candidates[0])
                if (
                    option.get("activity_type")
                    and option["activity_type"] != details["activity_type"]
                    or option.get("targets")
                    and not set(option["targets"]).issubset(details["measurements"])
                ):
                    option["unresolved"] = True
                    continue
                option["exercise"] = details


def downgrade():
    # Earlier readers ignore the additive snapshot fields.
    pass
