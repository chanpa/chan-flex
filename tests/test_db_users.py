import pytest
from uuid import uuid4
from app.db import users



def test_create_user(db_session):
    u1 = users.create_user(db_session, email="johan@chanpalizer.com")
    queried_user = users.get_user(u1.id, db_session)
    assert queried_user.email == "johan@chanpalizer.com"


def test_create_user_email_exists(db_session):
    users.create_user(db_session, email="johan@chanpalizer.com")
    with pytest.raises(Exception) as exc_info:
        users.create_user(db_session, email="johan@chanpalizer.com")

    assert exc_info.value.message == "User with email johan@chanpalizer.com already exists"


def test_get_user_doesnt_exist(db_session):
    queried_user = users.get_user(uuid4(), db_session)
    assert queried_user == None