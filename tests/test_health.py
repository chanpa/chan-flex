from httpx import ASGITransport, AsyncClient


async def test_factory_app_reports_healthy_database(anonymous_client):
    response = await anonymous_client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    schema = await anonymous_client.get("/openapi.json")
    assert "/healthz" not in schema.json()["paths"]


async def test_factory_app_reports_unavailable_database(app, unavailable_database):
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://testserver",
    ) as client:
        response = await client.get("/healthz")

    assert response.status_code == 500
