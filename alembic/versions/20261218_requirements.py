"""Preserve complete Exercise equipment requirements."""

import json

import sqlalchemy as sa

from alembic import context, op
from app.equipment_requirements_v1 import REQUIREMENTS, official_workouts
from app.published_equipment_v1 import PUBLISHED_EQUIPMENT

revision = "20261218_requirements"
down_revision = "20261217_rest"


def upgrade() -> None:
    op.add_column("exercises", sa.Column("requirements", sa.JSON(), nullable=True))

    exercises = sa.table(
        "exercises",
        sa.column("name"),
        sa.column("equipment"),
        sa.column("description", sa.Text),
        sa.column("created_by"),
        sa.column("requirements"),
    )
    equipment = sa.cast(exercises.c.equipment, sa.Text)
    for name, category in PUBLISHED_EQUIPMENT.items():
        # Include the fallback name used when following after a name collision.
        op.execute(
            exercises.update()
            .where(
                exercises.c.created_by.is_(None),
                exercises.c.name.in_([name, f"{name} (Official)"]),
                equipment == (category.upper() if category else None),
            )
            .values(requirements=op.inline_literal(json.dumps(REQUIREMENTS[name])))
        )

    op.execute(
        exercises.update()
        .where(
            exercises.c.created_by.is_(None),
            exercises.c.name.in_(["Dumbbell Step-Up", "Dumbbell Step-Up (Official)"]),
            equipment == "DUMBBELL",
            exercises.c.description
            == "A single-leg exercise that uses a stable box or bench to train the legs and hips.",
        )
        .values(
            description="A single-leg exercise that uses a stable step or box to train the legs and hips."
        )
    )

    # Offline deployments use the same frozen map when reading Official v1.
    if context.is_offline_mode():
        return
    listings = sa.table(
        "official_programs", sa.column("id"), sa.column("workouts", sa.JSON)
    )
    for key, workouts in op.get_bind().execute(sa.select(listings)).all():
        updated = official_workouts(workouts)
        if updated != workouts:
            op.execute(
                listings.update().where(listings.c.id == key).values(workouts=updated)
            )


def downgrade() -> None:
    op.drop_column("exercises", "requirements")
