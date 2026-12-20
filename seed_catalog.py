"""Seed an exercise catalog selection into a migrated database."""

import argparse
import asyncio

from app.db.cli import AsyncSessionLocal
from app.exercise_catalog import SELECTIONS
from app.repositories.exercise_repo import ExerciseRepository


async def seed_exercises(session, exercises):
    repository = ExerciseRepository(session)
    added = 0
    for row in exercises:
        if await repository.create(row, user_id=None) is not None:
            added += 1
    return added


async def seed(exercises):
    async with AsyncSessionLocal.begin() as session:
        added = await seed_exercises(session, exercises)
    print(f"Done — {added} exercises added, {len(exercises) - added} skipped.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", choices=SELECTIONS)
    args = parser.parse_args()
    asyncio.run(seed(SELECTIONS[args.selection]))


if __name__ == "__main__":
    main()
