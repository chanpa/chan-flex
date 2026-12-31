import re
from datetime import datetime, timezone

import pytest

from app.db.models import (
    Exercise,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseCategory
from app.services.timezones import local_datetime
from tests.html_helpers import compact_html, link_query


@pytest.fixture
async def activity_day(db_session, user, workout_with_exercise):
    workout = workout_with_exercise["workout"]
    occurrence = workout_with_exercise["workout_exercise"]
    finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
    local_date = local_datetime(finished_at, user.timezone).date()
    sessions = [
        WorkoutSession(
            user_id=user.id,
            workout_id=workout.id,
            started_at=finished_at,
            finished_at=finished_at,
        )
        for _ in range(3)
    ]
    sessions[2].finished_at = finished_at
    db_session.add_all(sessions)
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=sessions[0].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
            ),
            SessionSet(
                session_id=sessions[1].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=True,
            ),
            SessionSet(
                session_id=sessions[2].id,
                workout_exercise_id=occurrence.id,
                set_number=1,
                completed=False,
            ),
        ]
    )
    await db_session.commit()
    return local_date


@pytest.mark.asyncio
async def test_dashboard_activity_matches_progress_qualifying_local_dates(
    client, activity_day
):
    dashboard = await client.get("/")
    progress = await client.get("/progress?range=1y")
    expected_title = f"{activity_day.strftime('%A, %B %-d, %Y')}: 2 sessions"

    assert dashboard.status_code == progress.status_code == 200
    assert expected_title in compact_html(dashboard.text)
    assert expected_title in compact_html(progress.text)
    assert 'href="/progress?range=1y"' in dashboard.text

    assert (
        await client.post("/settings/weekly-goal", data={"goal": "1"})
    ).status_code == 303
    over_goal = await client.get("/")
    assert 'aria-label="2 of 1 sessions. Change weekly goal"' in over_goal.text
    assert 'stroke-dasharray="100 100"' in over_goal.text


async def test_overview_day_links_keep_custom_range_and_frequency(
    client, activity_day, workout_with_exercise
):
    day = activity_day.isoformat()
    filters = {
        "range": "custom",
        "start": day,
        "end": day,
        "bucket": "monthly",
        "return_to": f"/programs/{workout_with_exercise['program'].id}",
    }
    for headers in [{}, {"HX-Request": "true"}]:
        response = await client.get("/progress", params=filters, headers=headers)
        links = re.findall(r'href="(/progress\?[^"]*focus_start=[^"]*)"', response.text)
        destinations = [link_query(link) for link in links]
        expected = {key: [value] for key, value in filters.items()}
        assert (
            destinations.count(dict(expected, focus_start=[day], focus_end=[day])) == 2
        )


async def test_overview_month_navigation_uses_calendar_months(client):
    filters = {
        "range": "custom",
        "start": "2024-01-31",
        "end": "2024-03-01",
        "bucket": "monthly",
        "metric": "volume",
    }
    response = await client.get(
        "/progress",
        params=dict(filters, focus_start="2024-02-01", focus_end="2024-02-29"),
    )
    panel = response.text.split('id="focused-sessions"')[1].split("</script>")[0]
    assert "Volume · 0 kg" in compact_html(panel)
    for direction, month in [("Previous", "2024-01"), ("Next", "2024-03")]:
        target = re.search(
            rf'aria-label="{direction} date"\s+data-destination="([^"]+)"', panel
        )
        expected = dict(filters, focus_start=month + "-01", focus_end=month + "-31")
        assert link_query(target[1]) == {k: [v] for k, v in expected.items()}


@pytest.mark.asyncio
async def test_training_details_link_to_filtered_progress_and_back(
    client, db_session, user, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]

    exercise_page = await client.get(f"/discover/exercises/{exercise.id}")
    workout_page = await client.get(f"/programs/{program.id}/workouts/{workout.id}")
    program_page = await client.get(f"/programs/{program.id}")

    assert exercise_page.status_code == 200
    assert (
        f'href="/progress/exercises?exercise_id={exercise.id}'
        f'&amp;return_to=%2Fdiscover%2Fexercises%2F{exercise.id}"'
    ) in exercise_page.text
    assert workout_page.status_code == 200
    assert (
        f'href="/progress/workouts?workout_id={workout.id}'
        f'&amp;return_to=%2Fprograms%2F{program.id}%2Fworkouts%2F{workout.id}"'
    ) in workout_page.text
    assert program_page.status_code == 200
    assert (
        f'href="/progress/programs?program_id={program.id}'
        f'&amp;return_to=%2Fprograms%2F{program.id}"'
    ) in program_page.text

    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime.now(timezone.utc).replace(tzinfo=None),
        finished_at=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=workout_with_exercise["workout_exercise"].id,
            set_number=1,
            completed=True,
            completed_at=datetime.now(timezone.utc).replace(tzinfo=None),
            weight_kg=30,
            reps_completed=8,
        )
    )
    await db_session.commit()

    session_page = await client.get(f"/sessions/{session.id}")
    assert session_page.status_code == 200
    assert (
        f'href="/progress/exercises?exercise_id={exercise.id}'
        f'&amp;return_to=%2Fsessions%2F{session.id}"'
    ) in session_page.text


@pytest.mark.asyncio
async def test_shared_exercise_progress_shows_only_current_users_history(
    client, db_session, user
):
    exercise = Exercise(
        name="Shared Progress Shortcut Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    other_user = User(
        google_id="other-shared-progress-user",
        email="other-shared-progress@example.test",
        name="Other lifter",
    )
    db_session.add_all([exercise, other_user])
    await db_session.flush()
    program = Program(user_id=other_user.id, name="Private Training Plan")
    db_session.add(program)
    await db_session.flush()
    workout = Workout(program_id=program.id, name="Private Training Day")
    db_session.add(workout)
    await db_session.flush()
    occurrence = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        position=1,
        sets=1,
        reps=8,
    )
    db_session.add(occurrence)
    await db_session.flush()
    session = WorkoutSession(
        user_id=other_user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 10, 9),
        finished_at=datetime(2026, 3, 10, 10),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id=occurrence.id,
            set_number=1,
            completed=True,
            weight_kg=999,
            reps_completed=20,
        )
    )
    await db_session.commit()

    response = await client.get(
        "/progress/exercises",
        params={
            "exercise_id": exercise.id,
            "range": "all",
            "return_to": f"/exercises/{exercise.id}",
        },
    )

    assert response.status_code == 200
    assert "Back to Exercise" in response.text
    assert "No qualifying Shared Progress Shortcut Exercise sessions" in response.text
    assert "Private Training Plan" not in response.text
    assert "Private Training Day" not in response.text
    assert not re.search(r"\b999\b", response.text)

    choices = await client.get("/progress/exercises", params={"q": "Shared"})
    assert choices.status_code == 200
    assert "No Exercises match “Shared”" in choices.text


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "origin",
    [
        "https://attacker.example/",
        "//attacker.example/programs/plan",
        "///programs/plan",
        "https://[",
        "/programs/plan?",
        "/programs/plan\n",
        "/programs/plan/workouts/",
        "/programs/plan/../another",
        "/exercises/search",
        "/exercises/new",
        "/exercises/mine",
        "/exercises/saved",
        "/exercises/published",
        "/workouts/saved",
        "/workouts/published",
        "/workouts/discover",
        "/programs/new",
        "/programs/mine",
        "/programs/saved",
        "/discover/programs",
        "/programs/published",
        "/programs/plan/workouts/new",
    ],
)
async def test_progress_ignores_return_urls_outside_detail_pages(client, origin):
    response = await client.get("/progress", params={"return_to": origin})

    assert response.status_code == 200
    assert "return_to" not in response.text
    assert "attacker.example" not in response.text
    assert "Back to Exercise" not in response.text
    assert "Back to Program" not in response.text
    assert "Back to Workout" not in response.text


@pytest.mark.parametrize("tab", ["programs", "workouts", "exercises"])
async def test_progress_legacy_and_canonical_tabs_preserve_only_origin_on_switch(
    client, workout_with_exercise, tab
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    origin = f"/programs/{program.id}/workouts/{workout.id}"
    params = {"range": "6m", "return_to": origin, "program_id": program.id}
    path = f"/progress/{tab}"
    for url, filters in [(path, params), ("/progress", dict(params, tab=tab))]:
        page = await client.get(url, params=filters)
        partial = await client.get(url, params=filters, headers={"HX-Request": "true"})
        for response in [page, partial]:
            assert "HX-Request" in response.headers.get("vary", "")
            assert response.status_code == 200
            html = compact_html(response.text)
            form = re.search(r'<form [^>]*class="progress-controls"[^>]*>', html)[0]
            assert f'action="{path}"' in form
            assert f'hx-get="{path}"' in form
            assert 'autocomplete="off"' in form
            assert f'name="return_to" value="{origin}"' in html
            assert 'value="6m" selected' in html
        assert "Progress views" not in partial.text
        html = compact_html(page.text)
        link = html.split(f'href="{origin}">', 1)[1].split("</a>", 1)[0]
        assert link.startswith("<svg") and link.endswith("</svg>Back to Workout")
        assert html.index(link) < html.index('aria-label="Breadcrumb"')
        header = html.split('aria-label="Breadcrumb"')[1].split('id="progress-view"')[0]
        links = re.findall(r'href="(/progress[^"]*)"', header)
        assert len(links) == 5
        for link in links:
            assert link_query(link) == {"return_to": [origin]}


async def test_return_links_do_not_grant_access_to_another_accounts_plan(
    client, db_session, login_as, workout_with_exercise
):
    visitor = User(google_id="visitor", email="visitor@example.test", name="Visitor")
    db_session.add(visitor)
    await db_session.commit()
    login_as(client, visitor.id)
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]
    for origin in [
        f"/programs/{program.id}",
        f"/programs/{program.id}/workouts/{workout.id}",
    ]:
        page = await client.get("/progress", params={"return_to": origin})
        assert f'href="{origin}"' in page.text
        detail = await client.get(origin)
        assert detail.status_code == 404
        assert program.name not in detail.text and workout.name not in detail.text


@pytest.mark.parametrize(
    ("path", "heading", "destination", "action"),
    [
        ("/progress?range=all", "No results in this range", "/", "Go to dashboard"),
        *[
            (
                f"/progress/{subject}",
                "No training history",
                "/workouts",
                "Choose a workout",
            )
            for subject in ("exercises", "workouts", "programs")
        ],
    ],
)
async def test_progress_without_training_history(
    client, path, heading, destination, action
):
    response = await client.get(path)
    assert response.status_code == 200
    panel = (
        compact_html(response.text)
        .split('class="progress-empty">')[1]
        .split("</section>")[0]
    )
    assert f">{heading}</h2>" in panel
    assert re.search(rf'href="{destination}"><svg.*?</svg>{action}</a>', panel)
