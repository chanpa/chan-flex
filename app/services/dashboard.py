from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    CommunityProgram,
    OfficialProgram,
    Exercise,
    Program,
    Workout,
    WorkoutSession,
    WorkoutListing,
)
from app.db.models.program import WEEKDAYS
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.services.cardio_efforts import recorded_cardio_efforts
from app.services.progress import ProgressService
from app.services.strength_progress import strength_records
from app.services.cardio_records import cardio_records
from app.services.reminders import suggestions, placement_dates
from app.services.program_status import ProgramStatus
from app.services.workout_prescriptions import pending_choices
from app.services.workout_history import finished_session_totals
from app.services.timezones import DEFAULT_TIMEZONE, local_datetime, local_today


@dataclass(frozen=True)
class FollowedProgram:
    status: ProgramStatus
    workouts: list[tuple[int, Workout]]
    next_workout_id: str | None
    scheduled_workout_id: str | None = None
    suggested_return: date | None = None

    def scheduled_on(self, day: date) -> Workout | None:
        schedule = self.status.program.schedule or {}
        assigned = schedule.get(WEEKDAYS[day.weekday()])
        return next((w for _, w in self.workouts if w.id == assigned), None)


def rest_advice(program, finished_at, today, timezone_name):
    finished = local_datetime(finished_at, timezone_name)
    if finished and program.rest_days:
        earliest = finished.date() + timedelta(days=program.rest_days + 1)
        if earliest > today:
            return earliest
    return None


def followed_program(
    program: Program,
    last_finish: tuple[str, datetime] | None,
    today: date,
    timezone_name: str | None,
) -> FollowedProgram:
    status = ProgramStatus(program, timezone_name, today)
    if not status.training_open:
        return FollowedProgram(status, [], None)
    last_workout_id, finished_at = last_finish or (None, None)
    suggested_return = rest_advice(program, finished_at, today, timezone_name)
    sequence = program.workouts
    trainable = [
        (workout.day_number or position, workout)
        for position, workout in enumerate(program.available_workouts, start=1)
        if status.can_start(workout)
    ]
    next_position = next(
        (
            index + 1
            for index, workout in enumerate(sequence)
            if workout.id == last_workout_id
        ),
        0,
    )
    trainable_ids = {workout.id for _, workout in trainable}
    next_id = next(
        (
            workout.id
            for workout in sequence[next_position:] + sequence[:next_position]
            if workout.role == "regular" and workout.id in trainable_ids
        ),
        None,
    )
    scheduled_id = (program.schedule or {}).get(WEEKDAYS[today.weekday()])
    trainable.sort(
        key=lambda pair: (
            pair[1].role != "regular",
            pair[1].id != scheduled_id,
            pair[1].id != next_id,
        )
    )
    return FollowedProgram(
        status,
        trainable,
        next_id,
        scheduled_id,
        suggested_return,
    )


def completed_workouts(week: dict) -> dict[tuple[date, str, str], WorkoutSession]:
    """Keep the latest qualifying finish for each local date, Run and Workout."""
    completed = {}
    for day, sessions in week["days"].items():
        for session in sessions:
            if session.program_run_id and session.workout_role == "regular":
                completed.setdefault(
                    (day, session.program_run_id, session.workout_id), session
                )
    return completed


def _efforts(session: WorkoutSession) -> tuple[int, int]:
    """Count each side and reserve one spot per unresolved choice, as in training."""
    saved = sum(row.completed for row in session.sets) + len(session.cardio_results)
    cardio = sum(item.get("targets") is not None for item in session.prescription or ())
    return saved, len(session.sets) + max(cardio, len(session.cardio_results)) + len(
        pending_choices(session)
    )


class DashboardService:
    def __init__(self, session: AsyncSession):
        self.db = session
        self.programs = ProgramRepository(session)
        self.workouts = WorkoutRepository(session)
        self.exercises = ExerciseRepository(session)
        self.sessions = SessionRepository(session)

    async def pairing_options(self, user_id, timezone_name):
        """Read only reminder candidates, not sibling regular prescriptions."""
        candidates = await self.db.execute(
            select(Program, Workout)
            .join(Workout, Workout.program_id == Program.id)
            .where(
                Program.user_id == user_id,
                ~Program.is_archived,
                ~Program.following_paused,
                ~Workout.is_archived,
                Workout.role == "supplementary",
                Workout.reminder.is_not(None),
            )
            .options(selectinload(Program.current_run), selectinload(Workout.exercises))
        )
        placements = [
            (plan, w)
            for plan, w in candidates
            if not plan.run_paused
            and w.exercises
            and w.reminder
            and w.reminder["rule"]["mode"] != "manual"
        ]
        due, _ = await placement_dates(
            self.db, user_id, timezone_name, placements, local_today(timezone_name)
        )
        return due

    async def training_choices(
        self, user_id: str, timezone_name: str | None = None
    ) -> dict:
        programs = await self.programs.get_all_for_user(user_id)
        activity = await self.sessions.get_followed_program_activity(user_id)
        last_workouts = await self.sessions.get_current_run_last_workouts(user_id)
        programs.sort(key=lambda program: (program.name.casefold(), program.id))
        programs.sort(
            key=lambda program: (program.id in activity, activity.get(program.id)),
            reverse=True,
        )
        programs.sort(key=lambda program: program.run_paused)
        today = local_today(timezone_name)
        followed_programs = [
            followed_program(
                program, last_workouts.get(program.id), today, timezone_name
            )
            for program in programs
        ]
        due, upcoming = await suggestions(
            self.db, user_id, timezone_name, followed_programs, today
        )
        active_sessions = await self.sessions.get_active_for_user(
            user_id, with_progress=True
        )
        scheduled = {w.id for _, _, w in due + upcoming}
        on_demand = [
            (None, item.status.program, workout)
            for item in followed_programs
            for _, workout in item.workouts
            if workout.role == "supplementary" and workout.id not in scheduled
        ]
        return {
            "today": today,
            "on_demand": on_demand,
            "due": due,
            "upcoming": upcoming,
            "followed_programs": followed_programs,
            "active_sessions": active_sessions,
            "efforts": {session.id: _efforts(session) for session in active_sessions},
        }

    async def training_page(self, user_id: str, timezone_name: str | None) -> dict:
        choices = await self.training_choices(user_id, timezone_name)
        today = choices["today"]
        week = await ProgressService(self.db).training_week(
            user_id, today, timezone_name or DEFAULT_TIMEZONE
        )
        return {
            **choices,
            "week": week,
            "completed": completed_workouts(week),
            "weekdays": WEEKDAYS,
        }

    async def get_data(self, user_id: str, timezone_name: str | None = None) -> dict:
        recent = await self.sessions.recent_finished(user_id)
        zone = timezone_name or DEFAULT_TIMEZONE
        # A single recorded side can earn a record before the whole set is done.
        # Earlier attempts at the same Exercise still establish the baseline.
        strength_ids = {
            row.workout_exercise.exercise_id
            for session in recent
            for row in session.sets
            if row.completed and row.workout_exercise
        }
        cardio_ids = {
            effort.exercise_id
            for session in recent
            for effort in recorded_cardio_efforts(session)
            if effort.exercise_id
        }
        awards = Counter()
        if strength_ids:
            awards.update(
                record["session_id"]
                for record in await strength_records(
                    self.db, user_id, zone, exercise_ids=strength_ids
                )
            )
        if cardio_ids:
            awards.update(
                record["session_id"]
                for record in await cardio_records(
                    self.db, user_id, zone, exercise_ids=cardio_ids
                )
            )
        return {
            **await self.training_page(user_id, timezone_name),
            "workout_count": await self.workouts.get_workout_count(user_id),
            "program_count": await self.db.scalar(
                select(func.count(Program.id)).where(
                    Program.user_id == user_id,
                    ~Program.is_archived,
                )
            ),
            "exercise_count": await self.db.scalar(
                select(func.count(Exercise.id)).where(
                    Exercise.created_by == user_id,
                    ~Exercise.is_shared,
                    ~Exercise.is_archived,
                )
            ),
            "discover_counts": {
                "Programs": await self.db.scalar(select(func.count(OfficialProgram.id)))
                + await self.db.scalar(
                    select(func.count(CommunityProgram.id)).where(
                        ~CommunityProgram.withdrawn
                    )
                ),
                "Workouts": await self.db.scalar(
                    select(func.count(WorkoutListing.id)).where(
                        ~WorkoutListing.withdrawn
                    )
                ),
                "Exercises": await self.exercises.get_exercise_count(),
            },
            "recent_sessions": [
                {
                    "session": session,
                    "date": local_datetime(session.finished_at, zone).date(),
                    "totals": finished_session_totals(session),
                    "record_count": awards[session.id],
                }
                for session in recent
            ],
        }
