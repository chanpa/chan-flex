"""Seed the Local Developer training plans after seeding the exercise catalog."""

import asyncio
from dataclasses import asdict
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select

from app import is_prod
from app.auth.adapters import LocalAuthAdapter
from app.db.cli import AsyncSessionLocal
from app.db.models import Exercise, Program
from app.db.models.official_program import recommended_rest_days
from app.official_program_templates_v1 import PROGRAMS
from app.repositories.user_repo import UserRepository
from app.services.published_workouts import (
    build_workouts,
    prescribed_exercise_names,
    published_workouts,
)
from app.services.user_writes import lock_user_writes


async def main():
    if is_prod():
        raise SystemExit("Sample programs are only available for local development.")

    async with AsyncSessionLocal.begin() as session:
        users = UserRepository(session)
        identity = LocalAuthAdapter.user_info
        owner = await users.get_by_google_id(identity["sub"])
        if owner is None:
            owner = await users.upsert(identity)
        await lock_user_writes(session, owner.id)

        existing_programs = await session.execute(
            select(Program.id, Program.name).where(Program.user_id == owner.id)
        )
        existing_ids = set()
        existing_names = set()
        for program_id, name in existing_programs:
            existing_ids.add(program_id)
            existing_names.add(name)
        pending = []
        names = set()
        for template in PROGRAMS:
            # A stable key survives edits to the Program name and keeps Programs
            # with coincidentally matching names independent.
            program_id = str(
                uuid5(
                    NAMESPACE_URL,
                    f"https://github.com/chanpa/chan-flex/sample-program/{owner.id}/{template.key}",
                )
            )
            # Legacy local samples predate stable keys. Keep an existing
            # same-named Program instead of creating a duplicate for it.
            if program_id not in existing_ids and template.name not in existing_names:
                workouts = published_workouts(asdict(template))
                pending.append((program_id, template, workouts))
                names.update(prescribed_exercise_names(workouts))

        exercises = await session.execute(
            select(Exercise.name, Exercise.id).where(Exercise.name.in_(names))
        )
        exercise_ids = dict(exercises.all())
        if missing := names - exercise_ids.keys():
            raise SystemExit(
                "Seed the exercise catalog first. Missing: "
                + ", ".join(sorted(missing))
            )

        for program_id, template, workouts in pending:
            session.add(
                Program(
                    id=program_id,
                    user_id=owner.id,
                    name=template.name,
                    description=template.description,
                    rest_days=recommended_rest_days(template.key),
                )
            )
            session.add_all(build_workouts(program_id, workouts, exercise_ids))

    print(
        f"Sample programs: {len(pending)} added, {len(PROGRAMS) - len(pending)} skipped."
    )


if __name__ == "__main__":
    asyncio.run(main())
