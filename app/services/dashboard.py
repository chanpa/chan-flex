from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.exercise_repo import ExerciseRepository
from app.repositories.program_repo import ProgramRepository
from app.repositories.session_repo import SessionRepository
from app.repositories.workout_repo import WorkoutRepository


class DashboardService:
    def __init__(self, session: AsyncSession):
        self.programs = ProgramRepository(session)
        self.workouts = WorkoutRepository(session)
        self.exercises = ExerciseRepository(session)
        self.sessions = SessionRepository(session)

    async def get_data(self, user_id: str) -> dict:
        program_count = await self.programs.get_program_count(user_id)
        recent_program = await self.programs.get_most_recent_program(user_id)
        workout_count = await self.workouts.get_workout_count(user_id)
        exercise_count = await self.exercises.get_exercise_count()
        recent_sessions = await self.sessions.get_all_for_user(user_id, limit=3)

        return {
            "program_count": program_count,
            "workout_count": workout_count,
            "exercise_count": exercise_count,
            "recent_program": recent_program,
            "recent_sessions": recent_sessions,
        }
