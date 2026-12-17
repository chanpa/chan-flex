from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program, Workout
from app.db.models.program import WEEKDAYS
from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository
from app.services.timezones import local_today


@dataclass(frozen=True)
class FollowedProgram:
    program: Program
    workouts: list[tuple[int, Workout]]
    next_workout_id: str | None
    scheduled_workout_id: str | None = None


def _followed_program(
    program: Program, last_workout_id: str | None, weekday: str
) -> FollowedProgram:
    if program.run_paused:
        return FollowedProgram(program, [], None)
    sequence = program.workouts
    trainable = [
        (workout.day_number or position, workout)
        for position, workout in enumerate(program.available_workouts, start=1)
        if workout.exercises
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
            if workout.id in trainable_ids
        ),
        None,
    )
    return FollowedProgram(
        program, trainable, next_id, (program.schedule or {}).get(weekday)
    )


class DashboardService:
    def __init__(self, session: AsyncSession):
        self.programs = ProgramRepository(session)
        self.workouts = WorkoutRepository(session)
        self.exercises = ExerciseRepository(session)
        self.sessions = SessionRepository(session)

    async def get_data(self, user_id: str, timezone_name: str | None = None) -> dict:
        programs = await self.programs.get_all_for_user(user_id)
        activity = await self.sessions.get_followed_program_activity(user_id)
        last_workouts = await self.sessions.get_current_run_last_workouts(user_id)
        programs.sort(key=lambda program: (program.name.casefold(), program.id))
        programs.sort(
            key=lambda program: (program.id in activity, activity.get(program.id)),
            reverse=True,
        )
        programs.sort(key=lambda program: program.run_paused)
        weekday = WEEKDAYS[local_today(timezone_name).weekday()]
        followed_programs = [
            _followed_program(program, last_workouts.get(program.id), weekday)
            for program in programs
        ]
        active_sessions = await self.sessions.get_active_for_user(user_id)
        workout_count = await self.workouts.get_workout_count(user_id)
        exercise_count = await self.exercises.get_exercise_count()
        recent_sessions = await self.sessions.get_all_for_user(user_id, limit=3)

        return {
            "program_count": len(programs),
            "workout_count": workout_count,
            "exercise_count": exercise_count,
            "followed_programs": followed_programs,
            "active_sessions": active_sessions,
            "recent_sessions": recent_sessions,
        }
