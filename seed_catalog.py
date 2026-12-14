"""Seed an exercise catalog selection into a migrated database."""

import argparse
import asyncio

from app.db import AsyncSessionLocal
from app.repositories.exercise_repo import ExerciseRepository


async def seed(exercises):
    added = 0
    async with AsyncSessionLocal.begin() as session:
        repository = ExerciseRepository(session)
        for definition in exercises:
            data = {**definition}
            data["muscles"] = [
                {"muscle": muscle, "role": role}
                for muscle, role in definition["muscles"]
            ]
            if await repository.create(data, user_id=None) is not None:
                added += 1

    print(f"Done — {added} exercises added, {len(exercises) - added} skipped.")


def main():
    from seed_exercises_expanded import EXERCISES as expanded
    from seed_exercises_n import EXERCISES as core
    from seed_ppl import EXERCISES as ppl

    core_names = {exercise["name"] for exercise in core}
    default = [
        *core,
        *(exercise for exercise in ppl if exercise["name"] not in core_names),
        *expanded,
    ]
    selections = {"core": core, "ppl": ppl, "default": default}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", choices=selections)
    args = parser.parse_args()
    asyncio.run(seed(selections[args.selection]))


if __name__ == "__main__":
    main()
