import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.models import User
from app.dependencies import get_db

ROOT = Path(__file__).resolve().parents[1]


def reseed_programs(database_url):
    result = subprocess.run(
        [sys.executable, "-m", "seed_programs"],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": database_url, "ENV": "dev"},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.fixture
async def seeded_programs(tmp_path, app, monkeypatch):
    monkeypatch.setenv("ENV", "dev")
    monkeypatch.setenv("AUTH_PROVIDER", "local")
    for entry in ("alembic", "alembic.ini", "scripts"):
        (tmp_path / entry).symlink_to(ROOT / entry)

    database = tmp_path / "chanflex.db"
    env = {**os.environ, "PYTHONPATH": str(ROOT), "UV_PROJECT": str(ROOT)}
    env.pop("DATABASE_URL", None)
    reset = subprocess.run(
        ["make", "-f", str(ROOT / "Makefile"), "reset"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert reset.returncode == 0, reset.stdout + reset.stderr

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
            assert len(re.findall(r'href="/exercises/[a-f0-9-]+"', workout.text)) >= 4
            assert f'action="{path}/start"' in workout.text

    mentzer = await anonymous_client.get(links["Mentzer-Inspired Low Volume"])
    upper_link = workout_links(mentzer)[0]
    upper = await anonymous_client.get(upper_link)
    assert upper.text.index("Dumbbell Bench Press") < upper.text.index("Lat Pulldown")
    assert re.search(r">\s*1\s*</p>\s*<p[^>]*>sets</p>", upper.text)
    assert re.search(r">\s*8\s*</p>\s*<p[^>]*>reps</p>", upper.text)
    assert "180s" in upper.text
    started = await anonymous_client.post(f"{upper_link}/start", follow_redirects=True)
    assert started.status_code == 200
    assert "Dumbbell Bench Press" in started.text
    assert "Lat Pulldown" in started.text


async def test_repeat_seeding_preserves_plan_changes_and_keeps_plans_private(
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
