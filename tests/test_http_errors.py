from contextlib import asynccontextmanager


def track_session_release(app):
    sessions = app.state.sessions
    released = []

    @asynccontextmanager
    async def tracked_session():
        session = sessions()
        try:
            async with session:
                yield session
        finally:
            released.append(session)

    app.state.sessions = tracked_session
    return released


async def test_anonymous_visitor_sees_not_found_page(app, anonymous_client):
    released_sessions = track_session_release(app)
    response = await anonymous_client.get("/missing-page")

    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert not released_sessions
    assert "Not Found" in response.text
    assert "Browse Exercises" in response.text
    assert 'href="/auth/login"' in response.text


async def test_signed_in_person_sees_navigation_on_not_found_page(app, client, user):
    released_sessions = track_session_release(app)
    response = await client.get("/missing-page")

    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert released_sessions
    assert user.name in response.text
    assert 'action="/auth/logout"' in response.text


async def test_error_page_survives_unavailable_identity_database(
    app, client, unavailable_database
):
    released_sessions = track_session_release(app)
    response = await client.get("/missing-page")

    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert "Browse Exercises" in response.text
    assert 'href="/auth/login"' in response.text
    assert released_sessions


async def test_method_not_allowed_page_preserves_allow_header(
    client, unavailable_database
):
    response = await client.post("/healthz")

    assert response.status_code == 405
    assert "<title>405 — ChanFlex</title>" in response.text
    assert response.headers["allow"] == "GET"
