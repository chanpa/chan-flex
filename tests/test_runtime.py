import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine

from app.application import create_app
from app.exercise_catalog import DEFINITIONS
from app.services.exercise_revisions import official_id
from tests.database_templates import shared_template


def run(environment, action, *, cwd=None):
    return subprocess.run(
        [sys.executable, "-m", "app.runtime", action],
        env=environment,
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def test_fresh_installation_is_explicit(production, tmp_path):
    for action in ("check", "migrate", "serve", "preview"):
        assert run(production, action).returncode
        assert not (tmp_path / "training.db").exists()
    for action in ("init", "check", "migrate"):
        result = run(production, action)
        assert result.returncode == 0, result.stderr
    assert run(production, "init").returncode


@pytest.mark.parametrize(
    "setting,value",
    [
        ("ENV", "dev"),
        ("AUTH_PROVIDER", "local"),
        ("GOOGLE_CLIENT_ID", ""),
        ("GOOGLE_CLIENT_SECRET", ""),
        ("REDIRECT_URI", "http://localhost:8001/auth/callback/google"),
        ("SECRET_KEY", ""),
        ("ADMIN_EMAIL", ""),
        ("DATABASE_URL", ""),
    ],
)
def test_invalid_production_config_aborts_before_init(
    production, tmp_path, setting, value
):
    production[setting] = value
    result = run(production, "init")
    assert result.returncode and setting in result.stderr
    for secret in ("test-client-secret", "test-session-secret"):
        assert secret not in result.stderr + result.stdout
    assert not (tmp_path / "training.db").exists()


@pytest.fixture
def app_with_dotenv(tmp_path):
    package = tmp_path / "app"
    shutil.copytree(
        Path(__file__).parents[1] / "app",
        package,
        ignore=shutil.ignore_patterns(".env", "__pycache__"),
    )
    (package / ".env").write_text(
        "AUTH_PROVIDER=google\n"
        "SECRET_KEY=file-key\n"
        "GOOGLE_CLIENT_ID=file-client\n"
        "GOOGLE_CLIENT_SECRET=file-secret\n"
        "REDIRECT_URI=https://example.test/${GOOGLE_CLIENT_ID}\n"
    )
    return tmp_path


def test_app_entry_point_rejects_missing_production_secret(production, app_with_dotenv):
    production["PYTHON_DOTENV_DISABLED"] = "True"
    del production["GOOGLE_CLIENT_SECRET"]
    result = subprocess.run(
        [sys.executable, "-c", "from app.main import app"],
        cwd=app_with_dotenv,
        env=production,
        capture_output=True,
        text=True,
    )
    assert result.returncode and "Missing GOOGLE_CLIENT_SECRET" in result.stderr
    assert production["SECRET_KEY"] not in result.stderr


def test_entry_point_prefers_process_values_over_app_dotenv(app_with_dotenv):
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            """
from fastapi.testclient import TestClient
from app.main import app

with TestClient(app) as client:
    print(client.get("/auth/login", follow_redirects=False).headers["location"])
""",
        ],
        cwd=app_with_dotenv,
        env={"GOOGLE_CLIENT_ID": "process-client"},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "client_id=process-client" in result.stdout
    assert "redirect_uri=https%3A%2F%2Fexample.test%2Fprocess-client" in result.stdout


def initialize(environment):
    result = run(environment, "init")
    assert result.returncode == 0, result.stderr
    assert "Catalog committed: added=" in result.stdout


@pytest.fixture
async def installation(
    production, migration_url, monkeypatch, tmp_path_factory, worker_id
):
    production["DATABASE_URL"] = migration_url
    url = make_url(migration_url)
    if url.get_backend_name() == "sqlite":
        database = Path(url.database)

        def build(folder):
            initialize(
                {
                    **production,
                    "CHANFLEX_BACKUP_DIR": str(folder),
                    "DATABASE_URL": str(url.set(database=str(folder / database.name))),
                }
            )

        # The closed installation includes the account marker as well as the DB.
        template = shared_template(tmp_path_factory, worker_id, "installation", build)
        shutil.copytree(template, database.parent, dirs_exist_ok=True)
    else:
        initialize(production)
    monkeypatch.setenv("DATABASE_URL", migration_url)
    engine = create_async_engine(migration_url)
    try:
        yield engine
    finally:
        await engine.dispose()


async def test_runtime_provisions_official_exercises(production, installation):
    async def installed():
        async with installation.connect() as db:
            rows = await db.execute(
                text("""
                SELECT official_key, id FROM exercises
                WHERE is_shared AND NOT is_archived AND created_by IS NULL
            """)
            )
            return sorted(rows.all())

    initial = await installed()
    assert [key for key, _ in initial] == sorted(row["key"] for row in DEFINITIONS)
    async with installation.begin() as db:
        assert await db.scalar(text("SELECT count(*) FROM programs")) == 0
        params = {"id": initial[0].id}
        await db.execute(
            text("DELETE FROM exercise_muscles WHERE exercise_id=:id"), params
        )
        await db.execute(text("DELETE FROM exercises WHERE id=:id"), params)
    assert run(production, "check").returncode == 0
    with TestClient(create_app()) as client:
        assert client.get("/healthz").json() == {"status": "ok"}
    assert await installed() == initial[1:]
    for added in (1, 0):
        result = run(production, "migrate")
        assert (
            f"Catalog committed: added={added} updated=0 archived=0 restored=0 unchanged={len(initial) - added}"
            in result.stdout
        )
        assert result.returncode == 0, result.stderr
        assert await installed() == initial


async def test_failed_migration_rolls_back_exercises_and_allows_retry(
    production, installation
):
    # Leave the final reserved ID occupied after earlier additions can succeed.
    key = DEFINITIONS[-1]["key"]
    reserved = official_id(key)
    async with installation.begin() as db:
        await db.execute(text("DELETE FROM exercise_muscles"))
        await db.execute(
            text("DELETE FROM exercises WHERE id <> :id"), {"id": reserved}
        )
        await db.execute(
            text(
                "UPDATE exercises SET official_key=NULL, name='Private name', is_shared=false"
            )
        )
    for action, outcome in (("preview", "preview failed"), ("migrate", "rolled back")):
        failed = run(production, action)
        assert failed.returncode != 0
        assert f"Catalog {outcome}: Cannot install" in failed.stderr
        assert key in failed.stderr and reserved in failed.stderr
        assert "Private name" not in failed.stderr + failed.stdout
        assert "added=" not in failed.stdout + failed.stderr
    async with installation.begin() as db:
        assert await db.scalar(text("SELECT count(*) FROM exercises")) == 1
        assert await db.scalar(text("SELECT count(*) FROM exercise_muscles")) == 0
        await db.execute(text("DELETE FROM exercises"))
    retry = run(production, "migrate")
    assert retry.returncode == 0, retry.stderr
    async with installation.connect() as db:
        assert await db.scalar(text("SELECT count(*) FROM exercises")) == len(
            DEFINITIONS
        )


async def test_discover_and_copy_installed_exercises(installation, login_as):
    async with installation.begin() as db:
        await db.execute(
            text(
                "INSERT INTO users (id,google_id,email) VALUES ('1','1','test@example.org')"
            )
        )
        ids = set(await db.scalars(text("SELECT id FROM exercises")))
    with TestClient(create_app(), follow_redirects=False) as client:
        login_as(client, "1")
        pages = "".join(
            client.get(f"/discover/exercises?limit=100&offset={offset}")
            .raise_for_status()
            .text
            for offset in range(0, len(ids), 100)
        )
        assert all(f"/discover/exercises/{exercise_id}" in pages for exercise_id in ids)
        follow = client.post("/discover/programs/full-body-ab/follow")
        assert follow.status_code == 303, follow.text
        copy = client.post("/discover/workouts/tendon-knee/copy", data={"revision": 1})
        assert copy.status_code == 303, copy.text
    async with installation.connect() as db:
        assert set(await db.scalars(text("SELECT id FROM exercises"))) == ids
        choices = (
            await db.execute(
                text("""
            SELECT w.program_id, we.exercise_id FROM workouts w
            JOIN workout_exercises we ON we.workout_id=w.id
        """)
            )
        ).all()
        assert {program is None for program, _ in choices} == {True, False}
        assert all(exercise_id in ids for _, exercise_id in choices)


async def test_migration_corrects_discover_in_place(production, installation, login_as):
    exercise_id = official_id("Barbell Squat")
    path = f"/discover/exercises/{exercise_id}"
    async with installation.begin() as db:
        await db.execute(
            text(
                "INSERT INTO users (id,google_id,email) VALUES ('1','1','test@example.org')"
            )
        )
        params = {"id": exercise_id}
        await db.execute(
            text("INSERT INTO saved_exercises (user_id,exercise_id) VALUES ('1',:id)"),
            params,
        )
        await db.execute(
            text("""
            UPDATE exercises SET name='Old squat', description='Stale description',
            instructions='Old cues', video_url='https://www.youtube.com/watch?v=old',
            equipment='DUMBBELL', requirements='["dumbbell","bench"]'
            WHERE id=:id
        """),
            params,
        )
        await db.execute(
            text("DELETE FROM exercise_muscles WHERE exercise_id=:id"), params
        )
        await db.execute(
            text("""
            INSERT INTO exercise_muscles (exercise_id,muscle,role)
            VALUES (:id,'CHEST','PRIMARY'),(:id,'QUADS','SECONDARY')
        """),
            params,
        )
    for updated in (1, 0):
        result = run(production, "migrate")
        assert f"Catalog committed: added=0 updated={updated} " in result.stdout
        assert result.returncode == 0, result.stderr
        with TestClient(create_app()) as client:
            login_as(client, "1")
            search = "/discover/exercises?search="
            assert (
                path
                in client.get(
                    search + "Barbell+Squat&equipment=barbell&muscle=quads"
                ).text
            )
            for query in (
                "Old+squat",
                "Squat&equipment=dumbbell",
                "Squat&muscle=chest",
            ):
                assert path not in client.get(search + query).text
            detail = client.get(path).raise_for_status().text
            assert "The king of lower body exercises" in detail
            assert "Brace core and initiate" in detail
            assert "watch?v=old" not in detail and "Adjustable bench" not in detail
            assert "Rack" in detail
            assert path in client.get("/exercises/saved").text
        async with installation.connect() as db:
            assignments = await db.execute(
                text("SELECT muscle,role FROM exercise_muscles WHERE exercise_id=:id"),
                params,
            )
            muscles = dict(assignments.all())
            assert muscles["QUADS"] == "PRIMARY" and muscles["GLUTES"] == "SECONDARY"
            assert "CHEST" not in muscles


@pytest.mark.parametrize(
    ("key", "change"),
    [
        ("Wall Sit", "strength_unit='reps'"),
        ("Outdoor Walking", "activity_type='RUNNING'"),
        ("Outdoor Walking", "exercise_type='STRENGTH', activity_type=NULL"),
    ],
)
async def test_migration_rejects_incompatible_binding(
    production, installation, key, change
):
    async with installation.begin() as db:
        await db.execute(
            text(
                "UPDATE exercises SET name='Earlier press' WHERE official_key='Barbell Bench Press'"
            )
        )
        await db.execute(
            text(f"UPDATE exercises SET {change} WHERE official_key=:key"), {"key": key}
        )
    result = run(production, "migrate")
    assert result.returncode != 0
    assert key in result.stderr and official_id(key) in result.stderr
    async with installation.connect() as db:
        assert (
            await db.scalar(
                text(
                    "SELECT name FROM exercises WHERE official_key='Barbell Bench Press'"
                )
            )
            == "Earlier press"
        )


async def test_correction_preserves_reviewed_workout_choices(installation, login_as):
    from sqlalchemy.ext.asyncio import async_sessionmaker

    from app.db.models import Exercise, WorkoutExercise
    from app.exercise_catalog import catalog_rows
    from app.services.official_exercises import seed_exercises

    sessions = async_sessionmaker(installation)
    key = "Wall Sit"
    original = next(row for row in DEFINITIONS if row["key"] == key)
    correction = dict(original, name="Seated wall hold", requirements=["bench"])
    async with installation.begin() as db:
        await db.execute(
            text(
                "INSERT INTO users (id,google_id,email) VALUES ('1','1','test@example.org')"
            )
        )
    async with sessions.begin() as db:
        for shared in (True, False):
            db.add(
                Exercise(
                    name=correction["name"],
                    created_by="1",
                    is_shared=shared,
                    instructions="My own cue",
                )
            )
    with TestClient(create_app(), follow_redirects=False) as client:
        login_as(client, "1")
        for _ in range(2):
            copy = client.post(
                "/discover/workouts/tendon-knee/copy", data={"revision": 1}
            )
            assert copy.status_code == 303, copy.text
            async with sessions.begin() as db:
                await seed_exercises(db, catalog_rows([correction]))
    async with sessions() as db:
        rows = (
            await db.scalars(
                select(WorkoutExercise).where(
                    WorkoutExercise.exercise_id == official_id(key)
                )
            )
        ).all()
        assert len(rows) == 2
        for choice in rows:
            assert choice.option_index == 1 and choice.seconds == 30
            assert choice.prescribed_name == key
            assert choice.published_equipment["requirements"] == []
            assert choice.reviewed_exercise["requirements"] == []
        exercises = (
            await db.scalars(
                select(Exercise).where(Exercise.name == correction["name"])
            )
        ).all()
        assert len(exercises) == 3
        official = next(e for e in exercises if e.official_key == key)
        assert official.id == official_id(key) and official.requirements == ["bench"]
        assert {
            e.is_shared
            for e in exercises
            if e.created_by == "1" and e.instructions == "My own cue"
        } == {False, True}


async def test_retirement_restores_bookmark_and_identity(installation, login_as):
    from sqlalchemy.ext.asyncio import async_sessionmaker

    from app.exercise_catalog import DEFAULT_EXERCISES
    from app.services.official_exercises import seed_exercises, synchronize

    sessions = async_sessionmaker(installation)
    key = "Chin-Up"
    remaining = [row for row in DEFAULT_EXERCISES if row["official_key"] != key]
    path = f"/discover/exercises/{official_id(key)}"
    async with installation.begin() as db:
        await db.execute(
            text(
                "INSERT INTO users (id,google_id,email) VALUES ('1','1','test@example.org')"
            )
        )
    with TestClient(create_app()) as client:
        login_as(client, "1")
        client.post(path + "/save").raise_for_status()
        with pytest.raises(RuntimeError, match="Chin-Up"):
            async with sessions.begin() as db:
                await synchronize(db, remaining)
        for retired in (True, True, False, False):
            async with sessions.begin() as db:
                if retired:
                    await synchronize(db, remaining, retired={key: "reps"})
                    await seed_exercises(db, DEFAULT_EXERCISES, additive=True)
                else:
                    await synchronize(db, DEFAULT_EXERCISES)
            saved = client.get("/exercises/saved").raise_for_status().text
            assert ("Unavailable" in saved) == retired
            assert (f'href="{path}' in saved) != retired
            assert (
                path in client.get("/discover/exercises?search=Chin-Up").text
            ) != retired
            assert client.get(path).status_code == (404 if retired else 200)


async def test_retirement_requires_coordinated_official_alternatives(installation):
    from copy import deepcopy
    from sqlalchemy.ext.asyncio import async_sessionmaker

    from app.db.models import OfficialProgram, WorkoutListing
    from app.exercise_catalog import DEFAULT_EXERCISES
    from app.services.official_exercises import synchronize

    sessions = async_sessionmaker(installation)
    remaining = [row for row in DEFAULT_EXERCISES if row["official_key"] != "Wall Sit"]

    async def retire(db):
        await synchronize(db, remaining, retired={"Wall Sit": "seconds"})

    def replace(workouts):
        updated = deepcopy(workouts)
        for workout in updated:
            for movement in workout["exercises"]:
                for i, option in enumerate(movement.get("alternatives", [])):
                    if option["name"] == "Wall Sit":
                        movement["alternatives"][i] = replacement
        return updated

    async with sessions.begin() as db:
        program = await db.get(OfficialProgram, "tendon-health")
        previous = program.workouts
        replacement = next(
            option
            for workout in previous
            for movement in workout["exercises"]
            for option in movement.get("alternatives", [])
            if option["name"] == "Spanish Squat Hold"
        )
    with pytest.raises(RuntimeError, match="tendon-health.*Wall Sit"):
        async with sessions.begin() as db:
            await retire(db)
    async with sessions.begin() as db:
        program = await db.get(OfficialProgram, "tendon-health")
        program.revisions = [{"workouts": previous}]
        program.workouts = replace(previous)
    with pytest.raises(RuntimeError, match="tendon-.*Wall Sit"):
        async with sessions.begin() as db:
            await retire(db)
    async with sessions.begin() as db:
        for key in ("tendon-knee", "tendon-lower-body"):
            listing = await db.get(WorkoutListing, key)
            listing.revisions = [listing.snapshot]
            listing.snapshot = {
                **listing.snapshot,
                "workouts": replace(listing.snapshot["workouts"]),
            }
        await retire(db)
    async with sessions() as db:
        assert (await db.get(OfficialProgram, "tendon-health")).revisions[0][
            "workouts"
        ] == previous
        assert "Wall Sit" in str(
            (await db.get(WorkoutListing, "tendon-knee")).revisions
        )


async def test_retirement_prevents_stale_follow_and_new_choices(installation, login_as):
    from sqlalchemy.ext.asyncio import async_sessionmaker

    from app.db.models import OfficialProgram
    from app.exercise_catalog import DEFAULT_EXERCISES
    from app.services.official_exercises import synchronize

    sessions = async_sessionmaker(installation)
    key = "Chin-Up"
    remaining = [row for row in DEFAULT_EXERCISES if row["official_key"] != key]
    async with sessions.begin() as db:
        await db.execute(
            text(
                "INSERT INTO users (id,google_id,email) VALUES ('1','1','test@example.org')"
            )
        )
        await synchronize(db, remaining, retired={key: "reps"})
        # Simulate an outdated process with an old publication and seed defaults.
        db.add(
            OfficialProgram(
                id="old",
                name="Earlier",
                description="",
                progression="",
                workouts=[
                    {"name": "Pull", "exercises": [{"name": key, "sets": 1, "reps": 5}]}
                ],
            )
        )
    with TestClient(create_app(), follow_redirects=False) as client:
        login_as(client, "1")
        assert client.post("/discover/programs/old/follow").status_code == 409
        source = client.post("/workouts", data={"name": "New"}).headers["location"]
        response = client.post(
            source + "/exercises",
            data={"exercise_id": official_id(key), "sets": 1, "reps": 5},
        )
        assert response.status_code == 404
        assert client.get("/discover/exercises/" + official_id(key)).status_code == 404


async def test_catalog_preview_matches_mixed_release(
    production, installation, tmp_path
):
    from sqlalchemy.ext.asyncio import async_sessionmaker

    from app.db.models import OfficialProgram

    for entry in ("app", "alembic", "alembic.ini"):
        if entry == "app":
            shutil.copytree(
                entry, tmp_path / entry, ignore=shutil.ignore_patterns("__pycache__")
            )
        else:
            (tmp_path / entry).symlink_to(Path(entry).resolve())
    with (tmp_path / "app/exercise_catalog.py").open("a") as catalog:
        catalog.write(
            '\nRETIRED["Chin-Up"] = "reps"\nDEFAULT_EXERCISES[:] = [r for r in DEFAULT_EXERCISES if r["official_key"] != "Chin-Up"]\n'
        )

    async with installation.begin() as db:
        await db.execute(
            text(
                "INSERT INTO users (id,google_id,email) VALUES ('1','1','private@example.org')"
            )
        )
        await db.execute(
            text("UPDATE exercises SET description='old' WHERE official_key='Wall Sit'")
        )
        await db.execute(
            text("UPDATE exercises SET is_archived=true WHERE official_key='Push-Up'")
        )
        await db.execute(
            text("DELETE FROM exercise_muscles WHERE exercise_id=:id"),
            {"id": official_id("Plank")},
        )
        await db.execute(text("DELETE FROM exercises WHERE official_key='Plank'"))

    async def snapshot():
        async with installation.connect() as db:
            return [
                sorted(
                    (await db.execute(text(f"SELECT * FROM {table}"))).all(), key=str
                )
                for table in (
                    "users",
                    "exercises",
                    "exercise_muscles",
                    "alembic_version",
                )
            ]

    sessions = async_sessionmaker(installation)
    async with sessions.begin() as db:
        program = await db.get(OfficialProgram, "tendon-health")
        previous = program.workouts
        program.workouts = [
            {
                "name": "Pull",
                "exercises": [
                    {
                        "name": "Earlier label",
                        "exercise": {"id": official_id("Chin-Up")},
                        "sets": 1,
                        "reps": 5,
                    }
                ],
            }
        ]
    unsafe = run(production, "preview", cwd=tmp_path)
    assert unsafe.returncode != 0
    assert "Chin-Up" in unsafe.stderr and "unavailable" in unsafe.stderr
    async with sessions.begin() as db:
        program = await db.get(OfficialProgram, "tendon-health")
        program.workouts = previous

    before = await snapshot()
    marker = tmp_path / ".expected-users"
    preview = run(production, "preview", cwd=tmp_path)
    assert preview.returncode == 0, preview.stderr
    totals = f"added=1 updated=1 archived=1 restored=1 unchanged={len(DEFINITIONS) - 4}"
    assert f"Catalog preview: {totals}" in preview.stdout
    assert await snapshot() == before and marker.read_text() == "[]"
    migration = run(production, "migrate", cwd=tmp_path)
    assert migration.returncode == 0, migration.stderr
    assert f"Catalog committed: {totals}" in migration.stdout
    retry = run(production, "migrate", cwd=tmp_path)
    assert retry.returncode == 0, retry.stderr
    assert (
        f"added=0 updated=0 archived=0 restored=0 unchanged={len(DEFINITIONS)}"
        in retry.stdout
    )
