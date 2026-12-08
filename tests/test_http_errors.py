import pytest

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


async def test_error_page_survives_unavailable_identity_database(
    client, unavailable_database
):
    response = await client.get("/missing-page")

    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert "Browse Exercises" in response.text
    assert 'href="/auth/login"' in response.text


@pytest.mark.parametrize(
    "provider_kind", ["sync", "async", "sync_generator", "async_generator"]
)
async def test_error_page_uses_database_override(
    app, client, user, db_session, provider_kind
):
    lifecycle = []

    def sync_provider():
        lifecycle.append("returned")
        return db_session

    async def async_provider():
        return sync_provider()

    def sync_generator():
        try:
            lifecycle.append("entered")
            yield db_session
        finally:
            lifecycle.append("exited")

    async def async_generator():
        try:
            lifecycle.append("entered")
            yield db_session
        finally:
            lifecycle.append("exited")

    providers = {
        "sync": sync_provider,
        "async": async_provider,
        "sync_generator": sync_generator,
        "async_generator": async_generator,
    }
    app.dependency_overrides[get_db] = providers[provider_kind]

    response = await client.get("/missing-page")

    assert response.status_code == 404
    assert user.name in response.text
    assert lifecycle == (
        ["entered", "exited"] if provider_kind.endswith("generator") else ["returned"]
    )


async def test_method_not_allowed_page_preserves_allow_header(anonymous_client):
    response = await anonymous_client.post("/healthz")

    assert response.status_code == 405
    assert "<title>405 — ChanFlex</title>" in response.text
    assert response.headers["allow"] == "GET"
