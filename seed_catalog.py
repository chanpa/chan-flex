"""Seed an exercise catalog selection into a migrated database."""

import argparse
import asyncio

from app.db import AsyncSessionLocal
from app.repositories.exercise_repo import ExerciseRepository
from seed_exercise_definitions import SELECTIONS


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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", choices=SELECTIONS)
    args = parser.parse_args()
    asyncio.run(seed(SELECTIONS[args.selection]))


if __name__ == "__main__":
    main()
