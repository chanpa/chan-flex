"""Seed the Local Developer training plans after seeding the exercise catalog."""

import asyncio
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select

from app import is_prod
from app.auth.adapters import LocalAuthAdapter
from app.db import AsyncSessionLocal
from app.db.models import Exercise, Program, Workout, WorkoutExercise
from app.db.models.official_program import recommended_rest_days
from app.official_program_templates_v1 import PROGRAMS
from app.repositories.user_repo import UserRepository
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
                pending.append((program_id, template))

        names = {
            exercise.name
            for _, template in pending
            for workout in template.workouts
            for exercise in workout.exercises
        }
        exercises = {
            exercise.name: exercise
            for exercise in await session.scalars(
                select(Exercise).where(Exercise.name.in_(names))
            )
        }
        if missing := names - exercises.keys():
            raise SystemExit(
                "Seed the exercise catalog first. Missing: "
                + ", ".join(sorted(missing))
            )

        for program_id, template in pending:
            session.add(
                Program(
                    id=program_id,
                    user_id=owner.id,
                    name=template.name,
                    description=template.description,
                    rest_days=recommended_rest_days(template.key),
                    workouts=[
                        Workout(
                            name=workout.name,
                            notes=workout.notes,
                            day_number=day,
                            exercises=[
                                WorkoutExercise(
                                    exercise=exercises[exercise.name],
                                    position=position,
                                    sets=exercise.sets,
                                    reps=exercise.reps,
                                    rest_seconds=exercise.rest_seconds,
                                )
                                for position, exercise in enumerate(
                                    workout.exercises, start=1
                                )
                            ],
                        )
                        for day, workout in enumerate(template.workouts, start=1)
                    ],
                )
            )

    print(
        f"Sample programs: {len(pending)} added, {len(PROGRAMS) - len(pending)} skipped."
    )


if __name__ == "__main__":
    asyncio.run(main())
