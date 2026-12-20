"""Seed an exercise catalog selection into a migrated database."""

import argparse
import asyncio

from app.db.cli import AsyncSessionLocal
from app.exercise_catalog import SELECTIONS
from app.services.official_exercises import seed_exercises


async def seed(selection):
    exercises = SELECTIONS[selection]
    async with AsyncSessionLocal.begin() as session:
        added = await seed_exercises(
            session, exercises, additive=selection != "default"
        )
    print(f"Done — {added} exercises added, {len(exercises) - added} existing.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", choices=SELECTIONS)
    args = parser.parse_args()
    asyncio.run(seed(args.selection))


if __name__ == "__main__":
    main()
