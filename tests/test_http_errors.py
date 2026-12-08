from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.dependencies import get_db


async def test_anonymous_visitor_sees_not_found_page(anonymous_client):
    response = await anonymous_client.get("/missing-page")

    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert "Not Found" in response.text
    assert "Browse Exercises" in response.text
    assert 'href="/auth/login"' in response.text


async def test_signed_in_person_sees_navigation_on_not_found_page(client, user):
    response = await client.get("/missing-page")

    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert user.name in response.text
    assert 'action="/auth/logout"' in response.text


async def test_error_page_survives_unavailable_identity_database(app, client, tmp_path):
    missing_database = tmp_path / "missing" / "identity.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{missing_database}")
    sessions = async_sessionmaker(engine)

    async def override_db():
        async with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        response = await client.get("/missing-page")
    finally:
        await engine.dispose()

    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert "Browse Exercises" in response.text
    assert 'href="/auth/login"' in response.text
