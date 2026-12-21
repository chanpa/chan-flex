import sqlite3

from app.db.models import User
from tests.html_helpers import compact_html
from tests.sqlite_migrations import upgrade


async def test_private_weight_step(client, anonymous_client, login_as, db_session):
    other = User(google_id="step-other", email="step-other@example.test")
    db_session.add(other)
    await db_session.commit()
    login_as(anonymous_client, other.id)

    async def selected(account, grams):
        page = await account.get("/settings")
        saved_form = (
            compact_html(page.text)
            .split('action="/settings/weight-step"', 1)[1]
            .split("</form>", 1)[0]
        )
        assert f'value="{grams}" selected' in saved_form

    await selected(client, 2500)
    saved = await client.post("/settings/weight-step", data={"grams": "1250"})
    assert saved.status_code == 303
    await selected(client, 1250)
    invalid = await client.post("/settings/weight-step", data={"grams": "1251"})
    assert invalid.status_code == 422
    await selected(client, 1250)
    await selected(anonymous_client, 2500)


def test_weight_step_upgrade_preserves_old_writes(tmp_path):
    database = tmp_path / "weights.db"
    upgrade(database, "20261224_catalog_enums")
    insert = "INSERT INTO users (id, google_id, email) VALUES (?, ?, ?)"
    with sqlite3.connect(database) as db:
        db.execute(insert, ("1", "one", "one@example.test"))
    upgrade(database, "20261225_weight_step")
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT weight_step_grams FROM users").fetchone() == (2500,)
        db.execute("UPDATE users SET weight_step_grams = 250")
        db.execute(insert, ("2", "two", "two@example.test"))
    upgrade(database, "head")
    with sqlite3.connect(database) as db:
        assert db.execute(
            "SELECT weight_step_grams FROM users ORDER BY id"
        ).fetchall() == [(250,), (2500,)]
