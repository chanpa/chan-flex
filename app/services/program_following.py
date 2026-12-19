from sqlalchemy.ext.asyncio import AsyncSession
from starlette.datastructures import FormData

from app.db.base import new_uuid
from app.db.models import Program
from app.repositories.program_repo import ProgramRepository
from app.services.plan_writes import PlanUnavailable
from app.services.program_catalog import ProgramCatalog
from app.services.personal_programs import apply_listing
from app.services.reminders import first_date, fresh, parse_rule
from app.services.user_writes import lock_user_writes


async def follow_program(
    db: AsyncSession,
    user_id: str,
    listing_id: str,
    setup: str | None = None,
    form: FormData | None = None,
) -> str:
    await lock_user_writes(db, user_id)
    listing = await ProgramCatalog(db).public_listing(listing_id, for_update=True)
    if listing.is_author(user_id):
        if listing.community.original_program_id is None:
            raise PlanUnavailable("The original Program is unavailable.")
        return listing.community.original_program_id

    existing = await ProgramRepository(db).get_followed_copy(user_id, listing.key)
    if existing is not None:
        await db.commit()
        return existing

    program = Program(
        id=new_uuid(),
        user_id=user_id,
        **listing.key.copy_fields,
        equipment_setup=setup,
        source_revision=listing.revision,
    )
    workouts = await apply_listing(db, program, listing)
    if listing.is_tendon_health:
        configure_routines(workouts, form or FormData())
    program_id = program.id
    await db.commit()
    return program_id


def configure_routines(workouts, form):
    selected = set(form.getlist("routine"))
    if not selected <= {workout.publication_key for workout in workouts}:
        raise ValueError
    for workout in workouts:
        key = workout.publication_key
        if key in selected:
            rule = parse_rule(
                {
                    "mode": "days",
                    "placement": "after",
                    "every": form.get(f"every-{key}", "3"),
                }
            )
            first = first_date(form.get(f"first-{key}"))
        else:
            rule = {"mode": "manual"}
            first = None
        workout.reminder = {**fresh(rule, first), "custom": True}
