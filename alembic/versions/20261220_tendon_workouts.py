"""Publish the six independent tendon routines."""

import sqlalchemy as sa
from alembic import context, op

from app.tendon_workouts_v1 import listings

revision = "20261220_tendon_workouts"
down_revision = "20261219_saved_workouts"

workouts = sa.table(
    "workout_listings",
    sa.column("id"),
    sa.column("revision"),
    sa.column("withdrawn"),
    sa.column("snapshot", sa.JSON()),
    sa.column("revisions", sa.JSON()),
)


def upgrade():
    if context.is_offline_mode():
        return
    db = op.get_bind()
    routines = dict(listings())
    existing = set(
        db.scalars(sa.select(workouts.c.id).where(workouts.c.id.in_(routines)))
    )
    for key, snapshot in routines.items():
        if key not in existing:
            db.execute(
                workouts.insert().values(
                    id=key, revision=1, withdrawn=False, snapshot=snapshot, revisions=[]
                )
            )


def downgrade():
    if context.is_offline_mode():
        return
    db = op.get_bind()
    saved = sa.table("saved_workouts", sa.column("listing_id"))
    routines = workouts.c.id.in_([key for key, _ in listings()])
    protected = sa.or_(
        workouts.c.id.in_(sa.select(saved.c.listing_id)),
        workouts.c.revision > 1,
        workouts.c.withdrawn,
    )
    if db.scalar(sa.select(workouts.c.id).where(routines, protected)):
        raise RuntimeError("Cannot discard saved or updated tendon Workouts.")
    db.execute(workouts.delete().where(routines))
