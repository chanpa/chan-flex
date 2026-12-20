from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Program, Workout
from app.repositories.program_repo import ProgramRepository
from app.services.user_writes import lock_user_writes


class PlanNotFound(Exception):
    pass


class PlanUnavailable(Exception):
    pass


class PlanHasActiveSession(Exception):
    pass


async def lock_owned_program(
    db: AsyncSession, user_id: str, program_id: str
) -> Program:
    await lock_user_writes(db, user_id)
    program = await ProgramRepository(db).get_by_id(program_id, user_id, fresh=True)
    if program is None:
        raise PlanNotFound("Program not found")
    return program


def set_copy_role(copy: Workout, role: object) -> None:
    if role is None:
        return
    if not copy.program_id or role not in ("regular", "supplementary"):
        raise PlanUnavailable("Invalid Program role")
    copy.role = role
