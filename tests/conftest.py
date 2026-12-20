import asyncio
import os
import shutil
import subprocess
import sys
import base64
import json
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from uuid import uuid4
from sqlalchemy.engine import make_url
from sqlalchemy.schema import CreateSchema, DropSchema

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from itsdangerous import TimestampSigner
from sqlalchemy import create_engine, event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from starlette.datastructures import State

from app.db.base import Base
from app.db.models import (
    Exercise,
    Program,
    User,
    Workout,
    WorkoutExercise,
)  # noqa: F401 - import all model metadata
from app.db.models.exercise import Equipment, ExerciseCategory
from app.dependencies import get_db
from app.application import create_app
from app.config import Settings
from tests.database_templates import shared_template


@pytest.fixture(autouse=True)
def local_environment(monkeypatch):
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setenv("ENV", "dev")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")
    monkeypatch.setenv("AUTH_PROVIDER", "local")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")


@pytest.fixture
def production(tmp_path):
    return {
        "ENV": "production",
        "CHANFLEX_BACKUP_DIR": str(tmp_path),
        "AUTH_PROVIDER": "google",
        "GOOGLE_CLIENT_ID": "test-client",
        "GOOGLE_CLIENT_SECRET": "test-client-secret",
        "REDIRECT_URI": "https://flex.chanpalizer.com/auth/callback/google",
        "SECRET_KEY": "test-session-secret",
        "ADMIN_EMAIL": "admin@example.test",
        "DATABASE_URL": f"sqlite+aiosqlite:///{tmp_path}/training.db",
    }


@pytest.fixture(scope="session")
def reset_template(tmp_path_factory, worker_id):
    directory = shared_template(tmp_path_factory, worker_id, "reset", build_reset)
    return directory / "chanflex.db", (directory / "output").read_text()


def build_reset(tmp_path):
    root = Path(__file__).resolve().parents[1]
    for entry in (".nvmrc", "alembic", "alembic.ini", "scripts"):
        (tmp_path / entry).symlink_to(root / entry)

    database = tmp_path / "chanflex.db"
    database.write_text("A disposable database left over from a previous run.")
    env = {
        **os.environ,
        "PYTHONPATH": str(root),
        "UV_PROJECT": str(root),
        "PYTHON_DOTENV_DISABLED": "1",
        "SECRET_KEY": "test-secret-key",
        "AUTH_PROVIDER": "local",
        "ENV": "production",
    }
    env.pop("DATABASE_URL", None)
    command = subprocess.run(
        ["make", "-f", str(root / "Makefile"), "reset"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert command.returncode == 0, command.stdout + command.stderr
    (tmp_path / "output").write_text(command.stdout)


@pytest.fixture
def reset_database(reset_template, tmp_path):
    # All reset subprocesses have exited. Keep the template closed and immutable.
    template, output = reset_template
    return shutil.copyfile(template, tmp_path / template.name), output


@pytest.fixture(scope="session")
def sqlite_schema():
    # Build the schema once per worker. Replay only DDL into a new SQLite
    # database so test commits and rollbacks remain completely independent.
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with engine.connect() as connection:
            return "\n".join(connection.connection.driver_connection.iterdump())
    finally:
        engine.dispose()


@asynccontextmanager
async def isolated_session(url, sqlite_schema):
    engine = create_async_engine(url)
    try:
        async with engine.begin() as connection:
            if engine.dialect.name == "sqlite":
                raw = await connection.get_raw_connection()
                await raw.driver_connection.executescript(sqlite_schema)
            else:
                await connection.run_sync(Base.metadata.create_all)
        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            yield session
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def db_session(sqlite_schema):
    async with isolated_session(
        "sqlite+aiosqlite:///:memory:", sqlite_schema
    ) as session:
        yield session


def pytest_addoption(parser):
    parser.addoption(
        "--postgres",
        action="store_true",
        help="Run transaction tests on disposable PostgreSQL schemas",
    )


def pytest_collection_modifyitems(config, items):
    # These batch rehearsals build an entire publication or overlapping PR.
    # Split by fixture dependency so new parameter combinations follow them.
    for item in items:
        if {"publication", "overlapping_worker"}.intersection(item.fixturenames):
            item.add_marker(pytest.mark.publication)

    if config.getoption("--postgres"):
        selected = [
            item
            for item in items
            if {"race_posts", "request_database", "migration_url"}.intersection(
                item.fixturenames
            )
        ]
        config.hook.pytest_deselected(
            items=[item for item in items if item not in selected]
        )
        # Spread the long migrations over workers before the shorter requests.
        selected.sort(key=lambda item: "migration_url" not in item.fixturenames)
        items[:] = selected


@pytest_asyncio.fixture
async def transaction_url(request, tmp_path):
    if not request.config.getoption("--postgres"):
        yield f"sqlite+aiosqlite:///{tmp_path / 'test.db'}"
        return
    url = make_url(os.environ["CHANFLEX_TEST_POSTGRES_URL"])
    if url.drivername != "postgresql+psycopg":
        pytest.fail("Use a dedicated postgresql+psycopg test database")
    schema = "test_" + uuid4().hex
    admin = create_async_engine(url)
    try:
        async with admin.begin() as conn:
            await conn.execute(CreateSchema(schema))
        try:
            yield url.update_query_dict(
                {"options": f"-csearch_path={schema} -clock_timeout=8000"}
            )
        finally:
            async with admin.begin() as conn:
                await conn.execute(DropSchema(schema, cascade=True))
    finally:
        await admin.dispose()


@pytest_asyncio.fixture
async def file_db_session(transaction_url, sqlite_schema):
    async with isolated_session(transaction_url, sqlite_schema) as session:
        yield session


@pytest_asyncio.fixture
async def user(db_session):
    user = User(
        google_id="google-test-user",
        email="tester@example.test",
        email_verified=True,
        name="Test User",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def workout_with_exercise(db_session, user):
    exercise = Exercise(
        name="Regression Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    program = Program(user_id=user.id, name="Regression Program")
    db_session.add_all([exercise, program])
    await db_session.flush()

    workout = Workout(program_id=program.id, name="Regression Workout", day_number=1)
    db_session.add(workout)
    await db_session.flush()

    workout_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        position=1,
        sets=2,
        reps=8,
    )
    db_session.add(workout_exercise)
    await db_session.commit()
    return {
        "exercise": exercise,
        "program": program,
        "workout": workout,
        "workout_exercise": workout_exercise,
    }


@pytest.fixture(scope="session")
def local_app():
    # Register routes once per worker. Tests of startup or other configurations
    # call create_app directly.
    return create_app(
        Settings(
            production=False,
            provider="local",
            secret_key="test-secret-key",
            database_url="sqlite+aiosqlite:///:memory:",
        )
    )


@pytest.fixture
def app(local_app, db_session, monkeypatch):
    async def override_db():
        yield db_session

    state = State()
    state.settings = local_app.state.settings
    state.sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)
    monkeypatch.setattr(local_app, "state", state)
    monkeypatch.setattr(local_app, "dependency_overrides", {get_db: override_db})
    return local_app


@pytest_asyncio.fixture
async def request_database(app, file_db_session, monkeypatch):
    """Run real get_db cleanup and inspect each result on a fresh connection."""
    sessions = async_sessionmaker(file_db_session.bind, expire_on_commit=False)
    monkeypatch.delitem(app.dependency_overrides, get_db)
    monkeypatch.setattr(app.state, "sessions", sessions)
    observer = create_async_engine(file_db_session.bind.url, poolclass=NullPool)
    try:
        yield async_sessionmaker(observer)
    finally:
        await observer.dispose()


@pytest.fixture
def lose_redirect(app, request_database):
    """Interrupt ASGI delivery after the handler has built its redirect."""

    async def interrupted(scope, receive, send):
        async def disconnect(message):
            assert message["type"] == "http.response.start"
            assert message["status"] in (303, 307)
            raise ConnectionError("Lost redirect")

        await app(scope, receive, disconnect)

    async def request(client, method, url, **kwargs):
        async with AsyncClient(
            transport=ASGITransport(app=interrupted),
            base_url=client.base_url,
            cookies=client.cookies,
        ) as disconnected:
            with pytest.raises(ConnectionError, match="Lost redirect"):
                await disconnected.request(method, url, **kwargs)

    return request


@pytest.fixture
def fail_commit(request_database, file_db_session):
    engine = file_db_session.bind.sync_engine

    def interrupt(connection):
        raise RuntimeError("Injected failure before database commit")

    @contextmanager
    def failure():
        event.listen(engine, "commit", interrupt)
        try:
            with pytest.raises(
                RuntimeError, match="Injected failure before database commit"
            ):
                yield
        finally:
            event.remove(engine, "commit", interrupt)

    return failure


@pytest_asyncio.fixture
async def unavailable_database(app, tmp_path, monkeypatch):
    database = tmp_path / "missing" / "test.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{database}")
    monkeypatch.delitem(app.dependency_overrides, get_db)
    monkeypatch.setattr(app.state, "sessions", async_sessionmaker(engine))
    try:
        yield
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def client(app, user):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as test_client:
        test_client.cookies.set("session", _signed_session(user.id))
        yield test_client


@pytest.fixture
def race_posts(app, client, db_session, monkeypatch):
    async def post_in_commit_order(
        first_url,
        second_url,
        *,
        first_data=None,
        second_data=None,
        first_json=None,
        second_json=None,
    ):
        first_ready = asyncio.Event()
        second_writing = asyncio.Event()
        release_first = asyncio.Event()

        class GatedSession(AsyncSession):
            async def commit(self):
                await self.flush()
                first_ready.set()
                await release_first.wait()
                await super().commit()

        first_sessions = async_sessionmaker(
            db_session.bind, class_=GatedSession, expire_on_commit=False
        )
        sessions = async_sessionmaker(db_session.bind, expire_on_commit=False)

        def signal_write(conn, cursor, statement, params, context, executemany):
            # PostgreSQL writers can block on the row lock before issuing DML.
            if (
                context.isinsert
                or context.isupdate
                or context.isdelete
                or "FOR UPDATE" in statement.upper()
            ):
                second_writing.set()

        async def concurrent_db():
            if not first_ready.is_set():
                async with first_sessions() as session:
                    await session.connection()
                    yield session
                return

            async with sessions() as session:
                connection = await session.connection()
                event.listen(
                    connection.sync_connection, "before_cursor_execute", signal_write
                )
                try:
                    yield session
                finally:
                    event.remove(
                        connection.sync_connection,
                        "before_cursor_execute",
                        signal_write,
                    )

        with monkeypatch.context() as patch:
            patch.setitem(app.dependency_overrides, get_db, concurrent_db)
            async with asyncio.timeout(5), asyncio.TaskGroup() as requests:
                first = requests.create_task(
                    client.post(first_url, data=first_data, json=first_json)
                )
                await first_ready.wait()
                second = requests.create_task(
                    client.post(second_url, data=second_data, json=second_json)
                )
                await second_writing.wait()
                release_first.set()
            return first.result(), second.result()

    return post_in_commit_order


@pytest.fixture
def login_as():
    def sign_in(test_client, user_id: str):
        test_client.cookies.set("session", _signed_session(user_id))

    return sign_in


@pytest_asyncio.fixture
async def anonymous_client(app):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as test_client:
        yield test_client


def _signed_session(user_id: str) -> str:
    session_data = base64.b64encode(json.dumps({"user_id": user_id}).encode("utf-8"))
    return TimestampSigner("test-secret-key").sign(session_data).decode("utf-8")


@pytest.fixture
def migration_url(transaction_url):
    return make_url(transaction_url).render_as_string(hide_password=False)
