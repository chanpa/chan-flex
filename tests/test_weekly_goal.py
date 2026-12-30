import sqlite3

from app.db.models import User
from tests.html_helpers import compact_html
from tests.sqlite_migrations import upgrade


async def test_private_weekly_goal(client, anonymous_client, login_as, db_session):
    other = User(google_id="goal-other", email="goal-other@example.test")
    db_session.add(other)
    await db_session.commit()
    login_as(anonymous_client, other.id)

    async def selected(account, goal):
        page = await account.get("/settings")
        saved_form = (
            compact_html(page.text)
            .split('action="/settings/weekly-goal"', 1)[1]
            .split("</form>", 1)[0]
        )
        assert f'value="{goal}" selected' in saved_form

    await selected(client, 4)
    saved = await client.post("/settings/weekly-goal", data={"goal": "7"})
    assert saved.status_code == 303
    await selected(client, 7)
    for value in ("0", "8", "1.5", ""):
        invalid = await client.post("/settings/weekly-goal", data={"goal": value})
        assert invalid.status_code == 422
        assert "Choose a weekly goal" in invalid.text
    await selected(client, 7)
    await selected(anonymous_client, 4)


def test_weekly_goal_upgrade_preserves_old_writes(tmp_path):
    database = tmp_path / "goal.db"
    upgrade(database, "20261225_weight_step")
    insert = "INSERT INTO users (id, google_id, email) VALUES (?, ?, ?)"
    with sqlite3.connect(database) as db:
        db.execute(insert, ("1", "one", "one@example.test"))
    upgrade(database, "20261226_weekly_goal")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT weekly_goal FROM users").fetchone() == (4,)
        db.execute("UPDATE users SET weekly_goal = 1")
        db.execute(insert, ("2", "two", "two@example.test"))
    upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT weekly_goal FROM users ORDER BY id").fetchall() == [
            (1,),
            (4,),
        ]


async def test_training_preferences_are_atomic(client):
    await client.post("/settings/timezone", data={"timezone": "Asia/Tokyo"})
    valid = {"goal": "6", "grams": "1250", "seconds": "10", "cues": "on"}
    saved = await client.post("/settings/preferences", data=valid)
    assert saved.status_code == 200
    assert saved.json() == {
        "detail": "Preferences updated",
        "goal": 6,
        "grams": 1250,
        "seconds": 10,
        "cues": True,
    }
    for field in valid:
        invalid = {"goal": "5", "grams": "500", "seconds": "5"}
        invalid[field] = "invalid"
        response = await client.post("/settings/preferences", data=invalid)
        assert response.status_code == 422
        assert response.json()["detail"]
        page = await client.get("/settings")
        settings = compact_html(page.text.split("<main", 1)[1])
        for value in ("Asia/Tokyo", 6, 1250, 10):
            assert f'value="{value}" selected' in settings
        assert 'name="cues" checked' in settings
