from tests.html_helpers import compact_html
from datetime import datetime

import pytest

from app.db.models import User, WorkoutSession


async def test_person_can_save_valid_timezone_and_invalid_value_keeps_previous(
    client, db_session, user
):
    user_id = user.id
    settings = await client.get("/settings")
    assert settings.status_code == 200
    assert "Europe/Helsinki" in settings.text

    saved = await client.post(
        "/settings/timezone", data={"timezone": "America/Los_Angeles"}
    )
    assert saved.status_code == 303
    assert saved.headers["location"] == "/settings"

    db_session.expire_all()
    stored = await db_session.get(User, user_id)
    assert stored.timezone == "America/Los_Angeles"
    reloaded = await client.get("/settings")
    assert reloaded.status_code == 200
    assert "America/Los_Angeles" in reloaded.text

    invalid = await client.post("/settings/timezone", data={"timezone": "Not/A_Zone"})
    assert invalid.status_code == 422
    assert 'value="America/Los_Angeles" selected' in compact_html(invalid.text)
    assert "Not/A_Zone" not in invalid.text
    assert 'aria-invalid="true"' in invalid.text
    assert 'aria-describedby="timezone-help timezone-error"' in invalid.text
    assert 'id="timezone-error"' in invalid.text

    db_session.expire_all()
    stored = await db_session.get(User, user_id)
    assert stored.timezone == "America/Los_Angeles"


async def test_timezone_preferences_are_private(
    client, anonymous_client, login_as, db_session, user
):
    user_id = user.id
    other_user = User(google_id="timezone-other", email="timezone-other@example.test")
    db_session.add(other_user)
    await db_session.commit()
    other_user_id = other_user.id
    login_as(anonymous_client, other_user_id)

    changed = await anonymous_client.post(
        "/settings/timezone", data={"timezone": "Asia/Tokyo"}
    )

    assert changed.status_code == 303
    db_session.expire_all()
    owner = await db_session.get(User, user_id)
    other = await db_session.get(User, other_user_id)
    assert owner.timezone == "Europe/Helsinki"
    assert other.timezone == "Asia/Tokyo"


@pytest.mark.parametrize(
    ("finished_at", "expected"),
    [
        (datetime(2026, 3, 8, 7, 30), "Sat 7 Mar"),
        (datetime(2026, 3, 8, 8, 30), "Sun 8 Mar"),
    ],
)
async def test_finished_session_dates_use_personal_timezone(
    client, db_session, user, workout_with_exercise, finished_at, expected
):
    user.timezone = "America/Los_Angeles"
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout_with_exercise["workout"].id,
        started_at=datetime(2026, 3, 8, 7),
        finished_at=finished_at,
    )
    db_session.add(session)
    await db_session.commit()

    history = await client.get("/sessions")
    detail = await client.get(f"/sessions/{session.id}")

    assert history.status_code == 200
    assert expected in history.text
    assert detail.status_code == 200
    detail_date = "Sat, 7 Mar 2026" if expected.startswith("Sat") else "Sun, 8 Mar 2026"
    assert detail_date in detail.text
    stored_session = await db_session.get(WorkoutSession, session.id)
    assert stored_session.finished_at == finished_at
