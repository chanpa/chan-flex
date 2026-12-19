"""Preserve rep prescriptions and introduce separately measured holds."""

from uuid import NAMESPACE_URL, uuid5

import sqlalchemy as sa
from alembic import context, op

revision = "20261219_strength"
down_revision = "20261219_workouts"


def columns():
    yield (
        "exercises",
        sa.Column("strength_unit", sa.String(7), server_default="reps", nullable=False),
    )
    yield "workout_exercises", sa.Column("seconds", sa.Integer())
    yield "workout_exercises", sa.Column("load_kg", sa.Float())
    for table in ("workout_exercises", "session_sets"):
        yield (
            table,
            sa.Column("side", sa.String(8), server_default="together", nullable=False),
        )
    yield "session_sets", sa.Column("duration_seconds", sa.Integer())


def upgrade():
    for table, column in columns():
        if context.is_offline_mode() or column.name not in {
            c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)
        }:
            op.add_column(table, column)
    # Copy only catalog movements. All prior results and plans stay on their original ID.
    for name in ("Plank", "Side Plank"):
        key = uuid5(NAMESPACE_URL, f"chan-flex/exercises/v2/{name}")
        legacy = f"{name} (legacy reps)"
        op.execute(
            f"UPDATE exercises SET strength_unit='seconds' WHERE id='{key}' AND name='{name}' AND is_shared AND source_id IS NULL"
        )
        op.execute(f"""UPDATE exercises SET name='{legacy}',is_archived=true
            WHERE name='{name}' AND is_shared AND source_id IS NULL AND created_by IS NULL
            AND exercise_type='STRENGTH' AND strength_unit='reps'""")
        op.execute(f"""INSERT INTO exercises (id,name,is_shared,is_archived,exercise_type,category,equipment,description,requirements,instructions,video_url,created_at,strength_unit)
            SELECT '{key}','{name}',true,false,exercise_type,category,equipment,description,requirements,instructions,video_url,created_at,'seconds' FROM exercises
            WHERE name='{legacy}' AND is_shared AND source_id IS NULL AND created_by IS NULL
            AND NOT EXISTS (SELECT 1 FROM exercises WHERE id='{key}')""")
        op.execute(f"""INSERT INTO exercise_muscles (exercise_id,muscle,role)
            SELECT '{key}',m.muscle,m.role FROM exercise_muscles m JOIN exercises e ON e.id=m.exercise_id
            WHERE e.name='{legacy}' AND e.is_shared AND e.source_id IS NULL AND e.created_by IS NULL
            AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id='{key}')""")


def downgrade():
    # A downgrade cannot represent timed work or side-specific prescriptions.
    op.execute("CREATE TEMPORARY TABLE strength_guard (n INTEGER CHECK (n=0))")
    op.execute(
        "INSERT INTO strength_guard SELECT count(*) FROM workout_exercises WHERE seconds IS NOT NULL OR load_kg IS NOT NULL OR side <> 'together'"
    )
    keys = ",".join(
        f"'{uuid5(NAMESPACE_URL, 'chan-flex/exercises/v2/' + name)}'"
        for name in ("Plank", "Side Plank")
    )
    op.execute(
        f"INSERT INTO strength_guard SELECT count(*) FROM exercises WHERE strength_unit='seconds' AND id NOT IN ({keys})"
    )
    op.execute(
        f"INSERT INTO strength_guard SELECT count(*) FROM saved_exercises WHERE exercise_id IN ({keys})"
    )
    for name in ("Plank", "Side Plank"):
        key = uuid5(NAMESPACE_URL, f"chan-flex/exercises/v2/{name}")
        legacy = f"{name} (legacy reps)"
        exists = f"EXISTS (SELECT 1 FROM exercises WHERE name='{legacy}' AND is_shared AND source_id IS NULL AND created_by IS NULL)"
        op.execute(
            f"DELETE FROM exercise_muscles WHERE exercise_id='{key}' AND {exists}"
        )
        op.execute(f"DELETE FROM exercises WHERE id='{key}' AND {exists}")
        op.execute(
            f"UPDATE exercises SET name='{name}',is_archived=false WHERE name='{legacy}' AND is_shared AND source_id IS NULL AND created_by IS NULL"
        )
    op.execute("DROP TABLE strength_guard")
    for table, column in reversed(list(columns())):
        op.drop_column(table, column.name)
