import pytest
import os
from sqlalchemy import text
from app.main import app
from app.db import Base, get_db, engine
from tests.db import TestingSessionLocal, init_test_db

TEST_DB_PATH = "./test.db"

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    # Optional: start clean every test run
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)

    init_test_db()


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def override_get_db(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    yield
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def clean_db(db_session):
    yield
    for table in reversed(Base.metadata.sorted_tables):
        db_session.execute(text(f"DELETE FROM {table.name}"))
    db_session.commit()