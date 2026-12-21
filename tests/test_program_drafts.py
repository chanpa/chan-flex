import json
from uuid import uuid4

import pytest


async def test_nested_draft_atomic_retry(client, user):
    rows = [
        {"name": "Lift A", "role": "regular", "days": ["Monday"]},
        {"name": "Mobility", "role": "supplementary", "every": "3"},
    ]
    data = {
        "name": "My block",
        "draft_id": str(uuid4()),
        "cover": "4",
        "progression": "Add one rep",
        "rest_days": "2",
        "placements": json.dumps(rows),
    }
    for invalid in [
        {"cover": "../x"},
        {"placements": json.dumps([*rows, {"name": " "}])},
    ]:
        assert (await client.post("/programs", data=data | invalid)).status_code == 422
        assert "My block" not in (await client.get("/programs")).text
    saved = (await client.post("/programs", data=data)).headers["location"]
    assert (await client.post("/programs", data=data)).headers["location"] == saved
    page = (await client.get(saved)).text
    for value in ("Lift A", "Mobility", "Add one rep", "var(--cover-4)"):
        assert value in page


async def test_program_rejects_missing_sources(client):
    for source in (
        {"library_id": "missing"},
        {"listing_id": "missing"},
        {"index": "0"},
    ):
        result = await client.post(
            "/programs",
            data={
                "name": "Never saved",
                "placements": json.dumps([{"name": "Forged", **source}]),
            },
        )
        assert result.status_code == 422


def test_program_cover_old_writer(tmp_path):
    import sqlite3
    from tests.sqlite_migrations import upgrade

    database = tmp_path / "covers.db"
    upgrade(database, "20261227_workout_cover")
    insert = "INSERT INTO programs (id,user_id,name,created_at,updated_at) VALUES (?, '1','Lift',CURRENT_TIMESTAMP,CURRENT_TIMESTAMP)"
    with sqlite3.connect(database) as db:
        db.execute(
            "INSERT INTO users (id,google_id,email) VALUES ('1','old','old@test')"
        )
        db.execute(insert, ("a",))
    upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT cover,template_origin FROM programs").fetchone() == (
            None,
            None,
        )
        db.execute("UPDATE programs SET cover=5")
        db.execute(insert, ("b",))
    upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT cover FROM programs ORDER BY id").fetchall() == [
            (5,),
            (None,),
        ]


@pytest.mark.parametrize("collection", ["/programs", "/workouts"])
async def test_back_restored_draft_accepts_changes_once(client, collection):
    form = {"name": "First plan", "draft_id": str(uuid4())}
    original = (await client.post(collection, data=form)).headers["location"]
    form["name"] = "Second plan"
    changed = (await client.post(collection, data=form)).headers["location"]
    assert changed != original
    assert (await client.post(collection, data=form)).headers["location"] == changed
    assert "First plan" in (await client.get(original)).text
    assert "Second plan" in (await client.get(changed)).text


@pytest.mark.parametrize("kind", ["programs", "workouts"])
async def test_personal_template_revision(client, kind, login_as, db_session):
    from app.db.models import User

    url = f"/{kind}"
    original = (await client.post(url, data={"name": "Original"})).headers["location"]
    key = "library-" + original.split("/")[-1]
    preview = await client.get(f"{url}/templates/{key}")
    assert preview.status_code == 200
    assert "Original" in preview.text
    data = (
        {"program_template": key, "program_revision": "stale"}
        if kind == "programs"
        else {"template_id": key, "template_revision": "stale"}
    )
    failed = await client.post(url, data={"name": "Changed", **data})
    assert failed.status_code in {409, 422}
    assert "Changed" not in (await client.get(url)).text
    other = User(google_id="another-user", email="another@example.test", name="Other")
    db_session.add(other)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, other.id)
    assert (await client.get(f"{url}/templates/{key}")).status_code == 404
    assert "Original" not in (await client.get(f"{url}/new")).text
