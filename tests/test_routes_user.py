import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.auth import jwt
from app.db import users
from uuid import uuid4


@pytest.mark.asyncio
async def test_me(db_session):
    u = users.create_user(db_session, email="johan@chanpalizer.com")
    token = jwt.create_access_token(u.id)
    cookies = {"access_token": token}
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test", cookies=cookies
    ) as client:
        response = await client.get("/users/me")
    
    assert response.status_code == 200
    assert response.json() == {"email": "johan@chanpalizer.com"}


@pytest.mark.asyncio
async def test_me_no_token(db_session):
    u = users.create_user(db_session, email="johan@chanpalizer.com")
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/users/me")
    
    assert response.status_code == 401
    assert response.json() == {"detail": "Missing access token"}


@pytest.mark.asyncio
async def test_me_no_user(db_session):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/users/me")
    
    assert response.status_code == 401
    assert response.json() == {"detail": "Missing access token"}