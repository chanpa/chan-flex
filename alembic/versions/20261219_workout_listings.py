"""Publish independent Workout snapshots and retain attribution on copies."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_workout_listings"
down_revision = "20261219_visits"


def upgrade():
    offline = context.is_offline_mode()
    db = op.get_bind()
    if offline or "catalog_origin" not in {
        c["name"] for c in sa.inspect(db).get_columns("workouts")
    }:
        op.add_column("workouts", sa.Column("catalog_origin", sa.JSON()))
    if not offline and sa.inspect(db).has_table("workout_listings"):
        return
    listings = op.create_table(
        "workout_listings",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("author_id", sa.String(36), sa.ForeignKey("users.id")),
        sa.Column(
            "source_workout_id",
            sa.String(36),
            sa.ForeignKey("workouts.id"),
            unique=True,
        ),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("withdrawn", sa.Boolean(), nullable=False),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column("revisions", sa.JSON(), nullable=False),
    )
    if offline:
        return
    # Freeze reviewed Official choices once. Later Program edits are independent.
    programs = sa.table(
        "official_programs", sa.column("id"), sa.column("workouts", sa.JSON())
    )
    for key, workouts in db.execute(sa.select(programs)):
        for index, workout in enumerate(workouts, 1):
            if not all(
                row.get("exercise")
                for item in workout["exercises"]
                for row in [item, *item.get("alternatives", [])]
            ):
                continue
            snapshot = {
                "display_name": "Chan Flex",
                "usage": "",
                "frequency": "",
                "workouts": [
                    {
                        "name": workout["name"],
                        "notes": workout.get("notes"),
                        "exercises": workout["exercises"],
                    }
                ],
            }
            db.execute(
                listings.insert().values(
                    id=f"{key}-{index}",
                    revision=1,
                    withdrawn=False,
                    snapshot=snapshot,
                    revisions=[],
                )
            )


def downgrade():
    if not context.is_offline_mode() and op.get_bind().scalar(
        sa.text(
            "SELECT EXISTS(SELECT 1 FROM workout_listings WHERE author_id IS NOT NULL OR revision > 1 OR withdrawn) "
            "OR EXISTS(SELECT 1 FROM workouts WHERE catalog_origin IS NOT NULL)"
        )
    ):
        raise RuntimeError("Cannot discard published Workout revisions.")
    op.drop_table("workout_listings")
    op.drop_column("workouts", "catalog_origin")
