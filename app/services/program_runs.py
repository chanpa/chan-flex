"""Program Run transitions within the caller's locked write transaction."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program, ProgramRun, User, WorkoutSession


async def ensure_open_run(db: AsyncSession, program: Program) -> ProgramRun:
    if program.current_run is not None:
        return program.current_run
    run = ProgramRun(program_id=program.id)
    db.add(run)
    await db.flush()
    # current_run is a view-only relationship and does not track inserts.
    db.expire(program, ["current_run"])
    return run


def matches_attempt(program: Program, expected_run: str | None) -> bool:
    run = program.current_run
    return expected_run is None or expected_run == (run.id if run else "new")


async def end_run(
    db: AsyncSession, program: Program, *, completed: bool = False
) -> None:
    run = await ensure_open_run(db, program)
    user = await db.get(User, program.user_id)
    run.end(datetime.now(UTC).replace(tzinfo=None), user.timezone, completed=completed)
    db.expire(program, ["current_run"])


async def start_session(
    db: AsyncSession, program: Program, session: WorkoutSession
) -> None:
    run = await ensure_open_run(db, program)
    session.program_run_id = run.id
    db.add(session)
    await db.flush()
    establishes_start = session.workout_role == "regular" or not any(
        w.role == "regular" for w in program.available_workouts
    )
    if (
        establishes_start
        and run.started_on is None
        and run.provisional_started_at is None
    ):
        run.provisional_started_at = session.started_at


async def finish_session(db: AsyncSession, session: WorkoutSession) -> None:
    if session.program_run_id:
        run = await db.get(ProgramRun, session.program_run_id)
        if (
            run
            and run.started_on is None
            and (
                session.workout_role == "regular"
                or run.provisional_started_at == session.started_at
            )
        ):
            run.started_on = session.started_at
            run.provisional_started_at = None


async def abandon_session(db: AsyncSession, session: WorkoutSession) -> None:
    if not session.program_run_id:
        return
    run = await db.get(ProgramRun, session.program_run_id)
    if not run or run.started_on is not None:
        return
    # Legacy data may contain multiple sessions in an unstarted Run.
    remaining = await db.scalar(
        select(WorkoutSession.id)
        .where(
            WorkoutSession.program_run_id == run.id,
            WorkoutSession.id != session.id,
            WorkoutSession.finished_at.is_(None),
        )
        .limit(1)
    )
    if remaining is None:
        run.provisional_started_at = None
