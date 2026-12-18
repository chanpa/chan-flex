import os
import re
import subprocess
import sys
from html import unescape
from pathlib import Path

import pytest
from sqlalchemy import select, text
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
    WorkoutSession,
)
from app.dependencies import get_db
from app.official_program_templates_v1 import PROGRAMS
from app.services.program_catalog import ProgramCatalog
from tests.html_helpers import compact_html

ROOT = Path(__file__).resolve().parents[1]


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


def program_links(page):
    return {
        name.strip(): link
        for link, name in re.findall(
            r'href="(/programs/[a-f0-9-]+)"[^>]*>\s*(?:<div.*?</div>\s*)?<h2[^>]*>([^<]+)',
            page.text,
            re.DOTALL,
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
            assert len(re.findall(r'href="/exercises/[a-f0-9-]+"', workout.text)) >= 1
            assert f'action="{path}/start"' in workout.text

    mentzer = await anonymous_client.get(links["Mentzer-Inspired Low Volume"])
    upper_link = workout_links(mentzer)[0]
    upper = await anonymous_client.get(upper_link)
    assert upper.text.index("Dumbbell Bench Press") < upper.text.index("Lat Pulldown")
    assert re.search(r">\s*1\s*</p>\s*<p[^>]*>\s*sets\s*</p>", upper.text)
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
                for row in session.prescription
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
    assert samples.keys() == listings.keys()
    for name, sample in samples.items():
        followed = await client.post(f"/programs/discover/{listings[name]}/follow")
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
    assert f'href="/exercises/{walk.id}"' in (await anonymous_client.get(first)).text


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
    archived = program_links(await anonymous_client.get("/programs?archived=true"))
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
    assert official.keys() == expected.keys()

    discover = await client.get("/programs/discover")
    assert discover.status_code == 200
    cards = dict(
        re.findall(
            r'href="/programs/discover/([^"]+)"(.*?)</a>', compact_html(discover.text)
        )
    )
    assert cards.keys() == expected.keys()
    for template in PROGRAMS:
        key = template.key
        goals, experience, frequency, rest_days = expected[key]
        listing = official[key]
        assert listing.goals == goals, key
        assert listing.experience == experience, key
        assert listing.weekly_frequency == frequency, key
        low, high = frequency
        count = str(low) if low == high else f"{low}–{high}"
        assert f">{count} sessions per week</p>" in cards[key], key

        path = f"/programs/discover/{key}"
        preview = await client.get(path)
        assert preview.status_code == 200
        html = unescape(compact_html(preview.text))
        assert template.progression in html, key
        if rest_days is None:
            assert "Recommended rest days" not in html, key
        else:
            assert f"Recommended rest days: {rest_days}</p>" in html, key

        followed = await client.post(f"{path}/follow")
        assert followed.status_code == 303
        async with sessions() as db:
            sample = await db.get(Program, samples[template.name].split("/")[-1])
            copy = await db.get(Program, followed.headers["location"].split("/")[-1])
            assert sample.rest_days == rest_days, key
            assert copy.source_listing_id == key
            assert copy.progression == template.progression, key
            assert copy.rest_days == rest_days, key


async def test_official_previews_are_available_without_personal_copies(
    anonymous_client, seeded_programs, login_as
):
    paths = {
        "/programs/discover/mentzer-inspired": (
            "Mentzer-Inspired Low Volume",
            "Low Volume Upper",
            "Low Volume Lower",
        ),
        "/programs/discover/full-body-ab": (
            "Full Body A/B",
            "Full Body A",
            "Full Body B",
        ),
        "/programs/discover/upper-lower": ("Upper / Lower", "Upper", "Lower"),
        "/programs/discover/push-pull-legs": (
            "Push / Pull / Legs",
            "Push",
            "Pull",
            "Legs",
        ),
        "/programs/discover/everyday-strength": (
            "Everyday Strength",
            "Squat, Push and Pull",
            "Hinge, Step and Press",
        ),
        "/programs/discover/walk-and-build": (
            "Walk and Build",
            "Outdoor Walk",
            "Walk and Bodyweight Strength",
        ),
        "/programs/discover/core-and-balance": (
            "Core and Balance",
            "Floor-Based Core",
            "Standing Control",
        ),
        "/programs/discover/beginner-5x5": (
            "Beginner 5×5",
            "5×5 A",
            "5×5 B",
        ),
        "/programs/discover/classic-body-part-split": (
            "Classic Body-Part Split",
            "Chest",
            "Back",
            "Legs",
            "Shoulders",
            "Arms",
        ),
        "/programs/discover/power-hypertrophy-upper-lower": (
            "Power / Hypertrophy Upper / Lower",
            "Upper Power",
            "Lower Power",
            "Upper Hypertrophy",
            "Lower Hypertrophy",
        ),
    }
    assert (await anonymous_client.get("/programs/discover")).status_code == 403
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

        listings = await anonymous_client.get("/programs/discover")
        assert listings.status_code == 200
        assert (
            set(re.findall(r'href="(/programs/discover/[^"]+)"', listings.text))
            == paths.keys()
        )
        for path, (name, *workouts) in paths.items():
            preview = await anonymous_client.get(path)
            assert preview.status_code == 200
            assert name in compact_html(preview.text)
            assert "Chan Flex" in compact_html(preview.text)
            assert "Progression" in compact_html(preview.text)
            assert local_workout.notes not in compact_html(preview.text)
            assert [
                compact_html(preview.text).index(f"{i}. {label}</h2>")
                for i, label in enumerate(workouts, 1)
            ] == sorted(
                compact_html(preview.text).index(f"{i}. {label}</h2>")
                for i, label in enumerate(workouts, 1)
            )
            assert (await anonymous_client.post(path)).status_code == 405

    preview = await anonymous_client.get("/programs/discover/mentzer-inspired")
    assert "Recommended rest days: 2" in compact_html(preview.text)
    assert compact_html(preview.text).index("Dumbbell Bench Press") < compact_html(
        preview.text
    ).index("Lat Pulldown")
    assert "1 set × 8 reps" in compact_html(preview.text)
    assert "180s rest" in compact_html(preview.text)
    assert "Warm up with progressively heavier sets" in compact_html(preview.text)


async def test_official_provisioning_recovers_from_a_partial_sqlite_upgrade(
    seeded_programs,
):
    database_url, sessions = seeded_programs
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
        assert (
            await session.scalar(
                text("SELECT workouts FROM official_programs WHERE id = 'full-body-ab'")
            )
            == original_workouts
        )
        assert (
            await session.scalar(text("SELECT version_num FROM alembic_version"))
            == "20261218_requirements"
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
    preview = await anonymous_client.get("/programs/discover/mixed-preview")
    assert preview.status_code == 200
    assert preview.text.count("Treadmill Walking") == 2
    assert preview.text.index("First interval") < preview.text.index("Second interval")
    for value in ("2:00", "1:00", "0.3 km", "4%", "Warm up before the first interval."):
        assert value in preview.text
    assert "Start Workout" not in preview.text
    assert "Last cardio result" not in preview.text
    for equipment, visible in (("dumbbell", False), ("machine", True)):
        discover = await anonymous_client.get(
            "/programs/discover", params={"equipment": equipment}
        )
        assert ("/programs/discover/mixed-preview" in discover.text) == visible


async def test_discover_filters_published_programs(anonymous_client, seeded_programs):
    await anonymous_client.get("/auth/login", follow_redirects=True)

    unfiltered = await anonymous_client.get("/programs/discover?archived=true")
    canonical = await anonymous_client.get("/programs/discover")
    assert unfiltered.text == canonical.text
    assert "Clear filters" not in unfiltered.text
    filtered = await anonymous_client.get(
        "/programs/discover?archived=true&search=body"
    )
    canonical_filtered = await anonymous_client.get("/programs/discover?search=body")
    assert filtered.text == canonical_filtered.text
    assert 'href="/programs/discover">Clear filters' in compact_html(filtered.text)

    async def listings(**filters):
        response = await anonymous_client.get("/programs/discover", params=filters)
        assert response.status_code == 200
        return set(
            re.findall(r'href="/programs/discover/([a-z0-9-]+)[?"]', response.text)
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
    preview = "/programs/discover/full-body-ab"
    saved = "/programs/saved"
    assert (await client.get(saved)).status_code == 403
    assert (await client.post(f"{preview}/save")).status_code == 403

    await client.get("/auth/login", follow_redirects=True)
    owner_programs = program_links(await client.get("/programs"))
    assert "No saved Programs yet" in (await client.get(saved)).text
    for _ in range(2):
        response = await client.post(f"{preview}/save?search=body&frequency=2")
        assert response.status_code == 303
        assert response.headers["location"] == f"{preview}?search=body&frequency=2"
    assert (await client.get(saved)).text.count(
        f'href="{preview}?from_saved=true"'
    ) == 1
    archived_programs = await client.get("/programs?archived=true")
    assert 'href="/programs/saved"' in archived_programs.text
    archived_view = await client.get(f"{saved}?archived=true")
    assert 'href="/programs/discover"' in archived_view.text
    assert f'href="{preview}?from_saved=true"' in archived_view.text
    archived_detail = await client.get(f"{preview}?from_saved=true&archived=true")
    assert f'href="{saved}">Saved for later' in compact_html(archived_detail.text)
    assert program_links(await client.get("/programs")) == owner_programs

    await client.post("/auth/logout")
    assert (await client.get(saved)).status_code == 403
    login_as(client, visitor.id)
    assert "No saved Programs yet" in (await client.get(saved)).text
    for _ in range(2):
        assert (await client.post(f"{preview}/unsave")).status_code == 303
    assert program_links(await client.get("/programs")) == {}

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

    preview_url = "/programs/discover/full-body-ab"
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


async def test_upgrade_from_curated_catalog_before_community_merge(seeded_programs):
    database_url, sessions = seeded_programs
    # Catalog downgrades retain listings. Recreate the original curated head
    # with those listings present but without the community branch.
    for action, target in (
        ("downgrade", "20261216_follow_programs"),
        ("stamp", "20261216_curated_official_programs"),
        ("upgrade", "head"),
    ):
        subprocess.run(
            [sys.executable, "-m", "alembic", action, target],
            cwd=ROOT,
            env={**os.environ, "DATABASE_URL": database_url},
            check=True,
            timeout=30,
        )

    async with sessions.begin() as session:
        await session.execute(text("SELECT source_community_id FROM programs LIMIT 1"))
        await session.execute(
            text("SELECT revisions, withdrawn FROM community_programs")
        )
        await session.execute(text("SELECT 1 FROM community_reports"))
        assert (
            await session.scalar(text("SELECT count(*) FROM official_programs")) == 10
        )
