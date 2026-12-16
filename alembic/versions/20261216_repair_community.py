"""Repair databases upgraded to the curated catalog before the community merge."""

import sqlalchemy as sa
from alembic import context, op

revision = "20261216_repair_community"
down_revision = "20261216_curated_official_programs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Offline SQL follows the merged history, which already includes community
    # DDL. Repairing a pre-merge database requires online schema inspection.
    if context.is_offline_mode():
        return

    # The curated revision originally had only the catalog parent. Databases
    # already stamped with it skipped the entire community branch on upgrade.
    if sa.inspect(op.get_bind()).has_table("community_programs"):
        return

    for missing in (
        "20261216_community_programs",
        "20261216_community_program_revisions",
        "20261216_community_reports",
    ):
        context.script.get_revision(missing).module.upgrade()


def downgrade() -> None:
    # The merged parent already requires the community schema.
    pass
