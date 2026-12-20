import base64
import json
from datetime import datetime
from urllib.parse import parse_qs, urlparse

import pytest
from httpx import ASGITransport, AsyncClient
from itsdangerous import TimestampSigner
from sqlalchemy import select

from app.application import create_app
from app.auth import google
from app.db.models import (
    Exercise,
    ExerciseMuscle,
    Program,
    SessionSet,
    User,
    Workout,
    WorkoutExercise,
    WorkoutSession,
)
from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole
from app.dependencies import get_db


async def test_landing_page_and_protected_routes(anonymous_client, client):
    landing = await anonymous_client.get("/")
    assert landing.status_code == 200
    assert 'Chan<span class="text-theme">Flex</span>' in landing.text

    protected = await anonymous_client.get("/programs", follow_redirects=False)
    assert protected.status_code == 403
    assert "<title>403 — ChanFlex</title>" in protected.text
    assert "Login Required" in protected.text

    for path in ("/", "/u/dash"):
        dashboard = await client.get(path, follow_redirects=True)
        assert dashboard.status_code == 200
        assert "Test User" in dashboard.text
        assert 'href="/programs/new"' in dashboard.text
        assert 'href="/discover/programs"' in dashboard.text


async def test_signed_out_dashboard_addresses_hide_training(
    anonymous_client, workout_with_exercise
):
    landing = await anonymous_client.get("/")
    protected = await anonymous_client.get("/u/dash")

    assert landing.status_code == 200
    assert protected.status_code == 403
    assert "Login Required" in protected.text
    for response in (landing, protected):
        assert workout_with_exercise["program"].name not in response.text
        assert workout_with_exercise["workout"].name not in response.text


async def test_tampered_session_cookie_cannot_authenticate(client):
    cookie = client.cookies.get("session")
    client.cookies.set("session", cookie + "tampered")

    response = await client.get("/programs", follow_redirects=False)

    assert response.status_code == 403


async def test_exercise_create_validation_and_search(client, db_session, user):
    invalid = await client.post(
        "/exercises",
        data={"name": "", "category": "strength", "equipment": "barbell"},
    )
    assert invalid.status_code == 422
    assert "Name is required" in invalid.text

    created = await client.post(
        "/exercises",
        data={
            "name": "Test Squat",
            "description": "A test exercise",
            "category": "strength",
            "equipment": "barbell",
            "muscles[0][muscle]": "quads",
            "muscles[0][role]": "primary",
            "muscles[1][muscle]": "glutes",
            "muscles[1][role]": "secondary",
        },
        follow_redirects=False,
    )
    assert created.status_code == 303
    assert created.headers["location"] == "/exercises"

    exercise = await db_session.scalar(
        select(Exercise).where(Exercise.name == "Test Squat")
    )
    assert exercise is not None
    assert exercise.created_by == user.id
    muscles = (
        await db_session.scalars(
            select(ExerciseMuscle).where(ExerciseMuscle.exercise_id == exercise.id)
        )
    ).all()
    assert {(muscle.muscle, muscle.role) for muscle in muscles} == {
        (MuscleGroup.QUADS, MuscleRole.PRIMARY),
        (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
    }

    search = await client.get("/exercises/search", params={"q": "squat"})
    assert search.status_code == 200
    assert search.json() == [
        {
            "id": exercise.id,
            "private": True,
            "name": "Test Squat",
            "equipment": Equipment.BARBELL.value,
            "category": ExerciseCategory.STRENGTH.value,
            "exercise_type": "strength",
            "activity_type": None,
            "target_measurements": [],
            "distance_unit": None,
        }
    ]


async def test_program_workout_and_session_lifecycle(client, db_session, user):
    exercise = Exercise(
        name="Integration Press",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
        muscles=[ExerciseMuscle(muscle=MuscleGroup.CHEST, role=MuscleRole.PRIMARY)],
    )
    db_session.add(exercise)
    await db_session.commit()
    await db_session.refresh(exercise)

    program_response = await client.post(
        "/programs",
        data={
            "name": "Integration Plan",
            "description": "Built in the test",
            "duration_weeks": "6",
        },
        follow_redirects=False,
    )
    assert program_response.status_code == 303
    program_id = program_response.headers["location"].rsplit("/", 1)[-1]
    program = await db_session.get(Program, program_id)
    assert program is not None
    assert program.user_id == user.id
    assert program.duration_weeks == 6

    workout_response = await client.post(
        f"/programs/{program_id}/workouts",
        data={"name": "Upper Body"},
        follow_redirects=False,
    )
    assert workout_response.status_code == 303
    workout_id = workout_response.headers["location"].rsplit("/", 1)[-1]
    workout = await db_session.get(Workout, workout_id)
    assert workout is not None
    assert workout.day_number == 1

    add_exercise = await client.post(
        f"/programs/{program_id}/workouts/{workout_id}/exercises",
        data={
            "exercise_id": exercise.id,
            "sets": "2",
            "reps": "8",
            "rest_seconds": "90",
        },
        follow_redirects=False,
    )
    assert add_exercise.status_code == 303
    workout_exercise = await db_session.scalar(
        select(WorkoutExercise).where(WorkoutExercise.workout_id == workout_id)
    )
    assert workout_exercise is not None
    assert (workout_exercise.sets, workout_exercise.reps) == (2, 8)

    started = await client.post(
        f"/programs/{program_id}/workouts/{workout_id}/start",
        follow_redirects=False,
    )
    assert started.status_code == 303
    session_id = started.headers["location"].rsplit("/", 1)[-1]
    session = await db_session.get(WorkoutSession, session_id)
    assert session is not None
    sets = (
        await db_session.scalars(
            select(SessionSet).where(SessionSet.session_id == session_id)
        )
    ).all()
    assert len(sets) == 2

    log_response = await client.post(
        f"/sessions/{session_id}/sets/{sets[0].id}/log",
        data={"weight_kg": "42.5", "reps_completed": "8", "notes": "Good form"},
    )
    assert log_response.status_code == 200
    assert log_response.json()["completed"] is True
    await db_session.refresh(sets[0])
    assert sets[0].completed is True
    assert sets[0].weight_kg == 42.5
    assert sets[0].reps_completed == 8

    finished = await client.post(
        f"/sessions/{session_id}/finish",
        data={"notes": "Session complete"},
        follow_redirects=False,
    )
    assert finished.status_code == 303
    await db_session.refresh(session)
    assert session.finished_at is not None
    assert session.notes == "Session complete"

    detail = await client.get(f"/sessions/{session_id}")
    assert detail.status_code == 200
    assert "Session complete" in detail.text

    finished_log = await client.post(
        f"/sessions/{session_id}/sets/{sets[0].id}/log",
        data={"weight_kg": "invalid"},
    )
    assert finished_log.status_code == 200
    assert finished_log.json() == log_response.json()

    deleted = await client.post(
        f"/sessions/{session_id}/delete",
        data={"intent": "delete_finished"},
        follow_redirects=False,
    )
    assert deleted.status_code == 303
    assert deleted.headers["location"] == "/sessions"
    assert (await client.get(f"/sessions/{session_id}")).status_code == 404


async def test_program_is_scoped_to_signed_in_user(client, db_session):
    other_user = User(
        google_id="other-google-user",
        email="other@example.test",
        email_verified=True,
        name="Other User",
    )
    db_session.add(other_user)
    await db_session.flush()
    other = Program(user_id=other_user.id, name="Private Plan")
    db_session.add(other)
    await db_session.commit()

    response = await client.get(f"/programs/{other.id}")
    assert response.status_code == 404
    assert "<title>404 — ChanFlex</title>" in response.text
    assert "Not Found" in response.text


async def test_user_cannot_archive_or_restore_another_users_plans(client, db_session):
    owner = User(
        google_id="workout-owner-google-id",
        email="workout-owner@example.test",
        email_verified=True,
        name="Workout Owner",
    )
    db_session.add(owner)
    await db_session.flush()
    program = Program(user_id=owner.id, name="Owner Plan")
    db_session.add(program)
    await db_session.flush()
    workout = Workout(program_id=program.id, name="Owner Workout", day_number=1)
    db_session.add(workout)
    await db_session.commit()
    await db_session.refresh(workout)

    program_path = f"/programs/{program.id}"
    workout_path = f"{program_path}/workouts/{workout.id}"
    for path in (program_path, workout_path):
        for action in ("archive", "restore", "delete"):
            response = await client.post(f"{path}/{action}", follow_redirects=False)
            assert response.status_code == 404


async def test_user_cannot_read_or_change_another_users_session(client, db_session):
    owner = User(
        google_id="session-owner-google-id",
        email="session-owner@example.test",
        email_verified=True,
        name="Session Owner",
    )
    db_session.add(owner)
    await db_session.flush()
    exercise = Exercise(
        name="Private Session Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.BARBELL,
    )
    program = Program(user_id=owner.id, name="Session Owner Plan")
    db_session.add_all([exercise, program])
    await db_session.flush()
    workout = Workout(program_id=program.id, name="Session Owner Workout", day_number=1)
    db_session.add(workout)
    await db_session.flush()
    workout_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        position=1,
        sets=1,
        reps=8,
    )
    db_session.add(workout_exercise)
    await db_session.flush()
    session = WorkoutSession(user_id=owner.id, workout_id=workout.id)
    db_session.add(session)
    await db_session.flush()
    session_set = SessionSet(
        session_id=session.id,
        workout_exercise_id=workout_exercise.id,
        set_number=1,
    )
    db_session.add(session_set)
    await db_session.commit()

    view = await client.get(f"/sessions/{session.id}")
    log = await client.post(
        f"/sessions/{session.id}/sets/{session_set.id}/log",
        data={"weight_kg": "100", "reps_completed": "8"},
    )
    finish = await client.post(
        f"/sessions/{session.id}/finish", data={"notes": "unauthorized"}
    )
    delete = await client.post(
        f"/sessions/{session.id}/delete", data={"intent": "delete_finished"}
    )
    abandon = await client.post(f"/sessions/{session.id}/abandon")

    assert [
        view.status_code,
        log.status_code,
        finish.status_code,
        delete.status_code,
        abandon.status_code,
    ] == [
        404,
        404,
        404,
        404,
        404,
    ]
    await db_session.refresh(session_set)
    assert session_set.completed is False
    assert await db_session.get(WorkoutSession, session.id) is not None


async def test_custom_exercises_are_shared_across_users(
    client, db_session, user, login_as
):
    other_user = User(
        google_id="custom-exercise-owner-google-id",
        email="custom-exercise-owner@example.test",
        email_verified=True,
        name="Custom Exercise Owner",
    )
    db_session.add(other_user)
    await db_session.flush()
    private_exercise = Exercise(
        name="Owner Only Exercise",
        category=ExerciseCategory.STRENGTH,
        equipment=Equipment.DUMBBELL,
        created_by=user.id,
    )
    db_session.add(private_exercise)
    attacker_program = Program(user_id=other_user.id, name="Attacker Plan")
    db_session.add(attacker_program)
    await db_session.flush()
    attacker_workout = Workout(
        program_id=attacker_program.id, name="Attacker Workout", day_number=1
    )
    db_session.add(attacker_workout)
    await db_session.commit()

    login_as(client, other_user.id)

    listing = await client.get("/discover/exercises", params={"search": "Owner Only"})
    search = await client.get("/exercises/search", params={"q": "Owner Only"})
    legacy = await client.get(f"/exercises/{private_exercise.id}")
    assert legacy.status_code == 303
    assert legacy.headers["location"] == f"/discover/exercises/{private_exercise.id}"
    detail = await client.get(legacy.headers["location"])
    attach = await client.post(
        f"/programs/{attacker_program.id}/workouts/{attacker_workout.id}/exercises",
        data={"exercise_id": private_exercise.id},
    )

    assert "Owner Only Exercise" in listing.text
    assert search.status_code == 200
    assert search.json()[0]["id"] == private_exercise.id
    assert detail.status_code == 200
    assert attach.status_code == 303
    assert (
        await db_session.scalar(
            select(WorkoutExercise).where(
                WorkoutExercise.workout_id == attacker_workout.id
            )
        )
        is not None
    )


@pytest.fixture
async def google_client(app, monkeypatch):
    monkeypatch.setenv("AUTH_PROVIDER", "google")
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "first-client")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "first-secret")
    google_app = create_app()
    google_app.dependency_overrides[get_db] = app.dependency_overrides[get_db]
    async with AsyncClient(
        transport=ASGITransport(app=google_app), base_url="http://testserver"
    ) as client:
        yield client


async def test_google_login_replaces_pre_authentication_session(
    google_client, monkeypatch, user
):
    async def exchange_code(_code, settings):
        assert settings.client_id == "first-client"
        assert settings.client_secret == "first-secret"
        return {"access_token": "test-access-token"}

    async def get_user_info(_access_token):
        return {
            "sub": user.google_id,
            "email": user.email,
            "email_verified": True,
            "name": user.name,
        }

    monkeypatch.setattr(google, "handle_google_callback", exchange_code)
    monkeypatch.setattr(google, "get_google_user", get_user_info)

    login = await google_client.get("/auth/login", follow_redirects=False)
    oauth_state = parse_qs(urlparse(login.headers["location"]).query)["state"][0]
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "changed-secret")
    callback = await google_client.get(
        "/auth/callback/google",
        params={"code": "test-code", "state": oauth_state},
        follow_redirects=False,
    )

    assert login.status_code == callback.status_code == 307
    encoded_session = google_client.cookies.get("session")
    assert encoded_session is not None
    signed = TimestampSigner("test-secret-key").unsign(encoded_session)
    session_data = json.loads(base64.b64decode(signed))
    assert session_data == {"user_id": user.id}


async def test_failed_sign_in_leaves_no_account_and_allows_fresh_login(
    anonymous_client, request_database, fail_commit, lose_redirect
):
    login = await anonymous_client.get("/auth/login")
    with fail_commit():
        await anonymous_client.get(login.headers["location"])
    async with request_database() as reader:
        assert await reader.scalar(select(User)) is None

    login = await anonymous_client.get("/auth/login")
    await lose_redirect(anonymous_client, "GET", login.headers["location"])
    async with request_database() as reader:
        assert await reader.scalar(select(User)) is None

    dashboard = await anonymous_client.get("/auth/login", follow_redirects=True)
    assert dashboard.status_code == 200 and "Local Developer" in dashboard.text
    async with request_database() as reader:
        [account] = await reader.scalars(select(User))
        assert account.google_id == "local-dev-user"


async def test_local_login_uses_fixed_user_and_logout_clears_session(
    anonymous_client, db_session
):
    response = await anonymous_client.get("/auth/login", follow_redirects=True)

    assert response.status_code == 200
    assert response.url.path == "/"
    user = await db_session.scalar(
        select(User).where(User.email == "developer@localhost.test")
    )
    assert user is not None
    assert user.google_id == "local-dev-user"
    assert user.name == "Local Developer"

    logout = await anonymous_client.post("/auth/logout", follow_redirects=False)
    assert logout.status_code == 302
    assert (await anonymous_client.get("/", follow_redirects=False)).status_code == 200


async def test_production_auth_defaults_to_google(monkeypatch, production):
    for key, value in production.items():
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("AUTH_PROVIDER")
    application = create_app()
    monkeypatch.setenv("ENV", "dev")
    async with AsyncClient(
        transport=ASGITransport(app=application),
        base_url="https://flex.chanpalizer.com",
    ) as client:
        login = await client.get("/auth/login")
        target = urlparse(login.headers["location"])
        assert target.hostname == "accounts.google.com"
        assert parse_qs(target.query)["redirect_uri"] == [production["REDIRECT_URI"]]
        assert "secure" in login.headers["set-cookie"].lower()
        assert (await client.get("https://other.test/auth/login")).status_code == 400


def test_production_rejects_local_auth(monkeypatch):
    monkeypatch.setenv("AUTH_PROVIDER", "local")
    monkeypatch.setenv("ENV", "production")

    with pytest.raises(RuntimeError, match="cannot be enabled in production"):
        create_app()


async def test_removing_exercise_preserves_past_session_details(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    workout_exercise = workout_with_exercise["workout_exercise"]
    program_id = workout_with_exercise["program"].id
    workout_id = workout.id
    workout_exercise_id = workout_exercise.id
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 1, 1, 10),
        finished_at=datetime(2026, 1, 1, 11),
    )
    db_session.add(session)
    await db_session.flush()
    session_id = session.id
    db_session.add(
        SessionSet(
            session_id=session_id,
            workout_exercise_id=workout_exercise_id,
            set_number=1,
            completed=True,
            completed_at=datetime(2026, 1, 1, 10, 30),
            weight_kg=60,
            reps_completed=8,
        )
    )
    await db_session.commit()

    removed = await client.post(
        f"/programs/{program_id}/workouts/{workout_id}/exercises/{workout_exercise_id}/delete",
        follow_redirects=False,
    )

    assert removed.status_code == 303
    db_session.expire_all()
    stored_exercise = await db_session.get(WorkoutExercise, workout_exercise_id)
    assert stored_exercise is not None
    assert stored_exercise.is_archived is True

    workout_detail = await client.get(f"/programs/{program_id}/workouts/{workout_id}")
    session_detail = await client.get(f"/sessions/{session_id}")

    assert workout_detail.status_code == 200
    assert "Regression Exercise" not in workout_detail.text
    assert session_detail.status_code == 200
    assert "Regression Exercise" in session_detail.text
    assert "60" in session_detail.text


async def test_orphaned_historical_session_set_renders_removed_exercise(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    session = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 2, 1, 10),
        finished_at=datetime(2026, 2, 1, 11),
    )
    db_session.add(session)
    await db_session.flush()
    db_session.add(
        SessionSet(
            session_id=session.id,
            workout_exercise_id="deleted-workout-exercise-id",
            set_number=1,
            completed=True,
            completed_at=datetime(2026, 2, 1, 10, 30),
            weight_kg=45,
            reps_completed=10,
        )
    )
    await db_session.commit()

    detail = await client.get(f"/sessions/{session.id}")

    assert detail.status_code == 200
    assert "Removed exercise" in detail.text
    assert "45" in detail.text
    assert "10" in detail.text


async def test_session_comparison_uses_only_earlier_sessions(
    client, db_session, user, workout_with_exercise
):
    workout = workout_with_exercise["workout"]
    workout_exercise = workout_with_exercise["workout_exercise"]
    previous = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 1, 10),
        finished_at=datetime(2026, 3, 1, 11),
    )
    current = WorkoutSession(
        user_id=user.id,
        workout_id=workout.id,
        started_at=datetime(2026, 3, 8, 10),
        finished_at=datetime(2026, 3, 8, 11),
    )
    db_session.add_all([previous, current])
    await db_session.flush()
    db_session.add_all(
        [
            SessionSet(
                session_id=previous.id,
                workout_exercise_id=workout_exercise.id,
                set_number=1,
                completed=True,
                completed_at=datetime(2026, 3, 1, 10, 30),
                weight_kg=60,
                reps_completed=8,
            ),
            SessionSet(
                session_id=current.id,
                workout_exercise_id=workout_exercise.id,
                set_number=1,
                completed=True,
                completed_at=datetime(2026, 3, 8, 10, 30),
                weight_kg=62,
                reps_completed=11,
            ),
        ]
    )
    await db_session.commit()

    previous_detail = await client.get(f"/sessions/{previous.id}")
    current_detail = await client.get(f"/sessions/{current.id}")

    assert previous_detail.status_code == 200
    assert "vs prior" not in previous_detail.text
    assert current_detail.status_code == 200
    assert "Weight up 2 kg" in current_detail.text
    assert "Reps up 3" in current_detail.text


async def test_remove_exercise_cannot_target_workout_from_another_program(
    client, db_session, workout_with_exercise
):
    exercise = workout_with_exercise["exercise"]
    other_program = Program(
        user_id=workout_with_exercise["program"].user_id,
        name="Another Program",
    )
    db_session.add(other_program)
    await db_session.flush()
    other_workout = Workout(
        program_id=other_program.id,
        name="Another Workout",
        day_number=1,
    )
    db_session.add(other_workout)
    await db_session.flush()
    other_workout_exercise = WorkoutExercise(
        workout_id=other_workout.id,
        exercise_id=exercise.id,
        position=1,
        sets=1,
        reps=8,
    )
    db_session.add(other_workout_exercise)
    await db_session.commit()

    response = await client.post(
        f"/programs/{workout_with_exercise['program'].id}/workouts/{other_workout.id}/exercises/{other_workout_exercise.id}/delete",
        follow_redirects=False,
    )

    assert response.status_code == 404
    assert (
        await db_session.get(WorkoutExercise, other_workout_exercise.id)
    ).is_archived is False


async def test_invalid_workout_and_set_values_return_422(
    client, workout_with_exercise, db_session, user
):
    program = workout_with_exercise["program"]
    workout = workout_with_exercise["workout"]

    invalid_workout_exercise = await client.post(
        f"/programs/{program.id}/workouts/{workout.id}/exercises",
        data={
            "exercise_id": workout_with_exercise["exercise"].id,
            "sets": "not-a-number",
        },
    )
    assert invalid_workout_exercise.status_code == 422

    session = WorkoutSession(user_id=user.id, workout_id=workout.id)
    db_session.add(session)
    await db_session.flush()
    session_set = SessionSet(
        session_id=session.id,
        workout_exercise_id=workout_with_exercise["workout_exercise"].id,
        set_number=1,
    )
    db_session.add(session_set)
    await db_session.commit()

    invalid_set_log = await client.post(
        f"/sessions/{session.id}/sets/{session_set.id}/log",
        data={"weight_kg": "heavy", "reps_completed": "eight"},
    )
    assert invalid_set_log.status_code == 422


async def test_login_and_session_are_isolated_between_apps(
    anonymous_client, app, monkeypatch
):
    login = await anonymous_client.get("/auth/login")
    monkeypatch.setenv("SECRET_KEY", "another-session-key")
    monkeypatch.setenv("AUTH_PROVIDER", "google")
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "second-client")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "second-secret")
    monkeypatch.setenv("REDIRECT_URI", "https://second.test/callback")
    second = create_app()
    second.dependency_overrides[get_db] = app.dependency_overrides[get_db]

    async with AsyncClient(
        transport=ASGITransport(app=second), base_url="http://testserver"
    ) as other:
        redirect = await other.get("/auth/login")
        query = parse_qs(urlparse(redirect.headers["location"]).query)
        assert query["client_id"] == ["second-client"]
        assert query["redirect_uri"] == ["https://second.test/callback"]

        dashboard = await anonymous_client.get(
            login.headers["location"], follow_redirects=True
        )
        assert "Local Developer" in dashboard.text
        other.cookies.clear()
        other.cookies.set("session", anonymous_client.cookies["session"])
        assert (await other.get("/programs")).status_code == 403


async def test_health_checks_use_each_apps_database(monkeypatch, tmp_path):
    async def check(app):
        async with (
            app.router.lifespan_context(app),
            AsyncClient(
                transport=ASGITransport(app=app), base_url="http://testserver"
            ) as client,
        ):
            assert (await client.get("/healthz")).json() == {"status": "ok"}

    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path}/first.db")
    first = create_app()
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path}/second.db")
    second = create_app()
    await check(first)
    assert (tmp_path / "first.db").is_file()
    assert not (tmp_path / "second.db").exists()
    await check(second)
    assert (tmp_path / "second.db").is_file()


async def test_local_sign_in_keeps_identity_on_errors_with_app_database(
    file_db_session, monkeypatch
):
    monkeypatch.setenv("DATABASE_URL", str(file_db_session.bind.url))
    application = create_app()
    async with (
        application.router.lifespan_context(application),
        AsyncClient(
            transport=ASGITransport(app=application), base_url="http://testserver"
        ) as client,
    ):
        login = await client.get("/auth/login", follow_redirects=True)
        assert "Local Developer" in login.text
        missing = await client.get("/missing-page")
        assert missing.status_code == 404
        assert "Local Developer" in missing.text
