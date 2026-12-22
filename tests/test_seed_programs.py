import json
import os
import re
import subprocess
import sys
from html import unescape
from pathlib import Path

import pytest
from sqlalchemy import delete, select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.models import (
    CardioResult,
    Exercise,
    OfficialProgram,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutListing,
    WorkoutSession,
)
from app.db.models.exercise import ExerciseMuscle
from app.dependencies import get_db
from app.isometric_exercises import HOLDS
from app.services.exercise_revisions import official_id
from app.official_program_templates_v3 import PROGRAMS
from app.repositories.program_repo import ProgramRepository
from app.services.community_publication import snapshot_program
from app.services.program_catalog import ProgramCatalog
from app.services.published_workouts import published_workouts
from tests.html_helpers import compact_html, selection_id

ROOT = Path(__file__).resolve().parents[1]


def run_migration(database_url, action, target):
    subprocess.run(
        [sys.executable, "-m", "alembic", action, target],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": database_url},
        check=True,
        timeout=30,
    )


def run_seed_programs(database_url):
    return subprocess.run(
        [sys.executable, "-m", "seed_programs"],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": database_url, "ENV": "dev"},
        capture_output=True,
        text=True,
        timeout=30,
    )


def reseed_programs(database_url):
    result = run_seed_programs(database_url)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.fixture
async def seeded_programs(reset_database, app, monkeypatch):
    monkeypatch.setenv("ENV", "dev")
    monkeypatch.setenv("AUTH_PROVIDER", "local")
    database, _ = reset_database
    database_url = f"sqlite+aiosqlite:///{database}"

    engine = create_async_engine(database_url)
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def override_db():
        async with sessions() as session:
            yield session
            await session.commit()

    app.dependency_overrides[get_db] = override_db
    try:
        yield database_url, sessions
    finally:
        await engine.dispose()


@pytest.fixture
async def programs_before_holds(seeded_programs):
    """Recreate the earlier catalog before crossing the timed-strength downgrade guard."""
    _, sessions = seeded_programs
    ids = [official_id(hold.name) for hold in HOLDS]
    async with sessions.begin() as db:
        await db.execute(
            delete(ExerciseMuscle).where(ExerciseMuscle.exercise_id.in_(ids))
        )
        await db.execute(delete(Exercise).where(Exercise.id.in_(ids)))
    return seeded_programs


def program_links(page):
    return {
        name.strip(): link
        for link, name in re.findall(
            r'href="(/programs/[a-f0-9-]+)"[^>]*>(?:(?!</a>).)*?<h2[^>]*>([^<]+)',
            compact_html(page.text),
        )
    }


def workout_links(page):
    return re.findall(r'href="(/programs/[a-f0-9-]+/workouts/[a-f0-9-]+)"', page.text)


async def test_local_sign_in_can_open_and_start_ordered_sample_workouts(
    anonymous_client, seeded_programs
):
    login = await anonymous_client.get("/auth/login", follow_redirects=True)
    assert login.status_code == 200
    programs = await anonymous_client.get("/programs")
    assert programs.status_code == 200
    links = program_links(programs)
    expected_workout_counts = {
        "Mentzer-Inspired Low Volume": 2,
        "Full Body A/B": 2,
        "Upper / Lower": 2,
        "Push / Pull / Legs": 3,
        "Everyday Strength": 2,
        "Walk and Build": 2,
        "Core and Balance": 2,
        "Beginner 5×5": 2,
        "Classic Body-Part Split": 5,
        "Power / Hypertrophy Upper / Lower": 4,
    }
    assert links.keys() == expected_workout_counts.keys()

    for name, count in expected_workout_counts.items():
        program = await anonymous_client.get(links[name])
        workouts = workout_links(program)
        assert len(workouts) == count
        for day, path in enumerate(workouts, start=1):
            workout = await anonymous_client.get(path)
            assert workout.status_code == 200
            assert f"Day {day}" in workout.text
            assert (
                len(re.findall(r'href="/discover/exercises/[a-f0-9-]+"', workout.text))
                >= 1
            )
            assert f'action="{path}/start"' in workout.text

    mentzer = await anonymous_client.get(links["Mentzer-Inspired Low Volume"])
    upper_link = workout_links(mentzer)[0]
    upper = await anonymous_client.get(upper_link)
    assert upper.text.index("Dumbbell Bench Press") < upper.text.index("Lat Pulldown")
    assert re.search(r">\s*1\s*</p>\s*<p[^>]*>\s*set\s*</p>", upper.text)
    assert re.search(r">\s*8\s*</p>\s*<p[^>]*>\s*reps\s*</p>", upper.text)
    assert "180s" in upper.text
    started = await anonymous_client.post(f"{upper_link}/start", follow_redirects=True)
    assert started.status_code == 200
    assert "Dumbbell Bench Press" in started.text
    assert "Lat Pulldown" in started.text


async def check_walk_and_build(db, session, workout):
    expected = {
        "Outdoor Walk": (1200, []),
        "Walk and Bodyweight Strength": (
            600,
            ["Bodyweight Squat", "Glute Bridge", "Bird Dog"],
        ),
    }
    seconds, lifts = expected[workout.name]
    walk, *strength = session.prescription
    assert (await db.get(Exercise, walk["exercise_id"])).name == "Outdoor Walking"
    assert walk["position"] == 1
    assert walk["exercise_type"] == "cardio"
    assert walk["targets"] == {"duration": seconds}
    assert walk["measurement_units"]["duration"] == "hh:mm:ss"
    planned = await db.get(WorkoutExercise, walk["workout_exercise_id"])
    assert planned.measurement_units == {"duration": "hh:mm:ss"}
    assert [
        (await db.get(Exercise, row["exercise_id"])).name for row in strength
    ] == lifts
    sets = await db.execute(
        select(SessionSet.workout_exercise_id, SessionSet.set_number).where(
            SessionSet.session_id == session.id
        )
    )
    assert sorted(sets) == sorted(
        (row["workout_exercise_id"], number) for row in strength for number in (1, 2)
    )


async def started_prescriptions(client, sessions, program_url, name):
    workouts = []
    for path in workout_links(await client.get(program_url)):
        started = await client.post(f"{path}/start")
        assert started.status_code == 303
        url = started.headers["location"]
        async with sessions() as db:
            session = await db.get(WorkoutSession, url.rsplit("/", 1)[-1])
            workout = await db.get(Workout, session.workout_id)
            if name == "Walk and Build":
                await check_walk_and_build(db, session, workout)
            # Each copy has its own occurrence IDs.
            rows = [
                {
                    key: value
                    for key, value in row.items()
                    if key != "workout_exercise_id"
                }
                for row in [
                    *session.prescription,
                    *(
                        choice
                        for group in (session.pending_choices or {}).values()
                        for choice in group
                    ),
                ]
            ]
            workouts.append((workout.day_number, workout.name, rows))
        assert (await client.post(f"{url}/finish")).status_code == 303
    return workouts


async def test_sample_and_followed_workouts_start_with_the_same_ordered_prescriptions(
    anonymous_client, seeded_programs
):
    client = anonymous_client
    _, sessions = seeded_programs
    await client.get("/auth/login", follow_redirects=True)
    samples = program_links(await client.get("/programs"))
    async with sessions() as db:
        listings = dict(
            (await db.execute(select(OfficialProgram.name, OfficialProgram.id))).all()
        )
    assert samples.keys() | {"Tendon Health"} == listings.keys()
    for name, sample in samples.items():
        followed = await client.post(f"/discover/programs/{listings[name]}/follow")
        assert followed.status_code == 303
        copy = followed.headers["location"]
        assert sample != copy
        seeded = await started_prescriptions(client, sessions, sample, name)
        assert seeded == await started_prescriptions(client, sessions, copy, name)
        if name == "Walk and Build":
            assert [(day, workout) for day, workout, _ in seeded] == [
                (1, "Outdoor Walk"),
                (2, "Walk and Bodyweight Strength"),
            ]


async def test_sample_requires_exact_catalog_name_even_with_official_fallback(
    anonymous_client, seeded_programs
):
    database_url, sessions = seeded_programs
    await anonymous_client.get("/auth/login", follow_redirects=True)
    programs = program_links(await anonymous_client.get("/programs"))
    sample = programs.pop("Walk and Build")
    async with sessions.begin() as db:
        await db.delete(await db.get(Program, sample.rsplit("/", 1)[-1]))
        walk = await db.scalar(
            select(Exercise).where(Exercise.name == "Outdoor Walking")
        )
        walk.name = "Outdoor Walking (Official)"

    failed = run_seed_programs(database_url)
    assert failed.returncode == 1
    assert "Seed the exercise catalog first. Missing: Outdoor Walking" in failed.stderr
    assert program_links(await anonymous_client.get("/programs")) == programs

    async with sessions.begin() as db:
        (await db.get(Exercise, walk.id)).name = "Outdoor Walking"
    reseed_programs(database_url)
    assert (
        program_links(await anonymous_client.get("/programs"))["Walk and Build"]
        == sample
    )
    first, _ = workout_links(await anonymous_client.get(sample))
    assert (
        f'href="/discover/exercises/{walk.id}"'
        in (await anonymous_client.get(first)).text
    )


async def test_reseeding_preserves_edited_walk_and_finished_cardio_result(
    anonymous_client, seeded_programs
):
    client = anonymous_client
    database_url, sessions = seeded_programs
    await client.get("/auth/login", follow_redirects=True)
    programs = program_links(await client.get("/programs"))
    program = programs["Walk and Build"]
    paths = workout_links(await client.get(program))
    started = await client.post(f"{paths[0]}/start")
    url = started.headers["location"]
    session_id = url.rsplit("/", 1)[-1]
    async with sessions() as db:
        original = await db.get(WorkoutSession, session_id)
        (walk,) = original.prescription
    occurrence_id = walk["workout_exercise_id"]
    logged = await client.post(
        f"{url}/cardio/{occurrence_id}/log", data={"duration": "1100"}
    )
    assert logged.status_code == 200
    assert (await client.post(f"{url}/finish")).status_code == 303
    edited = await client.post(
        f"{paths[0]}/exercises",
        data={
            "edit_id": occurrence_id,
            "exercise_id": walk["exercise_id"],
            "duration": "00:25:00",
        },
    )
    assert edited.status_code == 303
    async with sessions() as db:
        finished = await db.get(WorkoutSession, session_id)
        assert finished.is_finished

    reseed_programs(database_url)

    assert program_links(await client.get("/programs")) == programs
    assert workout_links(await client.get(program)) == paths
    async with sessions() as db:
        planned = await db.get(WorkoutExercise, occurrence_id)
        assert planned.workout_id == original.workout_id
        assert planned.targets == {"duration": 1500}
        saved = (await db.scalars(select(WorkoutSession))).one()
        assert saved.id == session_id
        assert saved.workout_id == original.workout_id
        assert saved.program_run_id == original.program_run_id
        assert saved.finished_at == finished.finished_at
        assert saved.prescription == original.prescription
        result = await db.get(CardioResult, (session_id, occurrence_id))
        assert result.duration_seconds == 1100


async def test_reseeding_preserves_edited_workout_and_archived_program_for_owner_only(
    anonymous_client, seeded_programs, login_as
):
    database_url, sessions = seeded_programs
    await anonymous_client.get("/auth/login", follow_redirects=True)
    initial = program_links(await anonymous_client.get("/programs"))
    full_body_link = initial["Full Body A/B"]
    full_body = await anonymous_client.get(full_body_link)
    workout_link = workout_links(full_body)[0]
    workout = await anonymous_client.get(workout_link)
    removal = re.search(
        rf'action="({workout_link}/exercises/[a-f0-9-]+/delete)"', workout.text
    )
    assert removal
    started = await anonymous_client.post(f"{workout_link}/start")
    assert started.status_code == 303
    session_link = started.headers["location"]
    assert (await anonymous_client.post(removal.group(1))).status_code == 303

    archived_link = initial["Upper / Lower"]
    assert (await anonymous_client.post(f"{archived_link}/archive")).status_code == 303

    reseed_programs(database_url)
    active = program_links(await anonymous_client.get("/programs"))
    assert active == {
        name: link for name, link in initial.items() if link != archived_link
    }
    archived = program_links(await anonymous_client.get("/programs/archived"))
    assert archived == {"Upper / Lower": archived_link}
    assert "Barbell Squat" not in (await anonymous_client.get(workout_link)).text
    assert "Barbell Squat" in (await anonymous_client.get(session_link)).text
    assert (await anonymous_client.post(f"{workout_link}/start")).headers[
        "location"
    ] == session_link

    async with sessions.begin() as session:
        visitor = User(google_id="google-visitor", email="visitor@example.test")
        session.add(visitor)
    login_as(anonymous_client, visitor.id)
    assert program_links(await anonymous_client.get("/programs")) == {}
    assert (await anonymous_client.get(full_body_link)).status_code == 404
    assert (await anonymous_client.get(workout_link)).status_code == 404


async def test_official_guidance_from_discovery_to_follow(
    anonymous_client, seeded_programs
):
    expected = {
        # Training goals, Experience level, weekly frequency, Recommended rest days
        "mentzer-inspired": (("muscle-growth",), "advanced", (2, 2), 2),
        "full-body-ab": (("strength", "general-fitness"), "beginner", (2, 3), None),
        "upper-lower": (("strength", "muscle-growth"), "intermediate", (4, 4), None),
        "push-pull-legs": (("muscle-growth",), "intermediate", (3, 3), None),
        "everyday-strength": (
            ("strength", "general-fitness"),
            "beginner",
            (2, 2),
            None,
        ),
        "walk-and-build": (("endurance", "general-fitness"), "beginner", (2, 2), None),
        "core-and-balance": (("general-fitness", "mobility"), "beginner", (2, 2), None),
        "beginner-5x5": (("strength",), "beginner", (3, 3), None),
        "classic-body-part-split": (("muscle-growth",), "beginner", (5, 5), None),
        "power-hypertrophy-upper-lower": (
            ("strength", "muscle-growth"),
            "intermediate",
            (4, 4),
            None,
        ),
    }
    assert {template.key for template in PROGRAMS} == expected.keys()
    client = anonymous_client
    _, sessions = seeded_programs
    await client.get("/auth/login", follow_redirects=True)
    samples = program_links(await client.get("/programs"))
    async with sessions() as db:
        listings = await ProgramCatalog(db).discover()
    official = {item.id: item for item in listings if item.source == "official"}
    assert official.keys() == expected.keys() | {"tendon-health"}

    discover = await client.get("/discover/programs")
    assert discover.status_code == 200
    cards = dict(
        re.findall(
            r'href="/discover/programs/([^"]+)"(.*?)</a>', compact_html(discover.text)
        )
    )
    assert cards.keys() == expected.keys() | {"tendon-health"}
    for template in PROGRAMS:
        key = template.key
        goals, experience, frequency, rest_days = expected[key]
        listing = official[key]
        assert listing.goals == goals, key
        assert listing.experience == experience, key
        assert listing.weekly_frequency == frequency, key
        low, high = frequency
        count = str(low) if low == high else f"{low}–{high}"
        assert f">{count} sessions per week</span>" in cards[key], key
        assert f">{count}× / week</span>" in cards[key], key

        path = f"/discover/programs/{key}"
        preview = await client.get(path)
        assert preview.status_code == 200
        html = unescape(compact_html(preview.text))
        assert template.progression in html, key
        if rest_days is None:
            assert "Recommended rest days" not in html, key
            assert "No rest delay" in html, key
        else:
            assert f"Recommended rest days: {rest_days}</p>" in html, key

        followed = await client.post(f"{path}/follow")
        assert followed.status_code == 303
        async with sessions() as db:
            sample = await db.get(Program, samples[template.name].split("/")[-1])
            copy = await db.get(Program, followed.headers["location"].split("/")[-1])
            assert sample.rest_days == rest_days, key
            assert sample.progression == template.progression, key
            assert copy.source_listing_id == key
            assert copy.progression == template.progression, key
            assert copy.rest_days == rest_days, key


@pytest.mark.parametrize(
    ("program", "covers", "workout", "revision", "cover"),
    [
        ("push-pull-legs", [5, 5, 0, 1], "push-pull-legs-3", 2, 1),
        ("tendon-health", [4, 2, 3, 1, 4, 0, 5], "tendon-knee", 1, 2),
    ],
)
async def test_official_covers_follow_the_preview(
    anonymous_client, seeded_programs, program, covers, workout, revision, cover
):
    client = anonymous_client
    await client.get("/auth/login", follow_redirects=True)
    path = f"/discover/programs/{program}"
    assert f"--art:var(--cover-{covers[0]})" in (await client.get(path)).text
    followed = await client.post(f"{path}/follow", follow_redirects=True)
    assert re.findall(r"--art:var\(--cover-(\d)\)", followed.text) == list(
        map(str, covers)
    )

    path = f"/discover/workouts/{workout}"
    assert f"--art:var(--cover-{cover})" in (await client.get(path)).text
    copied = await client.post(
        f"{path}/copy", data={"revision": revision}, follow_redirects=True
    )
    assert f"--art:var(--cover-{cover})" in copied.text


async def test_official_cover_defaults_respect_explicit_zero(client, db_session):
    day = {"name": "First day", "cover": 0, "exercises": []}
    program = OfficialProgram(
        id="full-body-ab",
        name="Full body",
        description="",
        progression="",
        workouts=[day],
    )
    listing = WorkoutListing(
        id="full-body-ab-1", snapshot={"display_name": "Chan Flex", "workouts": [day]}
    )
    db_session.add_all([program, listing])
    await db_session.commit()
    path = f"/discover/programs/{program.id}/follow"
    followed = await client.post(path, follow_redirects=True)
    assert re.findall(r"--art:var\(--cover-(\d)\)", followed.text) == ["2", "0"]
    personal = await db_session.get(Program, followed.url.path.split("/")[-1])
    personal.cover = 0
    await db_session.commit()
    reopened = await client.post(path, follow_redirects=True)
    assert re.findall(r"--art:var\(--cover-(\d)\)", reopened.text) == ["0", "0"]

    path = f"/discover/workouts/{listing.id}"
    assert "--art:var(--cover-0)" in (await client.get(path)).text
    copied = await client.post(
        f"{path}/copy", data={"revision": "1"}, follow_redirects=True
    )
    assert "--art:var(--cover-0)" in copied.text


async def test_official_previews_are_available_without_personal_copies(
    anonymous_client, seeded_programs, login_as
):
    paths = {
        "/discover/programs/tendon-health": (
            "Tendon Health",
            "Knee Tendon Conditioning",
            "Achilles Tendon Conditioning",
            "Shoulder Tendon Conditioning",
            "Elbow and Forearm Tendon Conditioning",
            "Upper Body Tendon Conditioning",
            "Lower Body Tendon Conditioning",
        ),
        "/discover/programs/mentzer-inspired": (
            "Mentzer-Inspired Low Volume",
            "Low Volume Upper",
            "Low Volume Lower",
        ),
        "/discover/programs/full-body-ab": (
            "Full Body A/B",
            "Full Body A · Squat and Bench",
            "Full Body B · Hinge and Press",
        ),
        "/discover/programs/upper-lower": (
            "Upper / Lower",
            "Upper · Bench and Row",
            "Lower · Squat and Hinge",
        ),
        "/discover/programs/push-pull-legs": (
            "Push / Pull / Legs",
            "Push · Chest and Shoulders",
            "Pull · Back and Biceps",
            "Legs · Squats and Hinges",
        ),
        "/discover/programs/everyday-strength": (
            "Everyday Strength",
            "Squat, Push and Pull",
            "Hinge, Step and Press",
        ),
        "/discover/programs/walk-and-build": (
            "Walk and Build",
            "Outdoor Walk",
            "Walk and Bodyweight Strength",
        ),
        "/discover/programs/core-and-balance": (
            "Core and Balance",
            "Floor-Based Core",
            "Squats, Steps and Balance",
        ),
        "/discover/programs/beginner-5x5": (
            "Beginner 5×5",
            "5×5 A · Bench and Row",
            "5×5 B · Overhead Press and Deadlift",
        ),
        "/discover/programs/classic-body-part-split": (
            "Classic Body-Part Split",
            "Chest Presses and Flyes",
            "Back Rows and Pulldowns",
            "Legs · Quads and Hamstrings",
            "Shoulder Press and Raises",
            "Arms · Biceps and Triceps",
        ),
        "/discover/programs/power-hypertrophy-upper-lower": (
            "Power / Hypertrophy Upper / Lower",
            "Upper Power",
            "Lower Power",
            "Upper Hypertrophy",
            "Lower Hypertrophy",
        ),
    }
    assert (await anonymous_client.get("/discover")).status_code == 403
    assert (await anonymous_client.get("/discover/programs")).status_code == 403
    for path in paths:
        assert (await anonymous_client.get(path)).status_code == 403

    database_url, sessions = seeded_programs
    await anonymous_client.get("/auth/login", follow_redirects=True)
    owner_programs = program_links(await anonymous_client.get("/programs"))
    private_url = owner_programs["Mentzer-Inspired Low Volume"]
    workout_url = workout_links(await anonymous_client.get(private_url))[0]
    async with sessions.begin() as session:
        local_workout = await session.get(Workout, workout_url.rsplit("/", 1)[-1])
        local_workout.notes = "Private note that must stay with Local Developer"
        visitor = User(google_id="new-account", email="new@example.test")
        session.add(visitor)
    rerun = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": database_url, "ENV": "production"},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert rerun.returncode == 0, rerun.stdout + rerun.stderr

    assert local_workout.notes in (await anonymous_client.get(workout_url)).text
    for account in ("Local Developer", "New Account"):
        if account == "New Account":
            login_as(anonymous_client, visitor.id)
            assert program_links(await anonymous_client.get("/programs")) == {}
            assert (await anonymous_client.get(private_url)).status_code == 404
            assert (await anonymous_client.get(workout_url)).status_code == 404

        listings = await anonymous_client.get("/discover/programs")
        assert listings.status_code == 200
        assert (
            set(re.findall(r'href="(/discover/programs/[^"]+)"', listings.text))
            == paths.keys()
        )
        for path, (name, *workouts) in paths.items():
            preview = await anonymous_client.get(path)
            assert preview.status_code == 200
            assert name in compact_html(preview.text)
            assert "Chan Flex" in compact_html(preview.text)
            assert "Progression" in compact_html(preview.text)
            assert local_workout.notes not in compact_html(preview.text)
            headings = re.findall(
                r">Workout</span>(\d+)</span><span[^>]*>([^<]+)</span>",
                unescape(compact_html(preview.text)),
            )
            assert headings == [
                (f"{i:02}", label) for i, label in enumerate(workouts, 1)
            ]
            assert (await anonymous_client.post(path)).status_code == 405

    preview = await anonymous_client.get("/discover/programs/mentzer-inspired")
    assert "Recommended rest days: 2" in compact_html(preview.text)
    assert compact_html(preview.text).index("Dumbbell Bench Press") < compact_html(
        preview.text
    ).index("Lat Pulldown")
    assert "1 × 8 reps" in compact_html(preview.text)
    assert "180s rest" in compact_html(preview.text)
    assert "Warm up with progressively heavier sets" in compact_html(preview.text)


async def test_official_provisioning_recovers_from_a_partial_sqlite_upgrade(
    programs_before_holds,
):
    database_url, sessions = programs_before_holds
    downgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "downgrade", "20261216_official_programs"],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": database_url},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert downgrade.returncode == 0, downgrade.stdout + downgrade.stderr
    async with sessions.begin() as session:
        # Simulate the table and one listing surviving an interrupted upgrade.
        await session.execute(
            text("UPDATE alembic_version SET version_num = '20261216_program_runs'")
        )
        await session.execute(
            text("DELETE FROM official_programs WHERE id != 'full-body-ab'")
        )
        original_workouts = await session.scalar(
            text("SELECT workouts FROM official_programs WHERE id = 'full-body-ab'")
        )

    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": database_url},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    async with sessions() as session:
        assert set(await session.scalars(select(OfficialProgram.id))) == {
            "tendon-health",
            "mentzer-inspired",
            "full-body-ab",
            "upper-lower",
            "push-pull-legs",
            "everyday-strength",
            "walk-and-build",
            "core-and-balance",
            "beginner-5x5",
            "classic-body-part-split",
            "power-hypertrophy-upper-lower",
        }
        listing = await session.get(OfficialProgram, "full-body-ab")
        assert listing.revision == 3
        prior, renamed_from = listing.revisions
        assert renamed_from["revision"] == 2
        assert prior["revision"] == 1
        assert prior["snapshot"]["workouts"] == json.loads(original_workouts)
        assert (
            await session.scalar(text("SELECT version_num FROM alembic_version"))
            == "20261231_session_undo"
        )


async def test_official_preview_keeps_repeated_cardio_occurrences_and_notes(
    anonymous_client, seeded_programs, login_as
):
    _, sessions = seeded_programs
    async with sessions.begin() as session:
        visitor = User(google_id="cardio-preview", email="cardio@example.test")
        session.add(visitor)
        session.add(
            OfficialProgram(
                id="mixed-preview",
                name="Mixed Preview",
                description="Mixed training",
                progression="Keep the pace steady.",
                workouts=[
                    {
                        "name": "Intervals",
                        "notes": "Warm up before the first interval.",
                        "exercises": [
                            {
                                "name": "Treadmill Walking",
                                "targets": {
                                    "duration": 120,
                                    "distance": 0.3,
                                    "incline": 4,
                                },
                                "measurement_units": {
                                    "duration": "hh:mm:ss",
                                    "distance": "km",
                                    "incline": "%",
                                },
                                "notes": "First interval",
                            },
                            {
                                "name": "Treadmill Walking",
                                "targets": {"duration": 60},
                                "measurement_units": {"duration": "hh:mm:ss"},
                                "notes": "Second interval",
                            },
                        ],
                    }
                ],
            )
        )
    login_as(anonymous_client, visitor.id)
    preview = await anonymous_client.get("/discover/programs/mixed-preview")
    assert preview.status_code == 200
    assert preview.text.count("Treadmill Walking") == 2
    assert preview.text.index("First interval") < preview.text.index("Second interval")
    for value in ("2:00", "1:00", "0.3 km", "4%", "Warm up before the first interval."):
        assert value in preview.text
    assert "Start Workout" not in preview.text
    assert "Last cardio result" not in preview.text
    for equipment, visible in (("dumbbell", False), ("machine", True)):
        discover = await anonymous_client.get(
            "/discover/programs", params={"equipment": equipment}
        )
        assert ("/discover/programs/mixed-preview" in discover.text) == visible


async def test_discover_filters_published_programs(anonymous_client, seeded_programs):
    await anonymous_client.get("/auth/login", follow_redirects=True)

    unfiltered = await anonymous_client.get("/discover/programs?archived=true")
    canonical = await anonymous_client.get("/discover/programs")
    assert unfiltered.text == canonical.text
    assert "Clear filters" not in unfiltered.text
    filtered = await anonymous_client.get(
        "/discover/programs?archived=true&search=body"
    )
    canonical_filtered = await anonymous_client.get("/discover/programs?search=body")
    assert filtered.text == canonical_filtered.text
    assert 'href="/discover/programs">Clear filters' in compact_html(filtered.text)

    async def listings(**filters):
        response = await anonymous_client.get("/discover/programs", params=filters)
        assert response.status_code == 200
        return set(
            re.findall(r'href="/discover/programs/([a-z0-9-]+)[?"]', response.text)
        )

    assert await listings(
        search="  cHaN fLeX ",
        source="official",
        goal=["mobility", "strength"],
        experience="beginner",
        frequency=3,
        duration="open-ended",
    ) == {"full-body-ab", "beginner-5x5"}
    assert await listings(search="nonconsecutive", frequency=2) == {
        "full-body-ab",
        "everyday-strength",
    }
    assert await listings(search="full body", frequency=3) == {"full-body-ab"}
    assert await listings(search="full body", frequency=4) == set()
    assert await listings(frequency=4) == {
        "upper-lower",
        "power-hypertrophy-upper-lower",
    }
    assert await listings(search="upper / lower", frequency=2) == set()
    assert await listings(frequency=2) == {
        "full-body-ab",
        "mentzer-inspired",
        "everyday-strength",
        "walk-and-build",
        "core-and-balance",
    }
    assert await listings(frequency=3) == {
        "full-body-ab",
        "push-pull-legs",
        "beginner-5x5",
    }
    assert await listings(source="community") == set()
    assert await listings(duration=12) == set()
    assert await listings(equipment=["barbell", "dumbbell"]) == {"beginner-5x5"}
    assert await listings(equipment=["barbell", "dumbbell", "cable", "machine"]) == {
        "tendon-health",
        "full-body-ab",
        "mentzer-inspired",
        "push-pull-legs",
        "upper-lower",
        "beginner-5x5",
        "classic-body-part-split",
        "power-hypertrophy-upper-lower",
    }

    _, sessions = seeded_programs
    async with sessions.begin() as session:
        session.add(
            OfficialProgram(
                id="fixed-duration",
                name="Fixed duration",
                description="A published six-week plan.",
                progression="Repeat the workout.",
                duration_weeks=6,
                workouts=[
                    {
                        "name": "Training",
                        "exercises": [
                            {"name": "Barbell Row", "equipment": "dumbbell"},
                            {"name": "Barbell Row", "equipment": "dumbbell"},
                        ],
                    }
                ],
            )
        )
    assert await listings(duration=6, equipment="dumbbell") == {"fixed-duration"}
    assert await listings(duration=6, equipment="barbell") == set()
    assert await listings(duration="open-ended") == {
        "tendon-health",
        "full-body-ab",
        "mentzer-inspired",
        "push-pull-legs",
        "upper-lower",
        "everyday-strength",
        "walk-and-build",
        "core-and-balance",
        "beginner-5x5",
        "classic-body-part-split",
        "power-hypertrophy-upper-lower",
    }


async def test_saved_programs_are_private_and_independent_of_personal_programs(
    anonymous_client, seeded_programs, login_as
):
    _, sessions = seeded_programs
    async with sessions.begin() as session:
        visitor = User(google_id="bookmark-visitor", email="bookmark@example.test")
        session.add(visitor)
    client = anonymous_client
    preview = "/discover/programs/full-body-ab"
    saved = "/programs/saved"
    for path in (
        "/programs",
        "/programs/mine",
        "/programs/archived",
        saved,
        "/programs/published",
        "/discover/programs",
        "/discover/workouts",
        "/discover/exercises",
        preview,
        "/exercises",
    ):
        assert (await client.get(path)).status_code == 403
    assert (await client.post(f"{preview}/save")).status_code == 403

    await client.get("/auth/login", follow_redirects=True)
    owner_programs = program_links(await client.get("/programs"))
    archived_link = owner_programs.pop("Upper / Lower")
    assert (await client.post(f"{archived_link}/archive")).status_code == 303
    active_link = owner_programs["Full Body A/B"]
    for path in ("/programs", "/programs/mine"):
        page = await client.get(path)
        assert page.status_code == 200
        assert f'href="{active_link}"' in page.text
    assert "No saved Programs yet" in (await client.get(saved)).text
    for _ in range(2):
        response = await client.post(f"{preview}/save?search=body&frequency=2")
        assert response.status_code == 303
        assert response.headers["location"] == f"{preview}?search=body&frequency=2"
    saved_link = f"{preview}?from_saved=true"
    bookmarks = await client.get(saved)
    assert bookmarks.status_code == 200
    assert bookmarks.text.count(f'href="{saved_link}"') == 1
    archived_programs = await client.get("/programs/archived")
    assert archived_programs.status_code == 200
    assert f'href="{archived_link}"' in archived_programs.text
    assert 'href="/programs/saved"' in archived_programs.text
    archived_view = await client.get(f"{saved}?archived=true")
    assert 'href="/discover/programs"' in archived_view.text
    assert f'href="{preview}?from_saved=true"' in archived_view.text
    archived_detail = await client.get(f"{preview}?from_saved=true&archived=true")
    assert f'href="{saved}">Saved</a>' in compact_html(archived_detail.text)
    assert program_links(await client.get("/programs")) == owner_programs

    await client.post("/auth/logout")
    assert (await client.get(saved)).status_code == 403
    login_as(client, visitor.id)
    bookmarks = await client.get(saved)
    assert bookmarks.status_code == 200
    assert "No saved Programs yet" in bookmarks.text
    assert f'href="{saved_link}"' not in bookmarks.text
    for path in ("/programs", "/programs/mine", "/programs/archived"):
        page = await client.get(path)
        assert page.status_code == 200
        for link in (*owner_programs.values(), archived_link):
            assert f'href="{link}"' not in page.text
    for _ in range(2):
        assert (await client.post(f"{preview}/unsave")).status_code == 303

    await client.post("/auth/logout")
    client.cookies.clear()  # Remove the synthetic visitor cookie from login_as.
    await client.get("/auth/login", follow_redirects=True)
    assert f'href="{preview}?from_saved=true"' in (await client.get(saved)).text
    async with sessions.begin() as session:
        listing = await session.get(OfficialProgram, "full-body-ab")
        listing.name = "Full Body A/B Updated"
    current = await client.get(f"{preview}?from_saved=true")
    assert "Full Body A/B Updated</h1>" in compact_html(current.text)
    for _ in range(2):
        response = await client.post(f"{preview}/unsave?from_saved=true")
        assert response.status_code == 303
        assert response.headers["location"] == f"{preview}?from_saved=true"
    assert "No saved Programs yet" in (await client.get(saved)).text
    assert program_links(await client.get("/programs")) == owner_programs


async def test_two_accounts_follow_and_edit_independently(
    anonymous_client, seeded_programs, login_as
):
    _, sessions = seeded_programs
    async with sessions.begin() as session:
        first = User(google_id="follower-one", email="follower-one@example.test")
        second = User(google_id="follower-two", email="follower-two@example.test")
        session.add_all((first, second))

    preview_url = "/discover/programs/full-body-ab"
    login_as(anonymous_client, first.id)
    preview = await anonymous_client.get(preview_url)
    assert preview.status_code == 200
    assert f'action="{preview_url}/follow"' in preview.text
    followed = await anonymous_client.post(f"{preview_url}/follow")
    assert followed.status_code == 303
    first_copy = followed.headers["location"]
    assert "Full Body A" in (await anonymous_client.get(first_copy)).text
    preview = await anonymous_client.get(preview_url)
    assert "Already following" in preview.text
    assert f'href="{first_copy}"' in preview.text
    assert f'action="{preview_url}/follow"' not in preview.text
    edit = await anonymous_client.post(
        f"{first_copy}/workouts", data={"name": "Private additional training"}
    )
    assert edit.status_code == 303
    assert (
        "Private additional training" in (await anonymous_client.get(first_copy)).text
    )

    anonymous_client.cookies.clear()
    login_as(anonymous_client, second.id)
    followed = await anonymous_client.post(f"{preview_url}/follow")
    assert followed.status_code == 303
    second_copy = followed.headers["location"]
    assert second_copy != first_copy
    assert "Full Body A" in (await anonymous_client.get(second_copy)).text
    assert (
        "Private additional training"
        not in (await anonymous_client.get(second_copy)).text
    )
    assert (
        "Private additional training"
        not in (await anonymous_client.get(preview_url)).text
    )
    assert (await anonymous_client.get(first_copy)).status_code == 404


async def test_upgrade_from_curated_catalog_before_community_merge(
    programs_before_holds,
):
    database_url, sessions = programs_before_holds
    # Catalog downgrades retain listings. Recreate the original curated head
    # with those listings present but without the community branch.
    for action, target in (
        ("downgrade", "20261216_follow_programs"),
        ("stamp", "20261216_curated_official_programs"),
        ("upgrade", "head"),
    ):
        run_migration(database_url, action, target)

    async with sessions.begin() as session:
        await session.execute(text("SELECT source_community_id FROM programs LIMIT 1"))
        await session.execute(
            text("SELECT revisions, withdrawn FROM community_programs")
        )
        await session.execute(text("SELECT 1 FROM community_reports"))
        assert (
            await session.scalar(text("SELECT count(*) FROM official_programs")) == 11
        )


def fits_setup(choices, available):
    return any(
        option.requirements is not None and option.requirements <= available
        for option in choices
    )


def assert_setup_fits(source, name, workouts, available):
    for workout in workouts:
        for position, choices in enumerate(workout.positions, start=1):
            assert fits_setup(choices, available), (
                source,
                name,
                workout.name,
                position,
                choices,
            )


@pytest.mark.parametrize(
    "available", [{"barbell", "plates", "rack", "bench"}, {"dumbbell", "bench"}]
)
async def test_every_official_position_fits_one_complete_setup(
    seeded_programs, available
):
    _, sessions = seeded_programs
    async with sessions() as db:
        listings = await ProgramCatalog(db).discover()
        programs = (await db.scalars(select(Program))).all()
        samples = {}
        for program in programs:
            sample = await ProgramRepository(db).get_for_publication(
                program.id, program.user_id
            )
            samples[sample.name] = published_workouts(snapshot_program(sample))
    assert samples and samples.keys() | {"Tendon Health"} == {
        listing.name for listing in listings if listing.source == "official"
    }
    for listing in listings:
        if listing.source != "official":
            continue
        workouts = published_workouts(listing.snapshot)
        if listing.id == "tendon-health":
            assert_setup_fits("official", listing.name, workouts, available)
            continue
        prior = listing.revisions[0]
        assert prior["revision"] == 1 and listing.revision == len(listing.revisions) + 1
        assert [[group[0].name for group in day.positions] for day in workouts] == [
            [row["name"] for row in day["exercises"]]
            for day in prior["snapshot"]["workouts"]
        ]
        assert_setup_fits("sample", listing.name, samples[listing.name], available)
        assert_setup_fits("official", listing.name, workouts, available)
        assert [w.positions for w in samples[listing.name]] == [
            w.positions for w in workouts
        ]
        for workout in workouts:
            names = []
            for choices in workout.positions:
                options = [option.name for option in choices]
                if options[0] in {"Barbell Bench Press", "Dumbbell Bench Press"}:
                    assert set(options) == {
                        "Barbell Bench Press",
                        "Dumbbell Bench Press",
                    }
                if options[0] == "Lat Pulldown":
                    assert options[1:] == [
                        "Pull-Up",
                        "Dumbbell Pullover",
                        "Barbell Pullover",
                    ]
                if options[0] == "Chest Fly":
                    assert (
                        "Close-Grip Bench Press" in options
                        and "Dumbbell Fly" in options
                    )
                if options[0] == "Seated Cable Row":
                    assert (
                        "Underhand Barbell Row"
                        if listing.id == "classic-body-part-split"
                        else "Barbell Row"
                    ) in options
                    assert (
                        "Chest-Supported Dumbbell Row"
                        if listing.id == "push-pull-legs"
                        else "Single Arm Dumbbell Row"
                    ) in options
                for option in choices:
                    assert option.name not in names, (workout.name, option.name)
                    names.append(option.name)
                    if len(choices) > 1:
                        assert (
                            option.notes
                            and option.sets
                            and option.reps
                            and option.rest_seconds
                        )
                        if listing.id == "beginner-5x5":
                            assert option.reps == 5
                            assert option.sets == (
                                1 if "Deadlift" in option.name else 5
                            )


async def test_official_workout_names_match_programs_and_preserve_snapshots(
    seeded_programs,
):
    _, sessions = seeded_programs
    async with sessions() as db:
        for template in PROGRAMS:
            program = await db.get(OfficialProgram, template.key)
            for index, (day, expected) in enumerate(
                zip(program.workouts, template.workouts, strict=True), 1
            ):
                listing = await db.get(WorkoutListing, f"{template.key}-{index}")
                [standalone] = listing.snapshot["workouts"]
                assert standalone["name"] == day["name"] == expected.name
                if program.revision == 3:
                    old_day = program.revisions[-1]["snapshot"]["workouts"][index - 1]
                    assert day == {**old_day, "name": expected.name}
                    if day["name"] != old_day["name"]:
                        assert listing.revision == 2
                        [original] = listing.revisions
                        [old_listing] = original["workouts"]
                        assert old_listing["name"] == old_day["name"]
                        assert standalone == {**old_listing, "name": expected.name}


async def test_official_revisions_survive_migration_round_trip(programs_before_holds):
    database_url, sessions = programs_before_holds

    async def listings():
        async with sessions() as db:
            return {
                listing.id: (listing.revision, listing.snapshot, listing.revisions)
                for listing in await ProgramCatalog(db).discover()
                if listing.source == "official"
            }

    before = await listings()
    assert len(before) == 11
    run_migration(database_url, "downgrade", "20261218_requirements")
    run_migration(database_url, "upgrade", "head")
    after = await listings()
    for key, expected in before.items():
        assert after[key] == expected, key


@pytest.mark.parametrize("choice", ["keep", "adopt"])
async def test_official_upgrade_review_preserves_history(
    anonymous_client, programs_before_holds, choice
):
    client = anonymous_client
    database_url, sessions = programs_before_holds
    await client.get("/auth/login", follow_redirects=True)
    key = "beginner-5x5"
    preview = f"/discover/programs/{key}"
    async with sessions.begin() as db:
        listing = await db.get(OfficialProgram, key)
        prior = listing.revisions[0]
        assert prior["revision"] == 1 and listing.revision == len(listing.revisions) + 1
        listing.revision = 1
        listing.workouts = prior["snapshot"]["workouts"]
        listing.progression = prior["snapshot"]["progression"]
        listing.revisions = []
    assert (await client.post(f"{preview}/save")).status_code == 303
    copy = (await client.post(f"{preview}/follow")).headers["location"]
    first = workout_links(await client.get(copy))[0]
    await client.post(f"{copy}/schedule", data={"Monday": first.split("/")[-1]})
    extra = await client.post(f"{copy}/workouts", data={"name": "Private day"})
    assert extra.status_code == 303
    history = (await client.post(f"{first}/start")).headers["location"]
    active = await client.get(history)
    set_url = re.search(r'data-set-url="([^"]+)"', active.text).group(1)
    logged = await client.post(
        f"{set_url}/log", data={"weight_kg": 65, "reps_completed": 5}
    )
    assert logged.status_code == 200
    async with sessions() as db:
        session = await db.get(WorkoutSession, history.split("/")[-1])
        assert len(session.prescription) == 3 and session.program_run_id

    # SQLite can leave an added column behind after an interrupted migration.
    if choice == "keep":
        async with sessions.begin() as db:
            await db.execute(
                text("UPDATE alembic_version SET version_num = '20261218_requirements'")
            )
    else:
        run_migration(database_url, "downgrade", "20261218_requirements")
    for _ in range(2):
        run_migration(database_url, "upgrade", "head")
    assert (
        f'href="{preview}?from_saved=true"'
        in (await client.get("/programs/saved")).text
    )
    assert "Goblet Squat" in (await client.get(preview)).text
    assert "Goblet Squat" not in (await client.get(first)).text
    resume, library = (await client.get("/workouts")).text.split('<main id="content"')
    assert "Resume 5×5 A" in resume
    assert "5×5 A" not in library
    assert (await client.post(f"{first}/start")).headers["location"] == history
    assert (await client.post(f"{history}/finish")).status_code == 303
    assert (await client.post(f"{copy}/archive")).status_code == 303
    restore = f"{copy}/restore"
    form = {"listing_id": key} if choice == "keep" else {}
    review = await client.post(restore, data=form)
    assert "Review revision 3" in review.text
    assert "Cover:" not in review.text
    published, private = review.text.split("Your private edits")
    assert "Goblet Squat" in published and "Earlier value unavailable" not in published
    assert "Private day" in private.split("What adopting would change")[0]
    assert "Monday · 5×5 A" in review.text and "Adopting clears" in review.text

    def confirm(page):
        return {
            **form,
            "choice": choice,
            "review": re.search(r'name="review"\s+value="([^"]+)"', page.text).group(1),
        }

    if choice == "adopt":
        async with sessions.begin() as db:
            listing = await db.get(OfficialProgram, key)
            listing.revision = 4
        stale = await client.post(restore, data=confirm(review))
        assert stale.status_code == 409 and "Review revision 4" in stale.text
        async with sessions.begin() as db:
            plan = await db.get(Program, copy.split("/")[-1])
            plan.name = "Edited again"
            plan.cover = 4
        review = await client.post(restore, data=confirm(stale))
        assert review.status_code == 409 and "Edited again" in review.text
    assert (await client.post(restore, data=confirm(review))).status_code == 303
    detail = await client.get(copy)
    assert ("Private day" in detail.text) == (choice == "keep")
    assert ("5×5 A · Bench and Row" in detail.text) == (choice == "adopt")
    current = workout_links(detail)[0]
    assert ("Goblet Squat" in (await client.get(current)).text) == (choice == "adopt")
    result = await client.get(history)
    assert "Barbell Squat" in result.text and "65 kg" in compact_html(
        re.sub("<[^>]+>", " ", result.text)
    )
    async with sessions() as db:
        plan = await db.get(Program, copy.split("/")[-1])
        assert plan.source_revision == (1 if choice == "keep" else 4)
        assert plan.cover == (2 if choice == "keep" else 4)
        assert plan.schedule == (
            {"Monday": first.split("/")[-1]} if choice == "keep" else {}
        )
        saved = await db.get(WorkoutSession, session.id)
        assert saved.prescription == session.prescription
        assert saved.program_run_id == session.program_run_id


async def test_power_loads_survive_switching_lifts_and_training_days(
    anonymous_client, seeded_programs
):
    client = anonymous_client
    await client.get("/auth/login", follow_redirects=True)
    copy = (
        await client.post("/discover/programs/power-hypertrophy-upper-lower/follow")
    ).headers["location"]
    _, power, _, hypertrophy = workout_links(await client.get(copy))
    previous = {}
    for day, lift, weight in [
        (power, "Barbell Calf Raise", 75),
        (power, "Standing Dumbbell Calf Raise", 25),
        (hypertrophy, "Barbell Calf Raise", 55),
        (power, "Barbell Calf Raise", None),
    ]:
        url = (await client.post(f"{day}/start")).headers["location"]
        pending = await client.get(url)
        option = re.search(
            rf'id="option-name-([^"]+)"\s*>\s*<b\s*>\s*{lift}\s*<', pending.text
        ).group(1)
        data = {"option_id": option}
        if day in previous:
            data["previous_id"] = previous[day]
            data["selection_id"] = selection_id(pending.text, previous[day])
            assert f'id="exercise-{previous[day]}"' in pending.text
        chosen = await client.post(f"{url}/choose", data=data, follow_redirects=True)
        assert chosen.status_code == 200
        previous[day] = option
        if weight is None:
            assert 'placeholder="75"' in chosen.text
            assert (
                'placeholder="25"' not in chosen.text
                and 'placeholder="55"' not in chosen.text
            )
            break
        set_url = re.search(r'data-set-url="([^"]+)"', chosen.text).group(1)
        logged = await client.post(
            f"{set_url}/log", data={"weight_kg": weight, "reps_completed": 10}
        )
        assert logged.status_code == 200
        assert (await client.post(f"{url}/finish")).status_code == 303


def test_setups_reject_mixed_paths_and_extra_equipment():
    [workout] = published_workouts(
        {
            "workouts": [
                {
                    "name": "Mixed",
                    "exercises": [
                        {"name": "Barbell Row", "requirements": ["barbell", "plates"]},
                        {"name": "Dumbbell Curl", "requirements": ["dumbbell"]},
                        {
                            "name": "Pull-Up",
                            "requirements": ["pull_up_bar"],
                            "alternatives": [
                                {
                                    "name": "Dumbbell Step-Up",
                                    "requirements": ["dumbbell", "step"],
                                },
                                {"name": "Leg Press", "requirements": ["leg_press"]},
                                {
                                    "name": "Seated Cable Row",
                                    "requirements": ["cable_row"],
                                },
                                {"name": "Pull-Up", "requirements": []},
                                {"name": "Unknown"},
                            ],
                        },
                    ],
                }
            ]
        }
    )
    assert [
        fits_setup(group, {"dumbbell", "bench"}) for group in workout.positions
    ] == [False, True, False]
    assert [
        fits_setup(group, {"barbell", "plates", "rack", "bench"})
        for group in workout.positions
    ] == [True, False, False]


@pytest.mark.parametrize(
    "url", ["sqlite+aiosqlite:///unused", "postgresql+psycopg://localhost/unused"]
)
@pytest.mark.parametrize("direction", ["upgrade", "downgrade"])
def test_official_update_renders_offline_sql(url, direction):
    revisions = ["20261218_requirements", "20261218_free_weights"]
    if direction == "downgrade":
        revisions.reverse()
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "alembic",
            direction,
            ":".join(revisions),
            "--sql",
        ],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": url},
        capture_output=True,
        text=True,
        check=True,
    )
    if direction == "downgrade":
        update, drop = result.stdout.split("DROP COLUMN revisions")
        assert "UPDATE official_programs" in update and "snapshot" in update
        assert "20261218_requirements" in drop
        return
    assert result.stdout.count("UPDATE official_programs") == 10
    assert "Goblet Squat" in result.stdout and "Underhand Barbell Row" in result.stdout


async def test_official_workout_can_be_copied_independently(
    anonymous_client, seeded_programs, login_as
):
    _, sessions = seeded_programs
    async with sessions.begin() as session:
        visitor = User(google_id="official-copy", email="workout@example.test")
        session.add(visitor)
    login_as(anonymous_client, visitor.id)
    url = "/discover/workouts/full-body-ab-1"
    page = await anonymous_client.get(url)
    assert page.status_code == 200
    for value in (
        ">Official<",
        "Full Body A · Squat and Bench",
        "By Chan Flex",
        "Required equipment",
        ">or<",
        "Dumbbell",
    ):
        assert value in compact_html(page.text)
    result = await anonymous_client.post(url + "/copy", data={"revision": "2"})
    copy = result.headers["location"]
    assert copy in (await anonymous_client.get("/workouts")).text
    preview = await anonymous_client.post(
        copy + "/publish/preview", data={"display_name": "Coach"}
    )
    assert "Variation based on" in preview.text and "by Chan Flex" in compact_html(
        preview.text
    )


async def test_tendon_workouts(anonymous_client, seeded_programs):
    client = anonymous_client
    await client.get("/auth/login", follow_redirects=True)
    results = await client.get("/discover/workouts?q=Tendon&source=official")
    knee = ["Leg Extension Hold", "Wall Sit", "Spanish Squat Hold"]
    calf = [
        "Standing Calf Raise Hold",
        "Single-Leg Calf Raise Hold",
        "Dumbbell Calf Raise Hold",
    ]
    press = ["Push-Up Hold", "Wall Press Hold", "Dumbbell Bench Press Hold"]
    rotate = ["Wall External Rotation Hold", "Cable External Rotation Hold"]
    curl = ["Dumbbell Curl Hold", "Cable Curl Hold", "Self-Resisted Curl Hold"]
    routines = {
        "Knee": [knee],
        "Achilles": [calf, ["Bent-Knee Calf Raise Hold", "Seated Calf Raise Hold"]],
        "Shoulder": [press, rotate],
        "Elbow and Forearm": [
            curl,
            ["Dumbbell Wrist Extension Hold", "Self-Resisted Wrist Extension"],
            ["Dumbbell Wrist Flexion Hold", "Self-Resisted Wrist Flexion"],
        ],
        "Upper Body": [press, rotate, curl],
        "Lower Body": [knee, calf],
    }
    equipment = {
        "Leg Extension Hold": "Leg extension machine",
        "Spanish Squat Hold": "Suitable band anchor, Resistance band",
        "Dumbbell Calf Raise Hold": "Dumbbells",
        "Seated Calf Raise Hold": "Seated calf raise machine",
        "Dumbbell Bench Press Hold": "Adjustable bench, Dumbbells",
        "Cable External Rotation Hold": "Cable station, Single cable handle",
        "Dumbbell Curl Hold": "Dumbbells",
        "Cable Curl Hold": "Cable station, Single cable handle",
        "Dumbbell Wrist Extension Hold": "Dumbbells",
        "Dumbbell Wrist Flexion Hold": "Dumbbells",
    }

    def check_headings(response):
        headings = re.findall(
            r"<h2[^>]*>([^<]*Tendon Conditioning)</h2>", compact_html(response.text)
        )
        assert sorted(headings) == sorted(
            f"{area} Tendon Conditioning" for area in routines
        )

    check_headings(results)
    for setup in ("barbell", "dumbbell", "full_gym", "bodyweight", "resistance_bands"):
        filtered = await client.get(
            "/discover/workouts",
            params={"q": "Tendon", "source": "official", "setup": setup},
        )
        check_headings(filtered)
    for area, groups in routines.items():
        title = f"{area} Tendon Conditioning"
        url = "/discover/workouts/tendon-" + area.lower().replace(" ", "-")
        page = compact_html((await client.get(url + "?setup=bodyweight")).text)
        for label in (
            title,
            "By Chan Flex",
            "Fits Bodyweight setup",
            "Optional after training",
            "Every three days",
            "short of failure",
            "increase resistance slightly",
        ):
            assert label in page
        sections = re.findall(
            r'<section [^>]*aria-labelledby="position-\d+"[^>]*>(.*?)</section>', page
        )
        assert len(sections) == len(groups)
        for section, names in zip(sections, groups, strict=True):
            for option, name in zip(section.split(">or</p>"), names, strict=True):
                separate = any(
                    part in name
                    for part in (
                        "Single-Leg",
                        "External Rotation",
                        "Wrist",
                        "Cable Curl",
                        "Self-Resisted Curl",
                    )
                )
                side = " · Separate" if separate else ""
                assert f">{name}</h3>" in option
                assert f"3 × 30 seconds{side}</span>" in option
                assert "60s rest" in option
                assert "Harder:" in option and "Start:" in option
                required = equipment.get(name, "No extra equipment")
                assert f"Required equipment · {required}</p>" in option
        assert (await client.post(url + "/save")).status_code == 303
        assert title in (await client.get("/workouts/saved")).text
        plan = program_links(await client.get("/programs"))["Full Body A/B"]
        added = await client.post(
            url + "/add", data={"revision": 1, "program_id": plan.split("/")[-1]}
        )
        assert title in (await client.get(added.headers["location"])).text
        assert "Tendon Health" not in program_links(await client.get("/programs"))
        session = (await client.post(url + "/start", data={"revision": 1})).headers[
            "location"
        ]
        active = await client.get(session)
        assert title in active.text and groups[0][0] in active.text
        assert (await client.post(session + "/abandon")).status_code == 303

    # Replay an interrupted upgrade with the original bookmarks still in place.
    database_url, sessions = seeded_programs
    async with sessions.begin() as db:
        await db.execute(
            text("UPDATE alembic_version SET version_num = '20261219_saved_workouts'")
        )
    run_migration(database_url, "upgrade", "head")
    check_headings(await client.get("/workouts/saved"))


async def test_tendon_placement(anonymous_client, seeded_programs, login_as):
    from freezegun import freeze_time
    from tests.test_supplementary import save

    client = anonymous_client
    with freeze_time("2026-03-23 13:00", real_asyncio=True):
        await client.get("/auth/login", follow_redirects=True)
        plans = program_links(await client.get("/programs"))

        async def next_lifts():
            return sorted(
                re.findall(
                    'aria-label="Start next workout: ([^"]+)"',
                    (await client.get("/")).text,
                )
            )

        original = await next_lifts()
        assert len(original) == len(plans) == 10
        url = "/discover/workouts/tendon-knee"
        paths = []
        for name, every in (("Full Body A/B", 3), ("Upper / Lower", 5)):
            added = await client.post(
                url + "/add",
                data={"revision": 1, "program_id": plans[name].split("/")[-1]},
            )
            path = added.headers["location"]
            detail = compact_html((await client.get(path)).text)
            assert "Supplementary Workout</p>" in detail
            assert 'value="manual" selected' in detail
            await save(client, path, mode="days", every=every)
            paths.append(path)
        page = compact_html((await client.get(url)).text)
        for path in paths:
            assert f'action="{path}/start"' in page
        assert page.count("Due 2026-03-23") == 2

        async def finish_hold(source):
            session = (
                await client.post(source + "/start", data={"revision": 1})
            ).headers["location"]
            active = (await client.get(session)).text
            if 'data-set-url="' not in active:
                option = re.search(
                    r'id="option-name-([^"]+)"\s*>\s*<b\s*>\s*Wall Sit', active
                )[1]
                active = (
                    await client.post(
                        session + "/choose",
                        data={"option_id": option},
                        follow_redirects=True,
                    )
                ).text
            log = re.search(r'data-set-url="([^"]+)"', active)[1]
            assert (
                await client.post(log + "/log", data={"duration_seconds": 30})
            ).is_success
            assert (await client.post(session + "/finish")).status_code == 303
            return session

        standalone = await finish_hold(url)
        assert await next_lifts() == original
        assert (await client.get(url)).text.count("Due 2026-03-23") == 2
        await finish_hold(paths[1])
        page = compact_html((await client.get(url)).text)
        assert (
            "Full Body A/B · Day 3 · Knee Tendon Conditioning · Due 2026-03-23" in page
        )
        assert (
            "Upper / Lower · Day 3 · Knee Tendon Conditioning · Upcoming 2026-03-28"
            in page
        )
        assert "Standalone Session" in (await client.get(standalone)).text
        assert program_links(await client.get("/programs")) == plans

        assert await next_lifts() == original
        _, sessions = seeded_programs
        async with sessions.begin() as db:
            visitor = User(google_id="tendon-guest", email="guest@example.test")
            db.add(visitor)
        client.cookies.clear()
        login_as(client, visitor.id)
        assert (await client.get(standalone)).status_code == 404
        assert (await client.get(paths[0])).status_code == 404
        assert plans["Full Body A/B"] not in (await client.get(url)).text
        assert (
            await client.post(
                url + "/add",
                data={
                    "revision": 1,
                    "program_id": plans["Full Body A/B"].split("/")[-1],
                },
            )
        ).status_code == 404


async def test_tendon_program_preview(anonymous_client, seeded_programs):
    await anonymous_client.get("/auth/login", follow_redirects=True)
    url = "/discover/programs/tendon-health"
    for setup in ("barbell", "dumbbell", "bodyweight", "resistance_bands", "full_gym"):
        page = await anonymous_client.get(
            "/discover/programs", params={"setup": setup, "experience": "all-levels"}
        )
        assert url in page.text, setup
    preview = compact_html((await anonymous_client.get(url)).text)
    assert preview.count("Every 3 days · After Regular Workout") == 6
    assert "Wall Sit" in preview and "Spanish Squat Hold" in preview
    assert "increase resistance slightly" in preview
    assert "3 × 30 seconds" in preview and "60s rest" in preview


async def test_tendon_follow(anonymous_client, seeded_programs, login_as):
    from freezegun import freeze_time

    client = anonymous_client
    with freeze_time("2026-03-23 13:00", real_asyncio=True):
        await client.get("/auth/login", follow_redirects=True)
        url = "/discover/programs/tendon-health/follow"
        data = {
            "setup": "bodyweight",
            "routine": ["tendon-knee", "tendon-upper-body"],
            "every-tendon-upper-body": "5",
            "first-tendon-upper-body": "2026-04-04",
        }
        for invalid in (
            {"routine": "unknown"},
            {"every-tendon-knee": 0},
            {"first-tendon-knee": "bad"},
        ):
            assert (await client.post(url, data=data | invalid)).status_code == 422
        plan = (await client.post(url, data=data)).headers["location"]
        paths = workout_links(await client.get(plan))
        assert len(paths) == 6
        await client.post(url)
        for i, path in enumerate(paths):
            detail = compact_html((await client.get(path)).text)
            if i not in (0, 4):
                private = detail.split("Suggested schedule")[0]
                assert 'name="every" value="3"' in private
                assert 'value="after" selected' in private
                assert 'value="manual" selected' in detail
                continue
            assert 'value="days" selected' in detail
            assert 'value="after" selected' in detail
            assert f'name="every" value="{3 if i == 0 else 5}"' in detail
        upper = "/discover/workouts/tendon-upper-body"
        assert "Upcoming 2026-04-04" in (await client.get(upper)).text
        knee = "/discover/workouts/tendon-knee"
        assert "Due 2026-03-23" in (await client.get(knee)).text
        session = (await client.post(paths[0] + "/start")).headers["location"]
        active = (await client.get(session)).text
        assert "Wall Sit" in active
        log = re.search(r'data-set-url="([^"]+)"', active)[1]
        assert (
            await client.post(log + "/log", data={"duration_seconds": 31})
        ).is_success
        assert (await client.post(session + "/finish")).status_code == 303
        assert (await client.post(plan + "/archive")).status_code == 303
        assert (await client.post(plan + "/restore")).status_code == 303
        assert "Upcoming 2026-03-26" in (await client.get(knee)).text
        assert "Upcoming 2026-04-04" in (await client.get(upper)).text
        history = compact_html((await client.get(session)).text)
        assert "Wall Sit" in history and "31 seconds" in history
        _, sessions = seeded_programs
        async with sessions.begin() as db:
            visitor = User(
                name="Visitor", google_id="another", email="other@example.test"
            )
            db.add(visitor)
        client.cookies.clear()
        login_as(client, visitor.id)
        assert (await client.get(plan)).status_code == 404
        assert (await client.get(session)).status_code == 404
        assert paths[0] not in (await client.get(knee)).text
        assert (await client.post(url)).status_code == 303
        assert "Supplementary reminders" not in (await client.get("/")).text
