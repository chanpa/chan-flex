"""Distinguish strength and cardio Exercises.

Revision ID: 20261214_exercise_types
Revises: 20261213_personal_timezone
"""

import sqlalchemy as sa

from alembic import op

revision = "20261214_exercise_types"
down_revision = "20261213_personal_timezone"
branch_labels = None
depends_on = None

EXERCISE_CATEGORIES = (
    "STRENGTH",
    "CARDIO",
    "MOBILITY",
    "PLYOMETRIC",
    "HYPERTROPHY",
)
ACTIVITY_TYPES = (
    "WALKING",
    "RUNNING",
    "TREADMILL",
    "CYCLING",
    "STATIONARY_CYCLING",
    "ROWING",
    "SWIMMING",
    "ELLIPTICAL",
    "STAIR_CLIMBING",
    "JUMP_ROPE",
    "OTHER",
)
EXERCISE_TYPE = sa.Enum("STRENGTH", "CARDIO", name="exercisetype")
ACTIVITY_TYPE = sa.Enum(*ACTIVITY_TYPES, name="activitytype")


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        EXERCISE_TYPE.create(bind, checkfirst=False)
        ACTIVITY_TYPE.create(bind, checkfirst=False)
    op.add_column(
        "exercises",
        sa.Column(
            "exercise_type",
            EXERCISE_TYPE,
            nullable=False,
            server_default="STRENGTH",
        ),
    )
    op.add_column(
        "exercises",
        sa.Column(
            "activity_type",
            ACTIVITY_TYPE,
            nullable=True,
        ),
    )
    op.add_column(
        "exercises",
        sa.Column("supported_measurements", sa.JSON(), nullable=True),
    )

    # An existing category is the only evidence available. It proves the
    # Exercise was classified as cardio, but not which activity type or which
    # measurements applied. Leave those unknown instead of inventing values.
    op.execute(
        "UPDATE exercises SET exercise_type = 'CARDIO' WHERE category = 'CARDIO'"
    )

    with op.batch_alter_table("exercises", schema=None) as batch_op:
        batch_op.alter_column(
            "category",
            existing_type=sa.Enum(*EXERCISE_CATEGORIES, name="exercisecategory"),
            nullable=True,
        )
        batch_op.alter_column(
            "equipment",
            existing_type=sa.Enum(
                "BARBELL",
                "DUMBBELL",
                "CABLE",
                "MACHINE",
                "BODYWEIGHT",
                "KETTLEBELL",
                "RESISTANCE_BAND",
                "OTHER",
                name="equipment",
            ),
            nullable=True,
        )


def downgrade() -> None:
    op.execute("UPDATE exercises SET category = 'CARDIO' WHERE category IS NULL")
    op.execute("UPDATE exercises SET equipment = 'OTHER' WHERE equipment IS NULL")

    with op.batch_alter_table("exercises", schema=None) as batch_op:
        batch_op.alter_column(
            "category",
            existing_type=sa.Enum(*EXERCISE_CATEGORIES, name="exercisecategory"),
            nullable=False,
        )
        batch_op.alter_column(
            "equipment",
            existing_type=sa.Enum(
                "BARBELL",
                "DUMBBELL",
                "CABLE",
                "MACHINE",
                "BODYWEIGHT",
                "KETTLEBELL",
                "RESISTANCE_BAND",
                "OTHER",
                name="equipment",
            ),
            nullable=False,
        )

    op.drop_column("exercises", "supported_measurements")
    op.drop_column("exercises", "activity_type")
    op.drop_column("exercises", "exercise_type")
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        ACTIVITY_TYPE.drop(bind, checkfirst=False)
        EXERCISE_TYPE.drop(bind, checkfirst=False)
