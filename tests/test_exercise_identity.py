import os
import subprocess
import sys

import pytest
from sqlalchemy.engine import make_url
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import create_async_engine

from app.services.exercise_revisions import official_id


@pytest.fixture
def migration_url(transaction_url):
    return make_url(transaction_url).render_as_string(hide_password=False)


async def test_upgrade_preserves_bindings_and_allows_corrected_retry(migration_url):
    def migrate(target):
        return subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", target],
            env={**os.environ, "DATABASE_URL": str(migration_url)},
            text=True,
            capture_output=True,
            timeout=30,
        )

    engine = create_async_engine(migration_url)
    if engine.dialect.name == "postgresql":
        # Legacy revision IDs exceed Alembic’s default 32-character column.
        async with engine.begin() as db:
            await db.execute(
                text(
                    "CREATE TABLE alembic_version(version_num VARCHAR(64) PRIMARY KEY)"
                )
            )
    initial = migrate("20261222_workout_names")
    assert initial.returncode == 0, initial.stderr
    async with engine.begin() as db:
        await db.execute(
            text("""
            INSERT INTO users (id,google_id,email,created_at)
            VALUES ('owner','owner','owner@example.test',CURRENT_TIMESTAMP)
        """)
        )
        await db.execute(
            text("""
            INSERT INTO exercises (id,name,category,equipment,created_by,created_at)
            VALUES ('first','Pull-Up','STRENGTH','BODYWEIGHT',NULL,CURRENT_TIMESTAMP),
                   ('second','Pull-Up (Official)','STRENGTH','BODYWEIGHT',NULL,CURRENT_TIMESTAMP),
                   ('followed','Push-Up (Official)','STRENGTH','BODYWEIGHT',NULL,CURRENT_TIMESTAMP),
                   ('contribution','Push-Up','STRENGTH','BODYWEIGHT','owner',CURRENT_TIMESTAMP),
                   (:reserved,'Barbell Bench Press','STRENGTH','BARBELL',NULL,CURRENT_TIMESTAMP)
        """),
            dict(reserved=official_id("Barbell Bench Press")),
        )
        await db.execute(
            text("INSERT INTO saved_exercises VALUES ('owner','followed')")
        )
    failed = migrate("head")
    assert failed.returncode != 0
    assert all(term in failed.stderr for term in ("Pull-Up", "first", "second")), (
        failed.stderr
    )
    async with engine.begin() as db:
        assert (
            await db.scalar(text("SELECT version_num FROM alembic_version"))
            == "20261222_workout_names"
        )
        assert (
            await db.scalar(text("SELECT name FROM exercises WHERE id='followed'"))
            == "Push-Up (Official)"
        )
        await db.execute(
            text("UPDATE exercises SET created_by='owner' WHERE id='second'")
        )
        await db.execute(
            text("""
            INSERT INTO exercises (id,name,exercise_type,activity_type,supported_measurements,created_at)
            VALUES ('walk','Outdoor Walking','CARDIO','WALKING','["power"]',CURRENT_TIMESTAMP)
        """)
        )
    conflict = migrate("head")
    assert conflict.returncode != 0
    assert "Outdoor Walking" in conflict.stderr and "measurement" in conflict.stderr
    async with engine.begin() as db:
        await db.execute(
            text("UPDATE exercises SET supported_measurements=NULL WHERE id='walk'")
        )
        await db.execute(
            text(
                "UPDATE exercises SET created_by='owner' WHERE name='Barbell Bench Press'"
            )
        )
    occupied = migrate("head")
    assert occupied.returncode != 0
    assert "Barbell Bench Press" in occupied.stderr and "ownership" in occupied.stderr
    async with engine.begin() as db:
        await db.execute(
            text(
                "UPDATE exercises SET created_by=NULL WHERE name='Barbell Bench Press'"
            )
        )
    retry = migrate("head")
    assert retry.returncode == 0, retry.stderr
    async with engine.connect() as db:
        assert dict(
            (await db.execute(text("SELECT id,official_key FROM exercises"))).all()
        ) == {
            "walk": "Outdoor Walking",
            "first": "Pull-Up",
            "second": None,
            "followed": "Push-Up",
            "contribution": None,
            official_id("Barbell Bench Press"): "Barbell Bench Press",
        }
        assert (
            await db.execute(
                text(
                    "SELECT exercise_id,name FROM saved_exercises JOIN exercises ON exercise_id=id"
                )
            )
        ).one() == ("followed", "Push-Up")
        with pytest.raises(IntegrityError):
            await db.execute(
                text("UPDATE exercises SET official_key='Pull-Up' WHERE id='walk'")
            )
    await engine.dispose()
