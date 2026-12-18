"""Publish Official free-weight choices and retain the prior listing snapshots."""

import json
from dataclasses import asdict

import sqlalchemy as sa

from alembic import context, op
from app.official_program_templates_v2 import PROGRAMS

revision = "20261218_free_weights"
down_revision = "20261218_requirements"


def upgrade():
    if context.is_offline_mode() or "revisions" not in {
        column["name"]
        for column in sa.inspect(op.get_bind()).get_columns("official_programs")
    }:
        op.add_column(
            "official_programs",
            sa.Column("revisions", sa.JSON, nullable=False, server_default="[]"),
        )
    listings = official_programs()
    c = listings.c
    sqlite = op.get_context().dialect.name == "sqlite"
    obj = sa.func.json_object if sqlite else sa.func.json_build_object
    array = sa.func.json_array if sqlite else sa.func.json_build_array
    for template in PROGRAMS:
        prior = obj(
            "name",
            c.name,
            "description",
            c.description,
            "progression",
            c.progression,
            "duration_weeks",
            c.duration_weeks,
            "rest_days",
            2 if template.key == "mentzer-inspired" else None,
            "workouts",
            sa.func.json(c.workouts) if sqlite else c.workouts,
        )
        op.execute(
            listings.update()
            .where(c.id == template.key, c.revision == 1)
            .values(
                revisions=array(obj("revision", c.revision, "snapshot", prior)),
                revision=op.inline_literal(2),
                progression=op.inline_literal(template.progression),
                workouts=op.inline_literal(
                    json.dumps([asdict(w) for w in template.workouts])
                ),
            )
        )


def official_programs():
    return sa.table(
        "official_programs",
        sa.column("id"),
        sa.column("revision"),
        sa.column("name"),
        sa.column("description"),
        sa.column("progression"),
        sa.column("workouts"),
        sa.column("duration_weeks"),
        sa.column("revisions", sa.JSON),
    )


def downgrade():
    listings = official_programs()
    prior = listings.c.revisions[0]
    snapshot = prior["snapshot"]
    op.execute(
        listings.update()
        .where(
            listings.c.id.in_([template.key for template in PROGRAMS]),
            listings.c.revision == 2,
            prior["revision"].as_integer() == 1,
        )
        .values(
            revision=prior["revision"].as_integer(),
            name=snapshot["name"].as_string(),
            description=snapshot["description"].as_string(),
            progression=snapshot["progression"].as_string(),
            duration_weeks=snapshot["duration_weeks"].as_integer(),
            workouts=snapshot["workouts"].as_json(),
        )
    )
    op.drop_column("official_programs", "revisions")
