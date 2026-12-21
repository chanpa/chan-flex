import sqlite3

from app.db.models import User
from tests.html_helpers import compact_html
from tests.sqlite_migrations import upgrade


async def test_private_hold_preferences(client, anonymous_client, login_as, db_session):
    other = User(google_id="timer-other", email="timer-other@example.test")
    db_session.add(other)
    await db_session.commit()
    login_as(anonymous_client, other.id)

    async def selected(account, seconds, cues):
        html = compact_html((await account.get("/settings")).text)
        preferences = html.split('action="/settings/hold"', 1)[1].split("</form>", 1)[0]
        assert f'value="{seconds}" selected' in preferences
        assert ("checked" in preferences) == cues

    await selected(client, 3, False)
    saved = await client.post("/settings/hold", data={"seconds": "10", "cues": "on"})
    assert saved.status_code == 303
    for invalid in [{"seconds": "1"}, {"seconds": "0", "cues": "yes"}]:
        response = await client.post("/settings/hold", data=invalid)
        assert response.status_code == 422
        await selected(client, 10, True)
    await selected(anonymous_client, 3, False)
    await client.post("/settings/hold", data={"seconds": "0"})
    await selected(client, 0, False)


def test_hold_preferences_upgrade_preserves_old_writes(tmp_path):
    database = tmp_path / "holds.db"
    upgrade(database, "20261228_program_cover")
    insert = "INSERT INTO users (id, google_id, email) VALUES (?, ?, ?)"
    with sqlite3.connect(database) as db:
        db.execute(insert, ("1", "one", "one@example.test"))
    upgrade(database, "head")
    query = "SELECT hold_preparation, timer_cues FROM users ORDER BY id"
    with sqlite3.connect(database) as db:
        assert db.execute(query).fetchall() == [(3, 0)]
        db.execute("UPDATE users SET hold_preparation = 5, timer_cues = 1")
        db.execute(insert, ("2", "two", "two@example.test"))
    upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute(query).fetchall() == [(5, 1), (3, 0)]
