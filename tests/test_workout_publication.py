import re

import pytest

from app.db.models import User
from tests.html_helpers import compact_html


def digest(response):
    assert response.status_code == 200
    return (
        compact_html(response.text)
        .split('name="preview_digest" value="')[1]
        .split('"')[0]
    )


async def test_workout_publication_is_independent_and_private(
    client, db_session, login_as
):
    path = (
        await client.post(
            "/workouts", data={"name": "Short lift", "notes": "Brace first"}
        )
    ).headers["location"]
    publish = path + "/publish"
    assert publish in (await client.get(path)).text
    details = {
        "display_name": "Coach Jo",
        "usage": "Warm up",
        "frequency": "Twice weekly",
    }
    preview = await client.post(publish + "/preview", data=details)
    assert "Brace first" in preview.text and "Twice weekly" in preview.text
    form = {**details, "preview_digest": digest(preview)}
    response = await client.post(publish, data=form)
    assert response.status_code == 303
    link = response.headers["location"]
    assert link in (await client.get("/workouts/published")).text
    await client.post(path + "/edit", data={"name": "Secret edits"})
    assert (await client.post(publish, data=form)).status_code == 409
    reader = User(google_id="reader", email="reader@example.org")
    db_session.add(reader)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, reader.id)
    page = (await client.get(link)).text
    for value in ("Coach Jo", "Short lift", "Warm up", "Twice weekly", "Brace first"):
        assert value in page
    assert "Secret edits" not in page and path not in page
    assert link not in (await client.get("/workouts/published")).text
    assert (await client.get(publish)).status_code == 404
    assert (
        await client.post(link + "/withdraw", data={"revision": "1"})
    ).status_code == 404
    client.cookies.clear()
    assert (await client.get(link)).status_code == 403


@pytest.mark.parametrize(
    ("withdrawn", "action"), [(False, "Preview update"), (True, "Review and republish")]
)
async def test_published_links_to_archived_source_only_for_author(
    client, user, db_session, login_as, withdrawn, action
):
    source = (await client.post("/workouts", data={"name": "Lift"})).headers["location"]
    publish = source + "/publish"
    details = {"display_name": "Coach"}
    preview = await client.post(publish + "/preview", data=details)
    form = {**details, "preview_digest": digest(preview)}
    public = (await client.post(publish, data=form)).headers["location"]
    reader = User(google_id="reader", email="reader@example.org")
    db_session.add(reader)
    await db_session.commit()

    if withdrawn:
        await client.post(public + "/withdraw", data={"revision": "1"})
    await client.post(source + "/archive")
    managed = (await client.get("/workouts/published")).text
    assert f'href="{source}"' in managed and publish not in managed
    assert "Restore Workout" in (await client.get(source)).text
    assert (await client.get(publish)).status_code == 404
    client.cookies.clear()
    login_as(client, reader.id)
    assert source not in (await client.get("/workouts/published")).text
    listing = await client.get(public)
    assert listing.status_code == (404 if withdrawn else 200)
    assert source not in listing.text
    assert (await client.get(source)).status_code == 404
    client.cookies.clear()
    login_as(client, user.id)
    await client.post(source + "/restore")
    managed = (await client.get("/workouts/published")).text
    assert action in managed and f'href="{publish}"' in managed
    assert (await client.get(publish)).status_code == 200


async def test_private_workout_alternative_requires_current_consent(
    client, db_session, user
):
    from app.db.models import Exercise, Workout, WorkoutExercise
    from app.db.models.exercise import Equipment

    shared = Exercise(name="Same press", instructions="Main cues")
    private = Exercise(
        name="Same press",
        instructions="Alternative cues",
        is_shared=False,
        created_by=user.id,
        equipment=Equipment.DUMBBELL,
        requirements=["dumbbell"],
    )
    option = WorkoutExercise(
        exercise=private, position=1, option_index=1, sets=4, reps=8, notes="Slow down"
    )
    workout = Workout(
        name="Daily",
        library_user_id=user.id,
        exercises=[WorkoutExercise(exercise=shared, position=1), option],
    )
    db_session.add(workout)
    await db_session.commit()
    url = f"/workouts/{workout.id}/publish"
    details = {"display_name": "Trainer"}
    blocked = await client.post(url + "/preview", data=details)
    assert blocked.status_code == 409 and f"?edit_id={option.id}" in blocked.text
    assert "Cancel" in blocked.text
    assert (
        await client.post(
            url + "/preview", data={**details, "publish_exercise": shared.id}
        )
    ).status_code == 409
    details["publish_exercise"] = private.id
    preview = await client.post(url + "/preview", data=details)
    form = {**details, "preview_digest": digest(preview)}
    private.instructions = "New private cues"
    await db_session.commit()
    assert (await client.post(url, data=form)).status_code == 409
    assert "Daily" not in (await client.get("/workouts/published")).text
    form["preview_digest"] = digest(await client.post(url + "/preview", data=details))
    result = await client.post(url, data=form)
    public = (await client.get(result.headers["location"])).text
    for value in (
        "Main cues",
        "New private cues",
        "Slow down",
        "4 sets",
        "Dumbbell",
        "Trainer",
        ">or<",
    ):
        assert value in public
    link = result.headers["location"]
    copy = (await client.post(link + "/copy", data={"revision": "1"})).headers[
        "location"
    ]
    assert "New private cues" in (await client.get(copy)).text
    variation = copy + "/publish"
    credit = {"display_name": "Another Coach"}
    reviewed = await client.post(variation + "/preview", data=credit)
    assert "Variation based on Daily by Trainer" in compact_html(reviewed.text)
    variation_form = {**credit, "preview_digest": digest(reviewed)}
    published = await client.post(variation, data=variation_form)
    variation_link = published.headers["location"]
    assert "Variation based on Daily by Trainer" in compact_html(
        (await client.get(variation_link)).text
    )
    update = await client.post(variation + "/preview", data=credit)
    assert (
        await client.post(f"/exercises/{private.id}/withdraw", data={"revision": "1"})
    ).status_code == 303
    blocked = await client.post(
        variation, data={**credit, "preview_digest": digest(update)}
    )
    assert blocked.status_code == 409 and "Replace" in blocked.text
    assert (
        await client.post(link + "/copy", data={"revision": "1"})
    ).status_code == 409
    assert "New private cues" in (await client.get(copy)).text

    option_id = re.search(r"edit_id=([a-f0-9-]+)", blocked.text)[1]
    replacement = {"edit_id": option_id, "exercise_id": shared.id, "sets": 4, "reps": 8}
    assert (await client.post(copy + "/exercises", data=replacement)).status_code == 303
    corrected = await client.post(variation + "/preview", data=credit)
    assert "New private cues" not in corrected.text
    result = await client.post(
        variation, data={**credit, "preview_digest": digest(corrected)}
    )
    assert result.headers["location"] == variation_link
    assert "New private cues" not in (await client.get(variation_link)).text


async def test_reports_and_copies_across_workout_revisions(
    client, user, db_session, login_as
):
    path = (await client.post("/workouts", data={"name": "First release"})).headers[
        "location"
    ]
    publish = path + "/publish"
    details = {"display_name": "Coach"}

    async def confirm():
        form = {
            **details,
            "preview_digest": digest(
                await client.post(publish + "/preview", data=details)
            ),
        }
        return (await client.post(publish, data=form)).headers["location"]

    link = await confirm()
    reader = User(google_id="reader", email="reader@example.org")
    db_session.add(reader)
    await db_session.commit()

    def switch(identity):
        client.cookies.clear()
        login_as(client, identity)

    report = {"revision": "1", "reason": "Private concern"}
    assert (await client.post(link + "/report", data=report)).status_code == 403
    switch(reader.id)
    assert link in (await client.get("/workouts/discover")).text
    copy = (await client.post(link + "/copy", data={"revision": "1"})).headers[
        "location"
    ]
    assert (await client.post(link + "/report", data=report)).status_code == 303
    assert "Report submitted" in (await client.get(link)).text
    switch(user.id)
    assert "Private concern" not in (await client.get(link)).text
    assert (
        await client.post(path + "/edit", data={"name": "Second release"})
    ).status_code == 303
    assert await confirm() == link
    assert (
        await client.post(link + "/withdraw", data={"revision": "1"})
    ).status_code == 409
    switch(reader.id)
    page = (await client.get(link)).text
    assert "Second release" in page and "Report submitted" not in page
    assert (await client.post(link + "/report", data=report)).status_code == 409
    assert (
        await client.post(link + "/report", data={**report, "revision": "2"})
    ).status_code == 303
    switch(user.id)
    assert (
        await client.post(link + "/withdraw", data={"revision": "2"})
    ).status_code == 303
    assert "Review and republish" in (await client.get("/workouts/published")).text
    switch(reader.id)
    assert (await client.get(link)).status_code == 404
    assert link not in (await client.get("/workouts/discover")).text
    assert "First release" in (await client.get(copy)).text
    switch(user.id)
    assert await confirm() == link
    switch(reader.id)
    assert "Revision 3" in compact_html((await client.get(link)).text)
    assert "First release" in (await client.get(copy)).text


async def test_public_workout_excludes_placement_and_preserves_history(
    client, workout_with_exercise
):
    program = workout_with_exercise["program"]
    original = f"/programs/{program.id}/workouts/{workout_with_exercise['workout'].id}"
    source = (await client.post(original + "/save")).headers["location"]
    publish = source + "/publish"
    details = {"display_name": "Coach"}
    form = {
        **details,
        "preview_digest": digest(await client.post(publish + "/preview", data=details)),
    }
    link = (await client.post(publish, data=form)).headers["location"]
    copy = (await client.post(link + "/copy", data={"revision": "1"})).headers[
        "location"
    ]
    private = (
        await client.post("/programs", data={"name": "Confidential schedule"})
    ).headers["location"]
    placement = (
        await client.post(
            private + "/workouts/copy", data={"source_id": copy.split("/")[-1]}
        )
    ).headers["location"]
    assert (
        await client.post(
            private + "/schedule", data={"Monday": placement.split("/")[-1]}
        )
    ).status_code == 303
    attempt = (await client.post(placement + "/start")).headers["location"]
    log = re.search(r'data-set-url="([^"]+)"', (await client.get(attempt)).text)[1]
    assert (
        await client.post(log + "/log", data={"weight_kg": 137, "reps_completed": 7})
    ).status_code == 200
    await client.post(attempt + "/finish")
    variation = copy + "/publish"
    preview = await client.post(variation + "/preview", data=details)
    variation_link = (
        await client.post(
            variation, data={**details, "preview_digest": digest(preview)}
        )
    ).headers["location"]
    for page in [preview.text, (await client.get(variation_link)).text]:
        for value in (
            "Confidential schedule",
            "Monday",
            attempt,
            "137.0",
            placement,
            "Regular Workout",
            "Supplementary Workout",
        ):
            assert value not in page
    assert (
        await client.post(link + "/withdraw", data={"revision": "1"})
    ).status_code == 303
    assert "137.0<span" in (await client.get(attempt)).text
    assert (await client.get(placement)).status_code == 200
