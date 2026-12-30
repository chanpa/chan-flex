import asyncio
import json
import re
from contextlib import AsyncExitStack
from html import escape, unescape

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.application import create_app
from app.db.base import Base
from app.db.models import Exercise, User
from app.dependencies import get_db


def exercise_form():
    return {
        "name": "  Incline Dumbbell Press  ",
        "category": "hypertrophy",
        "equipment": "dumbbell",
        "description": "Use a low incline",
        "instructions": "Lower slowly",
        "video_url": "https://example.test/press",
        "muscles[0][muscle]": "chest",
        "muscles[0][role]": "primary",
        "muscles[1][muscle]": "triceps",
        "muscles[1][role]": "secondary",
    }


def assert_name_conflict(response):
    assert response.status_code == 409
    assert "Incline Dumbbell Press&#39; already exists" in response.text
    for value in ("  Incline Dumbbell Press  ", "https://example.test/press"):
        assert f'value="{value}"' in response.text
    for index, muscle, role in [(0, "chest", "primary"), (1, "triceps", "secondary")]:
        for key, value in (("muscle", muscle), ("role", role)):
            assert re.search(
                rf'name="muscles\[{index}\]\[{key}\]"\s+value="{value}"', response.text
            )
    for value in ("hypertrophy", "dumbbell"):
        assert re.search(rf'value="{value}"\s+selected\b', response.text)
    assert "Use a low incline</textarea" in response.text
    assert "Lower slowly</textarea" in response.text


@pytest.mark.asyncio
async def test_duplicate_exercise_keeps_entered_form_values(client):
    form = exercise_form()
    created = await client.post("/exercises", data=form)
    assert created.status_code == 303

    duplicate = await client.post("/exercises", data=form)
    assert_name_conflict(duplicate)


def cardio_form(**overrides):
    form = {
        "name": "Custom Rowing Machine",
        "exercise_type": "cardio",
        "activity_type": "other",
        "equipment": "machine",
        "description": "A rower with an unfamiliar console.",
        "instructions": "Set the damper\nRow steadily",
        "video_url": "https://example.test/rower",
        "measurements": ["distance", "power", "heart_rate"],
    }
    form.update(overrides)
    return form


async def find_exercises(client, name):
    response = await client.get("/exercises/search", params={"q": name})
    assert response.status_code == 200
    return response.json()


@pytest.mark.asyncio
async def test_cardio_exercise_requires_name_and_activity_type(client):
    response = await client.post(
        "/exercises",
        data={"name": "", "exercise_type": "cardio", "activity_type": ""},
    )

    assert response.status_code == 422
    for field in ("name", "activity_type"):
        assert re.search(
            rf'id="{field}"[^>]+aria-invalid="true"[^>]+aria-describedby="{field}-error"',
            response.text,
        )
        assert re.search(rf'id="{field}-error"[^>]+role="alert"', response.text)
    assert "Name is required" in response.text
    assert "Select an activity type" in response.text
    assert re.search(r'value="cardio"\s+checked', response.text)
    assert await find_exercises(client, "") == []


@pytest.mark.asyncio
async def test_cardio_exercise_rejects_unknown_activity_type(client):
    response = await client.post(
        "/exercises",
        data={"name": "Moon Walk", "exercise_type": "cardio", "activity_type": "moon"},
    )

    assert response.status_code == 422
    assert "Select a valid activity type" in response.text
    assert await find_exercises(client, "Moon Walk") == []


@pytest.mark.asyncio
async def test_other_cardio_persists_selected_measurements(client):
    response = await client.post(
        "/exercises", data=cardio_form(), follow_redirects=False
    )

    assert response.status_code == 303
    [exercise] = await find_exercises(client, "Custom Rowing Machine")
    assert exercise["exercise_type"] == "cardio"
    assert exercise["activity_type"] == "other"
    assert exercise["category"] is None
    assert exercise["equipment"] == "machine"
    detail = await client.get(f"/exercises/{exercise['id']}")
    assert detail.status_code == 200
    assert "Duration (hh:mm:ss)" in detail.text
    assert "Distance (km)" in detail.text
    assert "Average power (W)" in detail.text
    assert "Average heart rate (bpm)" in detail.text
    assert "Calories (kcal)" not in detail.text


@pytest.mark.asyncio
async def test_standard_cardio_derives_measurements_without_equipment(client):
    response = await client.post(
        "/exercises",
        data={
            "name": "Custom Treadmill Walk",
            "exercise_type": "cardio",
            "activity_type": "treadmill",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303
    [exercise] = await find_exercises(client, "Custom Treadmill Walk")
    assert exercise["activity_type"] == "treadmill"
    assert exercise["equipment"] is None
    detail = await client.get(f"/exercises/{exercise['id']}")
    assert detail.status_code == 200
    assert "Distance (km)" in detail.text
    assert "Incline (%)" in detail.text
    assert "Floors climbed" not in detail.text


@pytest.mark.asyncio
async def test_swimming_search_and_detail_use_metres(client):
    response = await client.post(
        "/exercises",
        data={
            "name": "Pool intervals",
            "exercise_type": "cardio",
            "activity_type": "swimming",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    [exercise] = await find_exercises(client, "Pool intervals")
    assert exercise["distance_unit"] == "m"
    detail = await client.get(f"/exercises/{exercise['id']}")
    assert detail.status_code == 200
    assert "Distance (m)" in detail.text
    assert "Distance (km)" not in detail.text


@pytest.mark.asyncio
async def test_cardio_rejects_unknown_duplicate_and_unsupported_measurements(client):
    unknown = await client.post(
        "/exercises",
        data=cardio_form(name="Teleport Walk", measurements=["teleport"]),
    )
    assert unknown.status_code == 422
    assert "Select valid measurements" in unknown.text
    assert await find_exercises(client, "Teleport Walk") == []

    duplicate = await client.post(
        "/exercises",
        data=cardio_form(name="Double Distance", measurements=["distance", "distance"]),
    )
    assert duplicate.status_code == 422
    assert "Select each measurement once" in duplicate.text
    assert await find_exercises(client, "Double Distance") == []

    unsupported = await client.post(
        "/exercises",
        data={
            "name": "Walking Floors",
            "exercise_type": "cardio",
            "activity_type": "walking",
            "measurements": ["floors"],
        },
    )
    assert unsupported.status_code == 422
    assert "not supported by this activity type" in unsupported.text
    assert await find_exercises(client, "Walking Floors") == []


@pytest.mark.asyncio
async def test_duplicate_cardio_keeps_type_activity_measurements_and_details(client):
    created = await client.post("/exercises", data=cardio_form())
    assert created.status_code == 303

    duplicate = await client.post(
        "/exercises",
        data=cardio_form(description="A duplicate that must stay editable."),
    )

    assert duplicate.status_code == 409
    assert "Custom Rowing Machine&#39; already exists" in duplicate.text
    assert re.search(r'value="cardio"\s+checked', duplicate.text)
    assert re.search(r'value="other"\s+selected', duplicate.text)
    assert re.search(r'value="machine"\s+selected', duplicate.text)
    for measurement in ("distance", "power", "heart_rate"):
        assert re.search(rf'value="{measurement}"[^>]*\bchecked\b', duplicate.text)
    assert "A duplicate that must stay editable.</textarea" in duplicate.text
    assert "Set the damper\nRow steadily" in duplicate.text
    assert 'value="https://example.test/rower"' in duplicate.text


@pytest.mark.asyncio
async def test_strength_exercise_still_requires_category_equipment_and_primary_muscle(
    client,
):
    no_muscles = await client.post(
        "/exercises",
        data={
            "name": "No Muscles",
            "exercise_type": "strength",
            "category": "strength",
            "equipment": "barbell",
        },
    )
    assert no_muscles.status_code == 422
    assert "At least one muscle is required" in no_muscles.text
    assert await find_exercises(client, "No Muscles") == []

    secondary_only = await client.post(
        "/exercises",
        data={
            "name": "Secondary Only",
            "exercise_type": "strength",
            "category": "strength",
            "equipment": "barbell",
            "muscles[0][muscle]": "chest",
            "muscles[0][role]": "secondary",
        },
    )
    assert secondary_only.status_code == 422
    assert "At least one primary muscle is required" in secondary_only.text
    assert await find_exercises(client, "Secondary Only") == []

    missing_classification = await client.post(
        "/exercises",
        data={
            "name": "Unclassified Press",
            "exercise_type": "strength",
            "muscles[0][muscle]": "chest",
            "muscles[0][role]": "primary",
        },
    )
    assert missing_classification.status_code == 422
    assert missing_classification.text.count("Select a valid value") >= 2
    assert await find_exercises(client, "Unclassified Press") == []


@pytest.mark.asyncio
async def test_concurrent_exercise_submissions_create_one_personal_exercise(
    tmp_path, login_as
):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'catalog.db'}")
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    inserts = asyncio.Barrier(2)
    insert_connections = set()

    @event.listens_for(engine.sync_engine, "before_cursor_execute")
    def overlap_exercise_inserts(connection, cursor, statement, *args):
        if statement.startswith("INSERT INTO exercises "):
            dbapi_connection = connection.connection.dbapi_connection
            insert_connections.add(dbapi_connection)
            dbapi_connection.run_async(
                lambda _: asyncio.wait_for(inserts.wait(), timeout=5)
            )

    async def request_db():
        async with session_factory() as session:
            yield session
            await session.commit()

    app = create_app()
    app.dependency_overrides[get_db] = request_db
    user_ids = []
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with session_factory.begin() as session:
            users = [
                User(
                    google_id=f"catalog-{index}", email=f"catalog-{index}@example.test"
                )
                for index in range(2)
            ]
            session.add_all(users)
            await session.flush()
            user_ids = [user.id for user in users]

        async with AsyncExitStack() as stack:
            clients = [
                await stack.enter_async_context(
                    AsyncClient(
                        transport=ASGITransport(app=app, raise_app_exceptions=False),
                        base_url="http://testserver",
                    )
                )
                for _ in user_ids
            ]
            for client in clients:
                login_as(client, user_ids[0])

            responses = await asyncio.gather(
                *(client.post("/exercises", data=exercise_form()) for client in clients)
            )
            assert len(insert_connections) == 2
            assert sorted(response.status_code for response in responses) == [303, 409]
            loser = responses.index(next(r for r in responses if r.status_code == 409))
            assert_name_conflict(responses[loser])

            search = await clients[loser].get(
                "/exercises/search", params={"q": "dumbbell press"}
            )
            assert search.status_code == 200
            assert [exercise["name"] for exercise in search.json()] == [
                "Incline Dumbbell Press"
            ]
    finally:
        await engine.dispose()


async def test_creator_records_and_corrects_required_equipment(client):
    form = exercise_form()
    form["requirements"] = ["dumbbell", "bench"]
    assert (await client.post("/exercises", data=form)).status_code == 303
    (item,) = await find_exercises(client, "Incline")
    url = f"/exercises/{item['id']}"
    detail = await client.get(url)
    assert "Dumbbells, Adjustable bench" in detail.text
    assert re.search(r'value="bench"\s+checked', detail.text)
    saved = await client.post(url + "/equipment", data={})
    assert saved.status_code == 303
    assert "Requirements unknown" in (await client.get(url)).text


async def test_requirement_validation_preserves_confirmed_none(client):
    form = {
        **exercise_form(),
        "equipment": "bodyweight",
        "name": "Air squat",
        "requirements": "none",
    }
    assert (await client.post("/exercises", data=form)).status_code == 303
    (item,) = await find_exercises(client, "Air squat")
    url = f"/exercises/{item['id']}"
    for values in (["none", "rack"], ["bench", "bench"], ["bogus"]):
        response = await client.post(url + "/equipment", data={"requirements": values})
        assert response.status_code == 422
    assert re.search(r'value="none"\s+checked', (await client.get(url)).text)
    for values in (["none"], ["bench"], ["dumbbell", "bogus"]):
        response = await client.post(
            "/exercises", data={**exercise_form(), "requirements": values}
        )
        assert response.status_code == 422
        assert "Check required equipment" in response.text
        assert re.search(
            r'<details[^>]*id="required-equipment"[^>]*\bopen\b', response.text
        )


async def test_missing_plates_identifies_the_unchecked_item(client):
    form = {
        **exercise_form(),
        "name": "Custom press",
        "equipment": "barbell",
        "requirements": ["barbell", "rack", "bench"],
    }
    response = await client.post("/exercises", data=form)
    assert response.status_code == 422
    assert "Select Plates under Required equipment." in response.text
    for value in form["requirements"]:
        assert re.search(rf'value="{value}"\s+checked', response.text)
    form["requirements"].append("plates")
    assert (await client.post("/exercises", data=form)).status_code == 303


async def test_pull_up_requires_a_bar_even_when_lowercase(client):
    form = {**exercise_form(), "name": "pull-up", "equipment": "bodyweight"}
    response = await client.post("/exercises", data={**form, "requirements": "none"})
    assert response.status_code == 422
    assert "Check required equipment" in response.text

    form["requirements"] = "pull_up_bar"
    assert (await client.post("/exercises", data=form)).status_code == 303
    (item,) = await find_exercises(client, "pull-up")
    url = f"/exercises/{item['id']}"
    response = await client.post(url + "/equipment", data={"requirements": "none"})
    assert response.status_code == 422
    assert "Pull-up bar" in (await client.get(url)).text


@pytest.mark.parametrize("name", ["Dumbbell Step-Up", "Dumbbell   step-up"])
async def test_step_up_requires_a_step_even_with_a_bench(
    client, anonymous_client, login_as, db_session, name
):
    form = {
        **exercise_form(),
        "name": name,
        "requirements": ["dumbbell", "bench"],
    }
    assert (await client.post("/exercises", data=form)).status_code == 422
    form["requirements"] = ["dumbbell", "step"]
    assert (await client.post("/exercises", data=form)).status_code == 303
    (item,) = await find_exercises(client, "Step-Up")
    url = f"/exercises/{item['id']}/equipment"
    visitor = User(google_id="visitor", email="visitor@example.test")
    db_session.add(visitor)
    await db_session.commit()
    await db_session.refresh(visitor)
    login_as(anonymous_client, visitor.id)
    assert (await anonymous_client.post(url, data={})).status_code == 404
    assert (
        await client.post(url, data={"requirements": ["dumbbell", "bench"]})
    ).status_code == 422


@pytest.mark.parametrize(
    ("activity", "item"),
    [
        ("treadmill", "treadmill"),
        ("cycling", "bicycle"),
        ("stationary_cycling", "stationary_bike"),
        ("rowing", "rowing_machine"),
        ("swimming", "pool"),
        ("elliptical", "elliptical"),
        ("stair_climbing", "stair_climber"),
        ("jump_rope", "jump_rope"),
    ],
)
async def test_cardio_requirements_follow_activity_without_category(
    client, activity, item
):
    form = cardio_form(
        name="Custom intervals", activity_type=activity, equipment="", measurements=[]
    )
    for wrong in ("none", "leg_press"):
        response = await client.post("/exercises", data={**form, "requirements": wrong})
        assert response.status_code == 422
        assert "Check required equipment" in response.text

    assert (await client.post("/exercises", data=form)).status_code == 303
    (exercise,) = await find_exercises(client, "Custom intervals")
    url = f"/exercises/{exercise['id']}"
    assert "Requirements unknown" in (await client.get(url)).text
    for wrong in ("none", "leg_press"):
        response = await client.post(url + "/equipment", data={"requirements": wrong})
        assert response.status_code == 422
    saved = await client.post(url + "/equipment", data={"requirements": item})
    assert saved.status_code == 303
    assert re.search(rf'value="{item}"\s+checked', (await client.get(url)).text)


async def test_equipment_correction_keeps_exercise_filters(client):
    await client.post("/exercises", data=exercise_form())
    (item,) = await find_exercises(client, "Incline")
    url = f"/exercises/{item['id']}"
    filters = "?search=Incline&type=strength&limit=1"
    action = f"{url}/equipment{filters}"
    detail = await client.get(url + filters)
    assert f'action="{escape(action)}"' in detail.text

    invalid = await client.post(action, data={"requirements": "bogus"})
    assert invalid.status_code == 422
    assert f'action="{escape(action)}"' in invalid.text
    return_link = f'href="/exercises{escape(filters)}#item-{item["id"]}"'
    assert return_link in invalid.text

    saved = await client.post(
        action, data={"requirements": ["dumbbell", "bench"]}, follow_redirects=True
    )
    assert saved.url.path == url
    assert return_link in saved.text


async def test_new_exercise_keeps_catalog_filters(client):
    filters = "?search=Incline&type=strength&limit=1"
    action = "/exercises" + filters
    new = await client.get("/exercises/new" + filters)
    assert "Private to you" in new.text
    assert f'action="{escape(action)}"' in new.text
    invalid = await client.post(action, data={})
    assert invalid.status_code == 422
    assert "Private to you" in invalid.text
    assert f'action="{escape(action)}"' in invalid.text
    assert (
        'href="/exercises?search=Incline&amp;type=strength&amp;limit=1"' in invalid.text
    )
    saved = await client.post(action, data=exercise_form())
    assert saved.status_code == 303
    assert saved.headers["location"] == "/exercises" + filters


@pytest.mark.parametrize("creation", ["/exercises", "/exercises?picker=1"])
async def test_personal_exercises_are_isolated_by_owner(
    client, anonymous_client, login_as, db_session, workout_with_exercise, creation
):
    visitor = User(google_id="visitor", email="visitor@example.test")
    db_session.add(visitor)
    await db_session.commit()
    await db_session.refresh(visitor)
    login_as(anonymous_client, visitor.id)
    form = exercise_form()
    created = await client.post(creation, data=form)
    [mine] = await find_exercises(client, "Incline")
    if creation.endswith("picker=1"):
        assert created.status_code == 200
        data = re.search(r'data-selection="([^"]+)"', created.text)[1]
        selection = json.loads(unescape(data))
        assert selection["id"] == mine["id"]
        assert selection["private"] is True
        assert "author" not in selection
    assert await find_exercises(anonymous_client, "Incline") == []
    assert (
        "Incline Dumbbell Press" in (await client.get("/exercises?search=Incline")).text
    )
    assert (
        "Incline Dumbbell Press"
        not in (await anonymous_client.get("/exercises?search=Incline")).text
    )
    progress = f"/progress/exercises?exercise_id={mine['id']}"
    assert "Incline Dumbbell Press" in (await client.get(progress)).text
    assert "Incline Dumbbell Press" not in (await anonymous_client.get(progress)).text
    url = f"/exercises/{mine['id']}"
    assert (await anonymous_client.get(url)).status_code == 404
    for action in ("edit", "archive", "restore", "equipment"):
        assert (await anonymous_client.post(f"{url}/{action}")).status_code == 404
    assert (
        "Incline Dumbbell Press" not in (await client.get("/discover/exercises")).text
    )
    assert (await anonymous_client.post("/exercises", data=form)).status_code == 303
    [other] = await find_exercises(anonymous_client, "Incline")
    assert other["id"] != mine["id"]
    workout = workout_with_exercise["workout"]
    editor = f"/programs/{workout.program_id}/workouts/{workout.id}"
    assert (
        await client.post(editor + "/exercises", data={"exercise_id": other["id"]})
    ).status_code == 404
    assert (
        await client.get(editor, params={"new_exercise": other["id"]})
    ).status_code == 404
    assert_name_conflict(await anonymous_client.post("/exercises", data=form))


async def test_archived_exercise_filter_and_pagination(client):
    for name in ("Press A", "Press B", "Press C"):
        await client.post("/exercises", data={**exercise_form(), "name": name})
    for item in await find_exercises(client, "Press"):
        if item["name"] in ("Press A", "Press B"):
            await client.post(f"/exercises/{item['id']}/archive")
    mine = "/exercises"
    active = (await client.get(mine)).text
    assert "Press C" in active and "Press A" not in active
    page = (await client.get(mine + "/archived?search=Press&limit=1")).text
    assert "Press A" in page and "Press C" not in page
    assert 'id="filter-form"' not in page
    assert 'href="/exercises/archived"' in page
    assert 'href="/exercises/new"' in page
    next_page = re.search(r'href="(\?offset=1[^"]+)"', page).group(1)
    assert "archived=" not in next_page
    second = (await client.get(mine + "/archived" + unescape(next_page))).text
    assert "Press B" in second and "Press C" not in second


async def test_personal_corrections_and_archive_keep_trained_exercise(
    client, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    editor = f"/programs/{workout.program_id}/workouts/{workout.id}"
    await client.post("/exercises", data=exercise_form())
    [item] = await find_exercises(client, "Incline")
    url = f"/exercises/{item['id']}"
    prescription = {"exercise_id": item["id"], "sets": "1", "reps": "8"}
    assert (
        await client.post(editor + "/exercises", data=prescription)
    ).status_code == 303
    session = (await client.post(editor + "/start")).headers["location"]
    active = await client.get(session)
    set_url = re.findall(r'data-set-url="([^"]+)"', active.text)[-1]
    assert (
        await client.post(
            set_url + "/log", data={"weight_kg": "42", "reps_completed": "8"}
        )
    ).status_code == 200
    assert (await client.post(session + "/finish")).status_code == 303
    correction = {
        "description": "Corrected setup",
        "instructions": "Pause at bottom",
        "video_url": "https://example.test/updated",
    }
    assert (
        await client.post(
            url + "/edit",
            data={**correction, "name": "Other movement", "exercise_type": "cardio"},
        )
    ).status_code == 422
    assert (await client.post(url + "/edit", data=correction)).status_code == 303
    assert (await client.post(url + "/archive")).status_code == 303
    assert await find_exercises(client, "Incline") == []
    assert (
        await client.post(editor + "/exercises", data=prescription)
    ).status_code == 404
    archived_plan = await client.get(editor)
    assert "Incline Dumbbell Press" in archived_plan.text
    original, archived = re.findall(
        r'href="\?edit_id=([^#]+)#exercise-editor"', archived_plan.text
    )
    change = {**prescription, "notes": "Slow tempo", "reps": "6"}
    assert (
        await client.post(editor + "/exercises", data={**change, "edit_id": original})
    ).status_code == 404
    edited = await client.post(
        editor + "/exercises", data={**change, "edit_id": archived}
    )
    assert edited.status_code == 303
    updated = await client.get(editor + "?edit_id=" + archived)
    assert "Slow tempo" in updated.text
    assert re.search(r'name="reps"[^>]+value="6"', updated.text)
    detail = await client.get(url)
    assert all(value in detail.text for value in correction.values())
    assert "Restore" in detail.text
    progress = await client.get(
        f"/progress/exercises?exercise_id={item['id']}&range=all"
    )
    assert "Incline Dumbbell Press" in progress.text and "42" in progress.text
    assert "Incline Dumbbell Press" in (await client.get(session)).text
    assert_name_conflict(await client.post("/exercises", data=exercise_form()))
    assert (await client.post(url + "/restore")).status_code == 303
    assert (await find_exercises(client, "Incline")) == [item]


async def test_anchored_band_exercise_keeps_its_category_and_accessory(client):
    form = {
        **exercise_form(),
        "name": "Anchored press",
        "equipment": "resistance_band",
        "requirements": ["resistance_band", "band_anchor"],
    }
    assert (await client.post("/exercises", data=form)).status_code == 303
    results = await client.get("/exercises?equipment=resistance_band")
    assert "Anchored press" in results.text
    [item] = await find_exercises(client, "Anchored press")
    detail = await client.get(f"/exercises/{item['id']}")
    assert "Resistance band, Suitable band anchor" in detail.text


async def test_correct_equipment_and_requirements_together(client):
    await client.post("/exercises", data={**exercise_form(), "name": "High press"})
    [item] = await find_exercises(client, "High press")
    url = f"/exercises/{item['id']}"
    correction = {"equipment": "barbell", "requirements": ["barbell", "plates"]}
    saved = await client.post(url + "/equipment", data=correction)
    assert saved.status_code == 303
    assert (await find_exercises(client, "High press")) == [
        {**item, "equipment": "barbell"}
    ]
    detail = await client.get(url)
    assert "High press" in (await client.get("/exercises?equipment=barbell")).text
    assert "High press" not in (await client.get("/exercises?equipment=dumbbell")).text
    assert 'name="equipment"' in detail.text
    assert re.search(r'value="barbell"\s+selected', detail.text)
    invalid = await client.post(
        url + "/equipment", data={**correction, "equipment": "dumbbell"}
    )
    assert invalid.status_code == 422
    assert re.search(r'value="dumbbell"\s+selected', invalid.text)
    assert (await find_exercises(client, "High press"))[0]["equipment"] == "barbell"


async def test_leaving_inline_creation_discards_workout_but_keeps_filters(
    client, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    option = workout_with_exercise["workout_exercise"]
    filters = "?search=Incline&type=strength&limit=1"
    inline = f"{filters}&program_id={workout.program_id}&workout_id={workout.id}&alternative_to={option.id}"
    new = await client.get("/exercises/new" + inline)
    assert f'action="/exercises{escape(inline)}"' in new.text
    assert f'href="/exercises{escape(filters)}"' in new.text
    library = await client.get("/exercises" + filters)
    assert f'href="/exercises/new{escape(filters)}"' in library.text
    form = await client.get("/exercises/new" + filters)
    assert f'action="/exercises{escape(filters)}"' in form.text
    saved = await client.post("/exercises" + filters, data=exercise_form())
    assert saved.headers["location"] == "/exercises" + filters


@pytest.mark.parametrize(
    "original,attempt", [("bodyweight", "dumbbell"), ("dumbbell", "bodyweight")]
)
async def test_strength_load_change_requires_new_exercise(client, original, attempt):
    requirements = {"bodyweight": "none", "dumbbell": "dumbbell"}
    form = {
        **exercise_form(),
        "name": "High press",
        "equipment": original,
        "requirements": requirements[original],
    }
    assert (await client.post("/exercises", data=form)).status_code == 303
    [item] = await find_exercises(client, "High press")
    response = await client.post(
        f"/exercises/{item['id']}/equipment",
        data={"equipment": attempt, "requirements": requirements[attempt]},
    )
    assert response.status_code == 422
    assert "Create a new Exercise" in response.text
    assert await find_exercises(client, "High press") == [item]


async def test_picker_ranks_exact_private_name_before_substrings(client):
    for name in [*(f"A{i:02} Press" for i in range(10)), "Press"]:
        assert (
            await client.post("/exercises", data={**exercise_form(), "name": name})
        ).status_code == 303
    results = await find_exercises(client, "press")
    assert results[0]["name"] == "Press"


async def test_creation_resets_catalog_offset_in_library(client):
    saved = await client.post(
        "/exercises?offset=20&limit=20&type=strength", data=exercise_form()
    )
    assert saved.headers["location"] == "/exercises?limit=20&type=strength"
    assert (
        "Incline Dumbbell Press" in (await client.get(saved.headers["location"])).text
    )


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("name", "N" * 101, "Name must be at most 100 characters"),
        (
            "video_url",
            "https://example.test/".ljust(501, "x"),
            "Video URL must be at most 500 characters",
        ),
    ],
    ids=["name", "video"],
)
async def test_long_exercise_fields_return_creation_form(client, field, value, message):
    response = await client.post("/exercises", data={**exercise_form(), field: value})
    assert response.status_code == 422
    assert message in response.text
    assert value in response.text and "Lower slowly" in response.text
    assert re.search(r'name="muscles\[1\]\[muscle\]"\s+value="triceps"', response.text)
    assert (
        await find_exercises(client, "Incline" if field == "video_url" else "NNN") == []
    )


async def test_long_video_keeps_edit_draft_and_saved_details_separate(client):
    await client.post("/exercises", data=exercise_form())
    [item] = await find_exercises(client, "Incline")
    url = f"/exercises/{item['id']}"
    draft = {
        "instructions": "Draft cue",
        "description": "Draft note",
        "video_url": "https://example.test/".ljust(501, "x"),
    }
    response = await client.post(url + "/edit", data=draft)
    assert response.status_code == 422
    assert "Video URL must be at most 500 characters" in response.text
    assert all(value in response.text for value in draft.values())
    saved = await client.get(url)
    assert "Lower slowly" in saved.text and "Draft cue" not in saved.text
    assert (
        await client.post(
            url + "/edit", data={**draft, "video_url": draft["video_url"][:-1]}
        )
    ).status_code == 303
    assert "Draft cue" in (await client.get(url)).text


def publication_token(response):
    assert response.status_code == 200
    return re.search(r'name="preview_digest"\s+value="([^"]+)"', response.text)[1]


async def test_find_author_beyond_picker_limit(client, db_session):
    db_session.add_all(
        [
            Exercise(
                id=f"listing-{i:02}",
                name="Floor Press",
                source_id=f"draft-{i}",
                public_author=f"Coach {i:02}",
            )
            for i in range(11)
        ]
    )
    await db_session.commit()
    first = await find_exercises(client, "Floor Press")
    assert len(first) == 10 and all(item["author"] != "Coach 10" for item in first)
    [match] = await find_exercises(client, "Floor Press by Coach 10")
    assert match["id"] == "listing-10" and match["author"] == "Coach 10"


async def test_exercise_release_consent(client, anonymous_client, login_as, db_session):
    visitor = User(google_id="visitor", email="visitor@example.test")
    db_session.add(visitor)
    await db_session.commit()
    await db_session.refresh(visitor)
    login_as(anonymous_client, visitor.id)
    for author, name in [(client, "Coach A"), (anonymous_client, "Coach B")]:
        await author.post("/exercises", data=exercise_form())
        [mine] = [e for e in await find_exercises(author, "Incline") if e["private"]]
        library = await author.get("/exercises?search=Incline")
        assert re.findall(r'class="tile-credit">\s*(\w+)', library.text) == ["Personal"]
        path = "/exercises/" + mine["id"]
        url = path + "/publish"
        data = {"display_name": name}
        preview = await author.post(url + "/preview", data=data)
        assert name in preview.text and "Lower slowly" in preview.text
        data["preview_digest"] = publication_token(preview)
        await author.post(path + "/edit", data={"instructions": "Slow descent"})
        assert (await author.post(url, data=data)).status_code == 409
        data["preview_digest"] = publication_token(
            await author.post(url + "/preview", data=data)
        )
        published = await author.post(url, data=data)
        assert published.status_code == 303
        listing = published.headers["location"]
        for action, invalid in [
            ("/edit", {"video_url": "https://example.test/".ljust(501, "x")}),
            ("/equipment", {"equipment": "invalid"}),
        ]:
            error = await author.post(path + action, data=invalid)
            assert error.status_code == 422
            assert "Withdraw Exercise" in error.text and f'value="{name}"' in error.text
            assert f'href="{listing}"' in error.text
        await author.post(path + "/edit", data={"instructions": "Secret draft"})
        page = await client.get(listing)
        assert "Slow descent" in page.text and "Secret draft" not in page.text
        assert "visitor@example.test" not in page.text
    [match] = await find_exercises(client, "coach b")
    assert match["author"] == "Coach B" and match["id"] == listing.split("/")[-1]
    results = await client.get("/discover/exercises?search=Incline")
    assert "Coach A" in results.text and "Coach B" in results.text
    assert (await client.post(url + "/preview", data=data)).status_code == 404


async def publish_exercise(client, path, name="Coach"):
    form = {"display_name": name}
    form["preview_digest"] = publication_token(
        await client.post(path + "/publish/preview", data=form)
    )
    return (await client.post(path + "/publish", data=form)).headers["location"]


async def test_library_exercise_publication_badge(client):
    for name in ("Press A", "Press B"):
        await client.post("/exercises", data={**exercise_form(), "name": name})
    [draft] = await find_exercises(client, "Press B")
    path = "/exercises/" + draft["id"]

    async def badges(collection="/exercises"):
        page = await client.get(collection, params={"search": "Press"})
        return re.findall(r'class="tile-credit">\s*(\w+)', page.text)

    await publish_exercise(client, path)
    assert await badges() == ["Personal", "Published"]
    await client.post(path + "/archive")
    assert await badges("/exercises/archived") == ["Archived"]
    await client.post(path + "/restore")
    assert await badges() == ["Personal", "Published"]
    await client.post(path + "/withdraw", data={"revision": 1})
    assert await badges() == ["Personal", "Personal"]


async def repeat_reviewed_exercise(client, workout, form, targets):
    editor = f"/programs/{workout.program_id}/workouts/{workout.id}"
    await client.post("/exercises", data=form)
    [mine] = await find_exercises(client, form["name"].strip())
    for author in ("First Coach", "Second Coach"):
        await publish_exercise(client, "/exercises/" + mine["id"], author)
        [option] = await find_exercises(client, author)
        added = await client.post(
            editor + "/exercises",
            data={
                "exercise_id": option["id"],
                "exercise_revision": option["revision"],
                **targets,
            },
        )
        assert added.status_code == 303
    return editor


@pytest.mark.parametrize("combined", [False, True])
async def test_strength_record_credits_only_unambiguous_completed_positions(
    client, workout_with_exercise, combined
):
    editor = await repeat_reviewed_exercise(
        client,
        workout_with_exercise["workout"],
        exercise_form(),
        {"sets": "1", "reps": "8"},
    )
    for weight in ("40", "45"):
        session = (await client.post(editor + "/start")).headers["location"]
        active = (await client.get(session)).text
        first, second = re.findall(r'data-set-url="([^"]+)"', active)[-2:]
        positions = [first, second] if combined and weight == "45" else [second]
        for url in positions:
            result = await client.post(
                url + "/log", data={"reps_completed": "8", "weight_kg": weight}
            )
            assert result.status_code == 200
        assert (await client.post(session + "/finish")).status_code == 303
    overview = await client.get("/progress")
    assert "Incline Dumbbell Press · By First Coach</a" not in overview.text
    if combined:
        assert "Incline Dumbbell Press</a" in overview.text
        assert "Incline Dumbbell Press · By Second Coach</a" not in overview.text
    else:
        assert "Incline Dumbbell Press · By Second Coach</a" in overview.text


async def test_cardio_record_credits_the_reviewed_occurrence(
    client, workout_with_exercise
):
    editor = await repeat_reviewed_exercise(
        client,
        workout_with_exercise["workout"],
        cardio_form(),
        {"duration": "00:01:00"},
    )
    session = (await client.post(editor + "/start")).headers["location"]
    active = (await client.get(session)).text
    first, second = re.findall(r'data-cardio-url="([^"]+)"', active)
    for url, duration in [(first, "60"), (second, "90")]:
        result = await client.post(url + "/log", data={"duration": duration})
        assert result.status_code == 200
    assert (await client.post(session + "/finish")).status_code == 303
    overview = await client.get("/progress")
    assert "Custom Rowing Machine · By Second Coach</a" in overview.text


async def test_same_name_session_choices(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    visitor = User(google_id="visitor", email="visitor@example.test")
    db_session.add(visitor)
    await db_session.commit()
    await db_session.refresh(visitor)
    login_as(anonymous_client, visitor.id)
    workout = workout_with_exercise["workout"]
    editor = f"/programs/{workout.program_id}/workouts/{workout.id}"
    anchor = workout_with_exercise["workout_exercise"]
    for author, name in [(client, "Coach A"), (anonymous_client, "Coach B")]:
        await author.post("/exercises", data=exercise_form())
        [mine] = [e for e in await find_exercises(author, "Incline") if e["private"]]
        path = "/exercises/" + mine["id"]
        await publish_exercise(author, path, name)
        [option] = await find_exercises(client, "Incline Dumbbell Press by " + name)
        data = {
            "exercise_id": option["id"],
            "exercise_revision": option["revision"],
            "sets": "1",
            "reps": "8",
            "alternative_to": anchor.id,
        }
        assert (await client.post(editor + "/exercises", data=data)).status_code == 303
    session = (await client.post(editor + "/start")).headers["location"]
    await publish_exercise(anonymous_client, path, "New name")
    choices = (await client.get(session)).text
    by_author = {
        author: option_id
        for option_id, author in re.findall(
            r'name="option_id"\s+value="([^"]+)"[^>]*>'
            r'(?:(?!</button>)[\s\S])*?id="option-name-\1"\s*>\s*<b\s*>'
            r"Incline Dumbbell Press · By (Coach [AB])",
            choices,
        )
    }
    assert set(by_author) == {"Coach A", "Coach B"}
    chosen = by_author["Coach B"]
    await client.post(session + "/choose", data={"option_id": chosen})
    active = (await client.get(session)).text
    set_url = re.search(r'data-set-url="([^"]+)"', active)[1]
    result = await client.post(
        set_url + "/log", data={"reps_completed": "8", "weight_kg": "42"}
    )
    assert result.status_code == 200
    assert (await client.post(session + "/finish")).status_code == 303
    finished = (await client.get(session)).text
    for page in (active, finished):
        assert "Incline Dumbbell Press · By Coach B" in page
        assert "New name" not in page
    assert "42" in finished and "Coach A" not in finished
    progress = await client.get(f"/progress/exercises?exercise_id={option['id']}")
    assert "Incline Dumbbell Press · By New name" in progress.text
    editing = await client.get(editor + "?edit_id=" + chosen)
    selected = re.search(r'data-selected="([^"]+)"', editing.text)[1]
    assert json.loads(unescape(selected))["author"] == "Coach B"
    next_session = (await client.post(editor + "/start")).headers["location"]
    active = (await client.get(next_session)).text
    set_url = re.search(r'data-set-url="([^"]+)"', active)[1]
    await client.post(set_url + "/log", data={"reps_completed": "8", "weight_kg": "45"})
    await client.post(next_session + "/finish")
    overview = await client.get("/progress")
    assert "Incline Dumbbell Press · By Coach B" in overview.text
    await anonymous_client.post(path + "/withdraw", data={"revision": 2})
    blocked = await client.get(f"/programs/{workout.program_id}/publish")
    assert "Replace Incline Dumbbell Press · By Coach B" in blocked.text


async def test_exercise_bookmarks_and_reports(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    visitor = User(google_id="visitor", email="visitor@example.test")
    db_session.add(visitor)
    await db_session.commit()
    await db_session.refresh(visitor)
    login_as(anonymous_client, visitor.id)
    await client.post("/exercises", data=exercise_form())
    [mine] = await find_exercises(client, "Incline")
    path = "/exercises/" + mine["id"]

    listing = await publish_exercise(client, path)
    assert listing.startswith("/discover/exercises/")
    own = (await client.get(listing)).text
    assert "Open your Exercise" in own and "Save Exercise" not in own
    catalog = (await client.get("/discover/exercises?source=community")).text
    assert listing in catalog and 'aria-label="Bookmark ' not in catalog
    for target in (listing, listing.removeprefix("/discover")):
        assert (await client.post(target + "/save")).status_code == 409
    assert (await client.get("/discover" + path)).status_code == 404
    reader = anonymous_client
    [official] = [
        e
        for e in await find_exercises(reader, "")
        if "/discover/exercises/" + e["id"] != listing
    ]
    source = "/discover/exercises/" + official["id"]
    for url in (source, listing):
        query = "?search=bench+press&equipment=barbell&equipment=rack"
        legacy = await reader.get(url.removeprefix("/discover") + query)
        assert legacy.status_code == 303
        assert legacy.headers["location"] == url + query
        assert (await reader.post(url + "/save")).status_code == 303
        assert url in (await reader.get("/exercises/saved")).text
        assert url not in (await client.get("/exercises/saved")).text
    workout = (await reader.post("/workouts", data={"name": "Private copy"})).headers[
        "location"
    ]
    [choice] = await find_exercises(reader, "Incline")
    reviewed = {
        "exercise_id": choice["id"],
        "exercise_revision": choice["revision"],
        "sets": "1",
        "reps": "8",
    }
    assert (await reader.post(workout + "/exercises", data=reviewed)).status_code == 303
    assert (await client.get(workout)).status_code == 404

    async def unchanged_copy():
        copy = (await reader.get(workout)).text
        assert "Lower slowly" in copy and "Pause at top" not in copy
        assert "Coach" in copy

    report = {"revision": "1", "reason": "Private concern"}
    assert (await client.post(listing + "/report", data=report)).status_code == 403
    assert (
        "Report received"
        in (
            await reader.post(listing + "/report", data=report, follow_redirects=True)
        ).text
    )
    assert "Private concern" not in (await client.get(listing)).text
    assert "Coach" in (await client.get("/exercises/published")).text
    assert (await reader.post(path + "/withdraw", data=report)).status_code == 404
    await client.post(path + "/edit", data={"instructions": "Pause at top"})
    assert await publish_exercise(client, path) == listing
    assert "Pause at top" in (await reader.get(listing)).text
    assert (await reader.post(workout + "/exercises", data=reviewed)).status_code == 409
    await unchanged_copy()
    assert (await reader.post(listing + "/report", data=report)).status_code == 409
    assert (await client.post(path + "/withdraw", data=report)).status_code == 409
    assert (
        await client.post(path + "/withdraw", data={"revision": 2})
    ).status_code == 303
    assert (await reader.get(listing)).status_code == 404
    assert await find_exercises(reader, "Incline") == []
    assert "Incline" not in (await reader.get("/discover/exercises")).text
    assert "Unavailable" in (await reader.get("/exercises/saved")).text
    await unchanged_copy()
    assert await publish_exercise(client, path) == listing
    assert listing in (await reader.get("/exercises/saved")).text
    assert "Pause at top" in (await reader.get(listing)).text
    await unchanged_copy()
    for url in (source, listing):
        assert (await reader.post(url + "/unsave")).status_code == 303
        assert url not in (await reader.get("/exercises/saved")).text


async def test_adopt_reviewed_exercise(client, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    editor = f"/programs/{workout.program_id}/workouts/{workout.id}"
    await client.post("/exercises", data=exercise_form())
    [mine] = await find_exercises(client, "Incline")
    path = "/exercises/" + mine["id"]

    listing = await publish_exercise(client, path)
    [selection] = [
        e for e in await find_exercises(client, "Incline") if e.get("author")
    ]
    prescription = {"exercise_id": selection["id"], "sets": "1", "reps": "8"}
    assert (
        await client.post(editor + "/exercises", data=prescription)
    ).status_code == 409
    prescription["exercise_revision"] = selection["revision"]
    assert (
        await client.post(editor + "/exercises", data=prescription)
    ).status_code == 303
    session = (await client.post(editor + "/start")).headers["location"]
    active = await client.get(session)
    set_url = re.findall(r'data-set-url="([^"]+)"', active.text)[-1]
    assert (
        await client.post(
            set_url + "/log", data={"weight_kg": "42", "reps_completed": "8"}
        )
    ).status_code == 200
    await client.post(
        path + "/edit",
        data={
            "instructions": "Pause at top",
            "description": "Use a bench",
            "video_url": "https://example.test/bench",
        },
    )
    await publish_exercise(client, path)
    option = re.search(
        r'href="\?edit_id=([^#]+)#exercise-editor"', (await client.get(editor)).text
    )[1]
    invalid = await client.post(
        editor + "/exercises", data={**prescription, "sets": "oops"}
    )
    assert invalid.status_code == 409
    for edit_id in ("", option):
        stale = await client.post(
            editor + "/exercises", data={**prescription, "edit_id": edit_id}
        )
        assert stale.status_code == 409
    page = await client.get(editor)
    assert "Lower slowly" in page.text
    assert (
        "Use a low incline" in page.text
        and 'href="https://example.test/press"' in page.text
    )
    assert "Use a bench" not in page.text
    adopt = re.search(r'action="([^"]+/adopt)"', page.text)[1]
    assert (await client.post(adopt, data={"revision": "1"})).status_code == 409
    assert (await client.post(adopt, data={"revision": "2"})).status_code == 303
    updated = await client.get(editor)
    assert "Pause at top" in updated.text and "Lower slowly" not in updated.text
    assert (
        await client.post(path + "/withdraw", data={"revision": 2})
    ).status_code == 303
    resumed = await client.get(session)
    assert "Lower slowly" in resumed.text and "Pause at top" not in resumed.text
    assert (await client.post(session + "/finish")).status_code == 303
    for response in (resumed, await client.get(session)):
        assert "Unavailable" in response.text
        assert f'href="{listing}"' not in response.text
    withdrawn = await client.get(editor)
    for response in (updated, withdrawn):
        assert "Pause at top" in response.text and "Use a bench" in response.text
        assert 'href="https://example.test/bench"' in response.text
    progress = await client.get(
        f"/progress/exercises?exercise_id={prescription['exercise_id']}&range=all"
    )
    assert "Incline Dumbbell Press" in progress.text and "42" in progress.text
    assert "Incline Dumbbell Press" in (await client.get(session)).text


async def test_private_hold_has_distinct_measurement(client):
    form = exercise_form()
    form.update(name="Curl Hold", strength_unit="seconds")
    response = await client.post("/exercises", data=form)
    assert response.status_code == 303
    item = (await find_exercises(client, "Curl Hold"))[0]
    detail = await client.get("/exercises/" + item["id"])
    assert "Measured in seconds" in detail.text


async def test_isometric_no_excludes_only_recognized_holds(client, db_session, user):
    from app.services.exercise_revisions import official_id

    db_session.add_all(
        [
            Exercise(name="Renamed hold", official_key="Wall Sit"),
            Exercise(name="Legacy hold", id=official_id("Plank")),
            Exercise(name="Barbell Squat", official_key="Barbell Squat"),
            Exercise(name="Community move", created_by=user.id),
        ]
    )
    await db_session.commit()
    url = "/discover/exercises"
    page = await client.get(url, params={"isometric": False})
    assert page.status_code == 200
    assert "Community move" in page.text and "Barbell Squat" in page.text
    assert "Renamed hold" not in page.text and "Legacy hold" not in page.text
    count = await client.get(
        url, params={"isometric": False, "source": "community", "count_only": True}
    )
    assert count.json() == {"count": 1}
    no_knee_holds = await client.get(
        url, params={"isometric": False, "body_area": "Knee", "count_only": True}
    )
    assert no_knee_holds.json() == {"count": 0}


async def test_discover_and_prescribe_official_hold(
    client, db_session, workout_with_exercise
):
    from app.exercise_catalog import DEFAULT_EXERCISES
    from app.repositories.exercise_repo import ExerciseRepository
    from app.services.exercise_revisions import official_id
    from tests.test_exercise_seeding import HOLD_REQUIREMENTS

    repository = ExerciseRepository(db_session)
    for definition in DEFAULT_EXERCISES:
        await repository.create(
            dict(definition, id=official_id(definition["name"])), None
        )
    await db_session.commit()
    name = "Dumbbell Curl Hold"
    form = exercise_form() | dict(name=name, strength_unit="seconds")
    private = await client.post("/exercises", data=form)
    assert private.status_code == 303
    (personal,) = [
        item for item in await find_exercises(client, name) if item["private"]
    ]
    private_detail = (await client.get("/exercises/" + personal["id"])).text
    assert (
        "Measured in seconds" in private_detail
        and "Tendon target:" not in private_detail
    )
    assert "Use a low incline" in private_detail

    async def results(**params):
        response = await client.get(
            "/discover/exercises", params={"limit": 100, **params}
        )
        assert response.status_code == 200
        cards = re.findall(r"<article\b.*?</article>", response.text, re.DOTALL)
        return {
            heading
            for card in cards
            for heading in re.findall(r"<h2[^>]*>\s*([^<]+?)\s*</h2>", card)
        }

    assert await results(isometric=True) == HOLD_REQUIREMENTS.keys() | {
        "Plank",
        "Side Plank",
    }
    assert await results(body_area="Knee") == {
        "Wall Sit",
        "Spanish Squat Hold",
        "Leg Extension Hold",
    }
    assert await results(tendon="Common flexor") == {
        "Dumbbell Wrist Flexion Hold",
        "Self-Resisted Wrist Flexion",
    }
    assert await results(
        tendon="Achilles",
        muscle="calf",
        equipment="dumbbell",
        isometric=True,
        body_area="Lower leg",
    ) == {"Dumbbell Calf Raise Hold"}
    empty = await client.get(
        "/discover/exercises", params={"tendon": "Achilles", "body_area": "Knee"}
    )
    assert empty.status_code == 200
    assert "No matches" in empty.text
    assert "<article" not in empty.text
    for movement in HOLD_REQUIREMENTS:
        detail = (await client.get("/discover/exercises/" + official_id(movement))).text
        for label in (
            "Body area:",
            "Tendon target:",
            "Start:",
            "Resistance:",
            "Breathing:",
            "Avoid:",
            "Easier:",
            "Harder:",
            "Measured in seconds",
        ):
            assert label in detail, movement
        if movement.startswith("Wall"):
            assert "sturdy wall" in detail
    matches = await find_exercises(client, "Pushdown")
    assert {row["name"] for row in matches} == {
        "Tricep Pushdown",
        "Cable Triceps Pushdown Hold",
    }
    workout = workout_with_exercise["workout"]
    url = f"/programs/{workout.program_id}/workouts/{workout.id}"
    (hold,) = [row for row in matches if row.get("strength_unit") == "seconds"]
    assert hold["name"] == "Cable Triceps Pushdown Hold"
    target = dict(exercise_id=hold["id"], sets=3, seconds=30)
    assert (await client.post(url + "/exercises", data=target)).status_code == 303
    detail = (await client.get(url)).text
    assert "Cable Triceps Pushdown Hold" in detail and "30 seconds" in " ".join(
        re.sub("<[^>]+>", " ", detail).split()
    )


async def test_private_hold_can_confirm_no_extra_equipment(client):
    name = "Leg Extension Hold"
    form = exercise_form() | dict(
        name=name, equipment="bodyweight", strength_unit="seconds"
    )
    assert (await client.post("/exercises", data=form)).status_code == 303
    (personal,) = await find_exercises(client, name)
    url = "/exercises/" + personal["id"]
    edit = await client.post(url + "/equipment", data={"requirements": "none"})
    assert edit.status_code == 303
    assert (
        "Required equipment</strong> · No extra equipment"
        in (await client.get(url)).text
    )


async def test_duplicate_muscle_keeps_draft_for_correction(client):
    form = {**exercise_form(), "muscles[1][muscle]": "chest"}
    response = await client.post("/exercises", data=form)
    assert response.status_code == 422
    assert "Select each muscle once" in response.text
    assert "Use a low incline</textarea" in response.text
    assert (await client.post("/exercises", data=exercise_form())).status_code == 303


@pytest.mark.asyncio
async def test_catalog_copy_keeps_private_edits_and_identity(
    client, workout_with_exercise
):
    url = f"/discover/exercises/{workout_with_exercise['exercise'].id}"
    namesake = {**exercise_form(), "name": "Regression Exercise"}
    assert (await client.post("/exercises", data=namesake)).status_code == 303
    preview = (await client.get(url)).text
    assert "Copy to Library" in preview
    data = {
        "revision": re.search(r'name="revision"\s+value="([a-f0-9]{64})"', preview)[1]
    }
    assert (
        await client.post(url + "/copy", data={"revision": "old"})
    ).status_code == 409
    copied = await client.post(url + "/copy", data=data)
    assert copied.status_code == 303
    private = copied.headers["location"]
    assert private.startswith("/exercises/")
    details = (await client.get(private)).text
    assert "Regression Exercise (copy)" in details
    assert "Use a low incline" not in details
    assert (
        await client.post("/discover" + private + "/copy", data=data)
    ).status_code == 404
    assert "Open copy" in (await client.get(url)).text
    await client.post(private + "/edit", data={"instructions": "My cues"})
    assert "My cues" not in (await client.get(url)).text
    await client.post(private + "/archive")
    assert "Restore copy" in (await client.get(url)).text
    assert (await client.post(url + "/copy", data=data)).headers["location"] == private
    assert "Restore copy" in (await client.get(url)).text
    await client.post(private + "/restore")
    assert "My cues" in (await client.get(private)).text
    assert "Open copy" in (await client.get(url)).text
