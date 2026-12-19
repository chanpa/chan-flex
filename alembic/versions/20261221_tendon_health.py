"""Publish an optional-only Program from the reviewed Official Workouts."""

import sqlalchemy as sa
from alembic import context, op

from app.tendon_workouts_v1 import listings

revision = "20261221_tendon_health"
down_revision = "20261220_tendon_workouts"


def upgrade():
    if context.is_offline_mode():
        return
    db = op.get_bind()
    programs = sa.table(
        "official_programs",
        sa.column("id"),
        sa.column("name"),
        sa.column("description"),
        sa.column("progression"),
        sa.column("workouts", sa.JSON()),
    )
    if db.scalar(sa.select(programs.c.id).where(programs.c.id == "tendon-health")):
        return
    workouts = [
        {
            **snapshot["workouts"][0],
            "publication_key": key,
            "catalog_origin": {
                "id": key,
                "revision": 1,
                "name": snapshot["workouts"][0]["name"],
                "author": snapshot["display_name"],
            },
            "recommendation": {"mode": "days", "every": 3, "placement": "after"},
        }
        for key, snapshot in listings()
    ]
    db.execute(
        programs.insert().values(
            id="tendon-health",
            name="Tendon Health",
            description="Optional general conditioning for all levels alongside strength training. Choose focused areas or shorter combined routines. Lifting already loads tendons, so adjust resistance and frequency to fit your training.",
            progression="Use a controlled effort short of failure. When three 30-second holds feel manageable, increase resistance slightly or try the harder variation. Rest 60 seconds between sets.",
            workouts=workouts,
        )
    )


def downgrade():
    # Keep catalog references intact for bookmarks and followed copies.
    pass
