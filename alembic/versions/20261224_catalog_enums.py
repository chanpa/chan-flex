"""Allow the release Exercise classifications on PostgreSQL."""

from alembic import op

revision = "20261224_catalog_enums"
down_revision = "20261223_official_key"
branch_labels = None
depends_on = None


def upgrade():
    if op.get_bind().dialect.name != "postgresql":
        return
    op.execute("ALTER TYPE exercisecategory ADD VALUE IF NOT EXISTS 'HYPERTROPHY'")
    for muscle in (
        "ACHILLES",
        "ADDUCTORS",
        "BICEPS",
        "BRACHIALIS",
        "FOREARMS",
        "FRONT_DELTS",
        "GLUTES",
        "GROIN",
        "HAMSTRINGS",
        "HIP_FLEXORS",
        "INNER_THIGH",
        "LATS",
        "OBLIQUES",
        "QUADS",
        "REAR_DELTS",
        "RHOMBOIDS",
        "SIDE_DELTS",
        "SPINE_ERECTORS",
        "TIBIA",
        "TRAPS",
        "TRICEPS",
    ):
        op.execute(f"ALTER TYPE musclegroup ADD VALUE IF NOT EXISTS '{muscle}'")


def downgrade():
    # Keep enum labels that may already be referenced by training data.
    pass
