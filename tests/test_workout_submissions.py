from urllib.parse import urlencode

import pytest

from app.db.models import User


@pytest.fixture
def db_session(file_db_session):
    return file_db_session


@pytest.mark.parametrize("edit", ["create", "prescribe"])
async def test_archive_commits_while_workout_submission_is_arriving(
    client, request_database, workout_with_exercise, edit
):
    program = f"/programs/{workout_with_exercise['program'].id}"
    workout = f"{program}/workouts/{workout_with_exercise['workout'].id}"
    if edit == "create":
        url = f"{program}/workouts"
        target = program
        data = {"name": "Late submission"}
    else:
        url = f"{workout}/exercises"
        target = workout
        data = {
            "exercise_id": workout_with_exercise["exercise"].id,
            "sets": "3",
            "reps": "7",
            "notes": "Late submission",
        }

    async def delayed_body():
        body = urlencode(data).encode()
        yield body[:4]
        assert (await client.post(f"{target}/archive")).status_code == 303
        yield body[4:]

    response = await client.post(
        url,
        content=delayed_body(),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 409
    assert (await client.post(f"{target}/restore")).status_code == 303
    restored = await client.get(target)
    assert restored.status_code == 200
    assert "Late submission" not in restored.text


@pytest.mark.parametrize("edit", ["create", "prescribe"])
@pytest.mark.parametrize("access", ["foreign", "archived", "editable"])
async def test_only_editable_plans_report_workout_submission_errors(
    client, request_database, db_session, workout_with_exercise, login_as, edit, access
):
    program = f"/programs/{workout_with_exercise['program'].id}"
    workout = f"{program}/workouts/{workout_with_exercise['workout'].id}"
    if edit == "create":
        url = f"{program}/workouts"
        target = program
        data = {"name": " ", "notes": "Private draft"}
        feedback = "Name is required"
    else:
        url = f"{workout}/exercises"
        target = workout
        data = {
            "exercise_id": workout_with_exercise["exercise"].id,
            "edit_id": workout_with_exercise["workout_exercise"].id,
            "sets": "oops",
            "reps": "7",
            "notes": "Private draft",
        }
        feedback = "Sets, reps, and rest time must be valid numbers"

    if access == "foreign":
        visitor = User(google_id="visitor", email="visitor@example.test")
        db_session.add(visitor)
        await db_session.commit()
        login_as(client, visitor.id)
    elif access == "archived":
        assert (await client.post(f"{target}/archive")).status_code == 303

    invalid = await client.post(url, data=data)
    malformed = await client.post(
        url, content=b"broken", headers={"Content-Type": "multipart/form-data"}
    )
    broken_part = await client.post(
        url,
        content=b"broken",
        headers={"Content-Type": "multipart/form-data; boundary=abc"},
    )
    if access == "editable":
        assert invalid.status_code == 422
        assert feedback in invalid.text
        assert "Private draft" in invalid.text
        if edit == "prescribe":
            assert "oops" in invalid.text
        assert malformed.status_code == 400
        assert broken_part.status_code == 422
        assert "Private draft" not in (await client.get(target)).text
    else:
        for response in (invalid, malformed, broken_part):
            assert response.status_code == (404 if access == "foreign" else 409)
            assert feedback not in response.text
            assert "Private draft" not in response.text
