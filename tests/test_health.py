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
        "/discover/exercises",
        "/discover/exercises/{exercise_id}",
        "/discover/programs",
        "/discover/programs/{listing_id}",
    ):
        assert "text/html" in paths[path]["get"]["responses"]["200"]["content"]
    search = paths["/exercises/search"]["get"]
    assert "application/json" in search["responses"]["200"]["content"]
    assert "post" in paths["/discover/programs/{listing_id}/follow"]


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


async def test_collection_routes_and_legacy_links(client):
    for path in ("/programs", "/workouts", "/exercises", "/exercises/mine"):
        page = await client.get(path)
        assert page.status_code == 200
        assert 'aria-label="Library destinations"' in page.text
        assert 'href="/exercises"' in page.text
        assert 'href="/discover/programs"' in page.text
    for path in (
        "/discover/programs",
        "/discover/workouts",
        "/discover/exercises",
        "/programs/discover",
        "/workouts/discover",
    ):
        page = await client.get(path)
        assert page.status_code == 200
        assert 'aria-label="Discover destinations"' in page.text
        for collection in ("programs", "workouts", "exercises"):
            assert f'href="/discover/{collection}"' in page.text


async def test_archive_links_preserve_filters_and_use_collection_paths(client):
    for resource in ("programs", "workouts", "exercises"):
        path = f"/{resource}/archived"
        old = await client.get(f"/{resource}?archived=true&offset=2&limit=1")
        assert old.status_code == 308
        assert old.headers["location"] == path + "?offset=2&limit=1"
        page = await client.get(path)
        assert page.status_code == 200
        assert f'href="{path}"' in page.text
        assert "archived=true" not in page.text


async def test_gallery_is_local_only(anonymous_client):
    for path in ("/gallery", "/docs/gallery/picker-row.html", "/static/gallery.html"):
        response = await anonymous_client.get(path)
        assert response.status_code == 404, path
        assert "Sample circuit" not in response.text
