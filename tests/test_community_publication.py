from app.db.models import CommunityProgram, User


async def test_publication_preview_is_snapshot_and_published_is_owner_only(
    client, anonymous_client, db_session, workout_with_exercise, login_as
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    workout.notes = "Shared workout note"
    workout_exercise = workout_with_exercise["workout_exercise"]
    workout_exercise.notes = "Shared prescription note"
    program.progression = "Add weight when ready"
    await db_session.commit()

    preview = await client.get(f"/programs/{program.id}/publish")
    assert preview.status_code == 200
    assert "Shared workout note" in preview.text
    assert "Shared prescription note" in preview.text
    assert "Confirm publication" in preview.text

    published = await client.post(
        f"/programs/{program.id}/publish",
        data={
            "display_name": "Coach Jo",
            "goal": ["strength", "muscle-growth"],
            "experience": "intermediate",
            "weekly_frequency": "3",
            "preview_digest": preview.text.split('name="preview_digest" value="')[
                1
            ].split('"')[0],
        },
    )
    assert published.status_code == 303
    listing = await db_session.scalar(__import__("sqlalchemy").select(CommunityProgram))
    assert listing.display_name == "Coach Jo"
    assert listing.snapshot["workouts"][0]["notes"] == "Shared workout note"
    assert (
        listing.snapshot["workouts"][0]["exercises"][0]["notes"]
        == "Shared prescription note"
    )
    assert "Started Session" not in str(listing.snapshot)
    assert (await client.get("/programs/published")).status_code == 200

    viewer = User(google_id="viewer", email="viewer@example.test", name="Private Name")
    db_session.add(viewer)
    await db_session.commit()
    login_as(anonymous_client, viewer.id)
    assert (await anonymous_client.get("/programs/published")).status_code == 200
    assert "Coach Jo" not in (await anonymous_client.get("/programs/published")).text
    public = await anonymous_client.get(f"/programs/discover/{listing.id}")
    assert public.status_code == 200
    assert "Coach Jo" in public.text
    assert "viewer@example.test" not in public.text
    assert "Shared prescription note" in public.text
