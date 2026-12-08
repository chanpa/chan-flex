from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.dependencies import get_db


async def test_factory_app_reports_healthy_database(anonymous_client):
    response = await anonymous_client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    schema = await anonymous_client.get("/openapi.json")
    assert "/healthz" not in schema.json()["paths"]


async def test_factory_app_reports_unavailable_database(app, tmp_path):
    missing_database = tmp_path / "missing" / "health.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{missing_database}")
    sessions = async_sessionmaker(engine)

    async def override_db():
        async with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app, raise_app_exceptions=False),
            base_url="http://testserver",
        ) as client:
            response = await client.get("/healthz")
    finally:
        await engine.dispose()

    assert response.status_code == 500
