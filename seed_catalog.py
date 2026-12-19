"""Seed an exercise catalog selection into a migrated database."""

import argparse
import asyncio

from app.db.cli import AsyncSessionLocal
from app.exercise_catalog import SELECTIONS
from app.repositories.exercise_repo import ExerciseRepository
from app.services.exercise_revisions import official_id


async def seed(exercises):
    added = 0
    async with AsyncSessionLocal.begin() as session:
        repository = ExerciseRepository(session)
        for definition in exercises:
            if (
                await repository.create(
                    dict(definition, id=official_id(definition["name"])), user_id=None
                )
                is not None
            ):
                added += 1

    print(f"Done — {added} exercises added, {len(exercises) - added} skipped.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", choices=SELECTIONS)
    args = parser.parse_args()
    asyncio.run(seed(SELECTIONS[args.selection]))


if __name__ == "__main__":
    main()
