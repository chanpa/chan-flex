from httpx import ASGITransport, AsyncClient


async def test_factory_app_reports_healthy_database(anonymous_client):
    response = await anonymous_client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    schema = await anonymous_client.get("/openapi.json")
    assert "/healthz" not in schema.json()["paths"]


async def test_openapi_exposes_exercise_and_program_catalog_routes(anonymous_client):
    response = await anonymous_client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    for path in (
        "/exercises",
        "/exercises/{exercise_id}",
        "/programs/discover",
        "/programs/discover/{listing_id}",
    ):
        assert "text/html" in paths[path]["get"]["responses"]["200"]["content"]
    search = paths["/exercises/search"]["get"]
    assert "application/json" in search["responses"]["200"]["content"]
    assert "post" in paths["/programs/discover/{listing_id}/follow"]


async def test_openapi_workout_paths_require_program_only_in_programs(anonymous_client):
    paths = (await anonymous_client.get("/openapi.json")).json()["paths"]
    for path in (
        "/workouts/new",
        "/workouts/{workout_id}",
        "/workouts/{workout_id}/exercises",
    ):
        for method, operation in paths[path].items():
            assert all(
                p["name"] != "program_id" for p in operation.get("parameters", [])
            )
            placed = paths["/programs/{program_id}" + path][method]
            assert any(
                p["name"] == "program_id" and p["in"] == "path" and p["required"]
                for p in placed.get("parameters", [])
            )


async def test_factory_app_reports_unavailable_database(app, unavailable_database):
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://testserver",
    ) as client:
        response = await client.get("/healthz")

    assert response.status_code == 500
