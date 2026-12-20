"""Publish descriptive titles on both Official catalog surfaces."""

import sqlalchemy as sa
from alembic import context, op

from app.official_program_templates_v3 import WORKOUT_NAMES

revision = "20261222_workout_names"
down_revision = "20261221_tendon_health"

programs = sa.table(
    "official_programs",
    sa.column("id"),
    sa.column("revision"),
    sa.column("revisions", sa.JSON),
    sa.column("name"),
    sa.column("description"),
    sa.column("progression"),
    sa.column("duration_weeks"),
    sa.column("workouts", sa.JSON),
)
listings = sa.table(
    "workout_listings",
    sa.column("id"),
    sa.column("author_id"),
    sa.column("revision"),
    sa.column("revisions", sa.JSON),
    sa.column("snapshot", sa.JSON),
)


def upgrade():
    if context.is_offline_mode():
        return
    db = op.get_bind()
    for key, names in WORKOUT_NAMES.items():
        program = db.execute(sa.select(programs).where(programs.c.id == key)).first()
        if program and program.revision == 2:
            snapshot = {
                "name": program.name,
                "description": program.description,
                "progression": program.progression,
                "duration_weeks": program.duration_weeks,
                "rest_days": None,
                "workouts": program.workouts,
            }
            prior = {"revision": program.revision, "snapshot": snapshot}
            db.execute(
                programs.update()
                .where(programs.c.id == key)
                .values(
                    revision=3,
                    revisions=[*program.revisions, prior],
                    workouts=[
                        {**day, "name": name}
                        for day, name in zip(program.workouts, names, strict=True)
                    ],
                )
            )
        for index, name in enumerate(names, 1):
            listing = db.execute(
                sa.select(listings).where(
                    listings.c.id == f"{key}-{index}", listings.c.author_id.is_(None)
                )
            ).first()
            if not listing or listing.revision != 1:
                continue
            [day] = listing.snapshot["workouts"]
            if day["name"] == name:
                continue
            db.execute(
                listings.update()
                .where(listings.c.id == listing.id)
                .values(
                    revision=2,
                    revisions=[listing.snapshot],
                    snapshot={**listing.snapshot, "workouts": [{**day, "name": name}]},
                )
            )


def downgrade():
    if context.is_offline_mode():
        return
    db = op.get_bind()
    for key, names in WORKOUT_NAMES.items():
        program = db.execute(sa.select(programs).where(programs.c.id == key)).first()
        if program and program.revision == 3:
            db.execute(
                programs.update()
                .where(programs.c.id == key)
                .values(
                    revision=2,
                    revisions=program.revisions[:-1],
                    workouts=program.revisions[-1]["snapshot"]["workouts"],
                )
            )
        for index, name in enumerate(names, 1):
            listing = db.execute(
                sa.select(listings).where(
                    listings.c.id == f"{key}-{index}", listings.c.author_id.is_(None)
                )
            ).first()
            if (
                listing
                and listing.revision == 2
                and listing.snapshot["workouts"][0]["name"] == name
            ):
                db.execute(
                    listings.update()
                    .where(listings.c.id == listing.id)
                    .values(
                        revision=1,
                        revisions=[],
                        snapshot=listing.revisions[0],
                    )
                )
