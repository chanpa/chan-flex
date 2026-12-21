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
        assert f'value="{goal}" selected' in compact_html(page.text)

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
