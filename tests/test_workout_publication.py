import re
from html import unescape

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
            "/workouts",
            data={"name": "Short lift", "notes": "Brace first", "cover": "5"},
        )
    ).headers["location"]
    matching = compact_html((await client.get("/workouts?search=BRACE")).text)
    assert ">Brace first</p>" in matching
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
    await client.post(path + "/edit", data={"name": "Secret edits", "cover": "2"})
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
    assert "var(--cover-5)" in page
    copied = (await client.post(link + "/copy", data={"revision": "1"})).headers[
        "location"
    ]
    assert "var(--cover-5)" in (await client.get(copied)).text
    another = await client.post(link + "/copy", data={"revision": "1"})
    assert another.headers["location"] != copied
    assert "Progress by copy" in (await client.get(link)).text
    library = compact_html((await client.get("/workouts?search=Short")).text)
    assert '<span class="tile-credit">Personal</span>' in library
    assert "workout-muscle-map" not in page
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
    badge = "Personal" if withdrawn else "Published"
    library = compact_html((await client.get("/workouts?search=Lift")).text)
    assert f'<span class="tile-credit">{badge}</span>' in library
    await client.post(source + "/archive")
    archived = compact_html((await client.get("/workouts/archived")).text)
    assert '<span class="tile-credit">Archived</span>' in archived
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
    suffix = "?from_published=true"
    assert action in managed and f'href="{publish}{suffix}"' in managed
    if not withdrawn:
        assert f'href="{public}{suffix}"' in managed
        listing = await client.get(public + suffix)
        assert 'href="/workouts/published"' in listing.text
        assert "Back to Published" in listing.text
    page = await client.get(publish + suffix)
    assert f'action="{publish}/preview{suffix}"' in page.text
    review = await client.post(publish + "/preview" + suffix, data=details)
    assert 'href="/workouts/published"' in review.text
    assert f'action="{publish}{suffix}"' in review.text


async def test_private_workout_alternative_requires_current_consent(
    client, db_session, user, anonymous_client, login_as
):
    from app.db.models import Exercise, Workout, WorkoutExercise
    from app.db.models.exercise import (
        Equipment,
        ExerciseMuscle,
        MuscleGroup,
        MuscleRole,
    )

    shared = Exercise(
        name="Same press",
        instructions="Main cues",
        muscles=[ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.SECONDARY)],
    )
    private = Exercise(
        name="Same press",
        instructions="Alternative cues",
        muscles=[ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)],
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
    personal = compact_html((await client.get(f"/workouts/{workout.id}")).text)
    assert 'href="/static/anatomy.svg#chest" style="fill: #facc15"' in personal
    assert "Includes all alternatives" in public
    assert "Show names" in public
    assert 'href="/static/anatomy.svg#chest" style="fill: #ef4444"' in compact_html(
        public
    )
    for value in (
        "Main cues",
        "New private cues",
        "Slow down",
        "4 × 8 reps",
        "Dumbbell",
        "Trainer",
        ">or<",
    ):
        assert value in compact_html(public)
    link = result.headers["location"]
    catalog = "/discover/workouts?q=press&source=community&setup=dumbbell"
    assert link in (await client.get(catalog)).text
    for query in ("q=absent", "source=official", "setup=bodyweight"):
        assert link not in (await client.get("/discover/workouts?" + query)).text
    filtered = await client.get(link + "?q=press&source=community&setup=dumbbell")
    assert catalog.replace("&", "&amp;") in filtered.text
    assert "Fits Dumbbell setup" in compact_html(filtered.text)
    visitor = User(google_id="variation", email="variation@example.org")
    db_session.add(visitor)
    await db_session.commit()
    reader = anonymous_client
    login_as(reader, visitor.id)
    copy = (await reader.post(link + "/copy", data={"revision": "1"})).headers[
        "location"
    ]
    assert "New private cues" in (await reader.get(copy)).text
    variation = copy + "/publish"
    credit = {"display_name": "Another Coach"}
    reviewed = await reader.post(variation + "/preview", data=credit)
    assert "Variation based on Daily by Trainer" in compact_html(reviewed.text)
    variation_form = {**credit, "preview_digest": digest(reviewed)}
    published = await reader.post(variation, data=variation_form)
    variation_link = published.headers["location"]
    assert "Variation based on Daily by Trainer" in compact_html(
        (await reader.get(variation_link)).text
    )
    update = await reader.post(variation + "/preview", data=credit)
    assert (
        await client.post(f"/exercises/{private.id}/withdraw", data={"revision": "1"})
    ).status_code == 303
    blocked = await reader.post(
        variation, data={**credit, "preview_digest": digest(update)}
    )
    assert blocked.status_code == 409 and "Replace" in blocked.text
    assert (
        await reader.post(link + "/copy", data={"revision": "1"})
    ).status_code == 409
    assert "New private cues" in (await reader.get(copy)).text

    option_id = re.search(r"edit_id=([a-f0-9-]+)", blocked.text)[1]
    replacement = {"edit_id": option_id, "exercise_id": shared.id, "sets": 4, "reps": 8}
    assert (await reader.post(copy + "/exercises", data=replacement)).status_code == 303
    corrected = await reader.post(variation + "/preview", data=credit)
    assert "New private cues" not in corrected.text
    result = await reader.post(
        variation, data={**credit, "preview_digest": digest(corrected)}
    )
    assert result.headers["location"] == variation_link
    assert "New private cues" not in (await reader.get(variation_link)).text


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
    author_page = (await client.get(link)).text
    assert (
        "Create personal copy" not in author_page
        and "Save for later" not in author_page
    )
    assert "Open your Workout" in author_page
    assert (await client.post(link + "/save")).status_code == 409
    catalog = (await client.get("/discover/workouts?source=community")).text
    assert link in catalog and 'aria-label="Bookmark ' not in catalog
    assert (
        await client.post(link + "/copy", data={"revision": "1"})
    ).status_code == 409
    assert link not in (await client.get("/workouts/saved")).text
    reader = User(google_id="reader", email="reader@example.org")
    db_session.add(reader)
    await db_session.commit()

    def switch(identity):
        client.cookies.clear()
        login_as(client, identity)

    report = {"revision": "1", "reason": "Private concern"}
    assert (await client.post(link + "/report", data=report)).status_code == 403
    switch(reader.id)
    assert link in (await client.get("/discover/workouts")).text
    saved = "/workouts/saved"
    for _ in range(2):
        assert (await client.post(link + "/save")).status_code == 303
    assert "First release" in (await client.get(saved)).text
    copy = (await client.post(link + "/copy", data={"revision": "1"})).headers[
        "location"
    ]

    def return_href(html, label):
        link = re.search(
            rf'<a\b[^>]*\shref="([^"]*)"[^>]*>{re.escape(label)}</a>', html
        )
        assert link, f"Missing return link: {label}"
        return unescape(link[1])

    async def submit_report(query, revision):
        preview = await client.get(link + query)
        action = re.search(r'action="([^"]+/report[^"]*)"', preview.text)[1]
        response = await client.post(
            unescape(action), data={**report, "revision": revision}
        )
        assert response.status_code == 303
        confirmation = compact_html(
            (await client.get(response.headers["location"])).text
        )
        assert "Report submitted" in confirmation
        return confirmation

    program = (await client.post("/programs", data={"name": "Morning"})).headers[
        "location"
    ]
    destination = program.split("/")[-1]
    query = f"?q=First&source=community&setup=dumbbell&program_id={destination}"
    confirmation = await submit_report(query, "1")
    assert return_href(confirmation, "Back to results") == f"/discover/workouts{query}"
    assert f'value="{destination}" selected>Morning' in confirmation
    switch(user.id)
    assert "First release" not in (await client.get(saved)).text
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
    assert "Second release" in (await client.get(saved)).text
    assert "Second release" in page and "Report submitted" not in page
    assert (await client.post(link + "/report", data=report)).status_code == 409
    confirmation = await submit_report("?from_saved=true", "2")
    assert return_href(confirmation, "Back to Saved") == "/workouts/saved"
    switch(user.id)
    assert (
        await client.post(link + "/withdraw", data={"revision": "2"})
    ).status_code == 303
    assert "Review and republish" in (await client.get("/workouts/published")).text
    switch(reader.id)
    assert (await client.get(link)).status_code == 404
    assert link not in (await client.get("/discover/workouts")).text
    assert "Unavailable" in (await client.get(saved)).text
    assert (await client.post(link + "/save")).status_code == 404
    assert "First release" in (await client.get(copy)).text
    switch(user.id)
    assert await confirm() == link
    switch(reader.id)
    assert link in (await client.get(saved)).text
    assert (await client.post(link + "/unsave")).status_code == 303
    assert link not in (await client.get(saved)).text
    assert "Revision 3" in compact_html((await client.get(link)).text)
    assert "First release" in (await client.get(copy)).text


async def test_public_workout_excludes_placement_and_preserves_history(
    client, workout_with_exercise, db_session, login_as, user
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
    trainer = User(google_id="trainer", email="trainer@example.org")
    db_session.add(trainer)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, trainer.id)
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
    assert placement + "/start" in (await client.get(link)).text
    visitor = User(google_id="visitor", email="visitor@example.org")
    db_session.add(visitor)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, visitor.id)
    for page in [
        preview.text,
        (await client.get(variation_link)).text,
        (await client.get(link)).text,
    ]:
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
    client.cookies.clear()
    login_as(client, user.id)
    assert (
        await client.post(link + "/withdraw", data={"revision": "1"})
    ).status_code == 303
    client.cookies.clear()
    login_as(client, trainer.id)
    assert "137 kg</b>" in compact_html((await client.get(attempt)).text)
    assert (await client.get(placement)).status_code == 200


async def publish_lift(client, fixture):
    original = f"/programs/{fixture['program'].id}/workouts/{fixture['workout'].id}"
    source = (await client.post(original + "/save")).headers["location"]
    publish = source + "/publish"
    form = {"display_name": "Coach"}
    form["preview_digest"] = digest(await client.post(publish + "/preview", data=form))
    return (await client.post(publish, data=form)).headers["location"]


async def test_catalog_placement_picker(
    client, workout_with_exercise, db_session, login_as
):
    link = await publish_lift(client, workout_with_exercise)
    reader = User(google_id="picker", email="picker@example.org")
    db_session.add(reader)
    await db_session.commit()
    client.cookies.clear()
    login_as(client, reader.id)
    data = {"revision": "1", "program_id": workout_with_exercise["program"].id}
    assert (await client.post(link + "/add", data=data)).status_code == 404
    plan = (await client.post("/programs", data={"name": "New plan"})).headers[
        "location"
    ]
    data["program_id"] = plan.split("/")[-1]
    picker = "/discover/workouts?program_id=" + data["program_id"]
    assert picker in (await client.get(plan + "/workouts/new")).text
    assert link + "?program_id=" + data["program_id"] in (await client.get(picker)).text
    data["role"] = "supplementary"
    placement = (await client.post(link + "/add", data=data)).headers["location"]
    assert placement.startswith(plan + "/workouts/")
    detail = await client.get(placement)
    assert detail.status_code == 200
    assert "Supplementary Workout" in detail.text
    assert "Regression Exercise" in detail.text
    assert "Regression Workout" not in (await client.get("/workouts")).text


async def test_catalog_session_survives_withdrawal(
    client, workout_with_exercise, db_session, login_as, user
):
    link = await publish_lift(client, workout_with_exercise)
    reader = User(name="Reader", google_id="training", email="training@example.org")
    db_session.add(reader)
    await db_session.commit()

    def switch(identity):
        client.cookies.clear()
        login_as(client, identity)

    switch(reader.id)
    data = {"revision": "1"}
    assert (
        await client.post(link + "/start", data={"revision": "0"})
    ).status_code == 409
    session = (await client.post(link + "/start", data=data)).headers["location"]
    assert session.startswith("/sessions/")
    assert (await client.post(link + "/start", data=data)).headers[
        "location"
    ] == session
    workouts = (await client.get("/workouts")).text
    resume, library = workouts.split('<main id="content"')
    assert "Resume Regression Workout" in resume
    assert "Regression Workout" not in library
    copy = (await client.post(link + "/copy", data=data)).headers["location"]
    conflict = await client.post(copy + "/start")
    assert conflict.status_code == 409 and session in conflict.text
    switch(user.id)
    assert (await client.get(session)).status_code == 404
    assert (await client.get(copy)).status_code == 404
    assert (await client.post(link + "/withdraw", data=data)).status_code == 303
    switch(reader.id)
    assert session in (await client.get("/")).text
    active = (await client.get(session)).text
    assert "Regression Exercise" in active
    log = re.search(r'data-set-url="([^"]+)"', active)[1]
    assert (
        await client.post(log + "/log", data={"weight_kg": 137, "reps_completed": 7})
    ).is_success
    assert (await client.post(session + "/finish")).status_code == 303
    history = (await client.get(session)).text
    assert "Standalone Session" in history and "137" in history
    assert (await client.post(link + "/start", data=data)).status_code == 404
    progress = compact_html((await client.get("/progress/workouts")).text)
    key = re.search(
        r'<option value="([^"]+)"[^>]*>Catalog revision 1 · Regression Workout</option>',
        progress,
    )[1]
    assert session in (await client.get("/progress/workouts?workout_id=" + key)).text
    assert (await client.get("/workouts/" + key)).status_code == 404
    assert (await client.post("/workouts/" + key + "/start")).status_code == 404
    assert (await client.post(copy + "/start")).status_code == 303
    switch(user.id)
    assert (await client.get(session)).status_code == 404


async def test_catalog_credits_only_chosen_schedule(
    anonymous_client, login_as, user, workout_with_exercise
):
    from freezegun import freeze_time
    from tests.test_supplementary import finish, save

    with freeze_time("2026-03-23 13:00", real_asyncio=True):
        client = anonymous_client
        login_as(client, user.id)
        link = await publish_lift(client, workout_with_exercise)
        paths = []
        for name in ("Morning", "Evening"):
            plan = (await client.post("/programs", data={"name": name})).headers[
                "location"
            ]
            path = (
                await client.post(
                    link + "/add",
                    data={"revision": 1, "program_id": plan.split("/")[-1]},
                )
            ).headers["location"]
            await client.post(
                path + "/edit", data={"name": "Lift", "role": "supplementary"}
            )
            await save(client, path, mode="days", every=3)
            paths.append(path)
        page = compact_html((await client.get(link)).text)
        for path in paths:
            assert f'action="{path}/start"' in page
        assert "Morning · Day 1" in page and "Evening · Day 1" in page
        assert page.count("Due 2026-03-23") == 2
        session = (await client.post(link + "/start", data={"revision": 1})).headers[
            "location"
        ]
        log = re.search(r'data-set-url="([^"]+)"', (await client.get(session)).text)[1]
        await client.post(log + "/log", data={"weight_kg": 20, "reps_completed": 6})
        await client.post(session + "/finish")
        assert "Standalone Session" in (await client.get(session)).text
        assert (await client.get(link)).text.count("Due 2026-03-23") == 2
        await finish(client, paths[1])
        page = compact_html((await client.get(link)).text)
        assert "Morning · Day 1 · Lift · Due 2026-03-23" in page
        assert "Evening · Day 1 · Lift · Upcoming 2026-03-26" in page


@pytest.mark.parametrize("alternative_sets", [3, 4])
async def test_set_totals_count_each_position_once(
    client, db_session, user, alternative_sets
):
    from app.db.models import Exercise, Workout, WorkoutExercise

    workout = Workout(
        name="Press and row",
        library_user_id=user.id,
        exercises=[
            WorkoutExercise(
                exercise=Exercise(name="Press"), position=1, sets=3, reps=8
            ),
            WorkoutExercise(
                exercise=Exercise(name="Other press"),
                position=1,
                option_index=1,
                sets=alternative_sets,
                reps=10,
            ),
            WorkoutExercise(exercise=Exercise(name="Row"), position=2, sets=2, reps=6),
        ],
    )
    db_session.add(workout)
    await db_session.commit()
    path = f"/workouts/{workout.id}"
    details = {"display_name": "Coach"}
    preview = await client.post(path + "/publish/preview", data=details)
    published = await client.post(
        path + "/publish", data={**details, "preview_digest": digest(preview)}
    )
    library = (
        (await client.get("/workouts")).text.split(f'href="{path}"')[1].split("</a>")[0]
    )
    for html in (
        library,
        (await client.get(path)).text.split("<h1")[0],
        (await client.get(published.headers["location"])).text.split("</header>")[-2],
    ):
        text = " ".join(re.sub("<[^>]+>", " ", html).split())
        if alternative_sets == 3:
            assert "5 sets" in text.casefold()
        else:
            assert "Varies by choice" in text
            assert "sets" not in text.casefold()


async def test_retirement_keeps_training_but_blocks_distribution(
    client, anonymous_client, login_as, db_session, workout_with_exercise
):
    from app.services.official_exercises import synchronize

    exercise = workout_with_exercise["exercise"]
    exercise.official_key = exercise.name
    viewer = User(google_id="viewer", email="viewer@example.org")
    db_session.add(viewer)
    await db_session.commit()
    login_as(anonymous_client, viewer.id)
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
    reader = anonymous_client
    copy = (await reader.post(link + "/copy", data={"revision": 1})).headers["location"]
    private = (await reader.post("/programs", data={"name": "New plan"})).headers[
        "location"
    ]
    session = (await reader.post(link + "/start", data={"revision": 1})).headers[
        "location"
    ]
    await synchronize(db_session, [], retired={exercise.name: "reps"})
    await db_session.commit()
    log = re.search(r'data-set-url="([^"]+)"', (await reader.get(session)).text)[1]
    assert (
        await reader.post(log + "/log", data={"weight_kg": 137, "reps_completed": 7})
    ).status_code == 200
    await reader.post(session + "/finish")
    assert "137 kg</b>" in compact_html((await reader.get(session)).text)
    page = (await reader.get(link)).text
    assert "Regression Exercise is retired" in page
    assert source in (await client.get(link)).text
    for action in ("/copy", "/add", "/start"):
        assert link + action not in page
        response = await reader.post(
            link + action, data={"revision": 1, "program_id": private.split("/")[-1]}
        )
        assert response.status_code == 409 and "unavailable" in response.text
    blocked = await reader.post(
        private + "/workouts/copy", data={"source_id": copy.split("/")[-1]}
    )
    assert blocked.status_code == 409
    assert (await reader.post(copy + "/start")).status_code == 303
