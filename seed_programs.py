"""Seed the Local Developer training plans after seeding the exercise catalog."""

import asyncio
from dataclasses import dataclass
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select

from app import is_prod
from app.auth.adapters import LocalAuthAdapter
from app.db import AsyncSessionLocal
from app.db.models import Exercise, Program, Workout, WorkoutExercise
from app.repositories.user_repo import UserRepository
from app.services.user_writes import lock_user_writes


@dataclass(frozen=True)
class WorkoutTemplate:
    name: str
    notes: str
    exercises: tuple[tuple[str, int, int, int], ...]  # name, sets, reps, rest seconds


@dataclass(frozen=True)
class ProgramTemplate:
    key: str
    name: str
    description: str
    workouts: tuple[WorkoutTemplate, ...]


PROGRAMS = (
    ProgramTemplate(
        "mentzer-inspired",
        "Mentzer-Inspired Low Volume",
        "An original Mike Mentzer-inspired split built around brief sessions, "
        "high effort and recovery. Alternate Upper and Lower about twice a week, "
        "with at least two rest days between sessions. After warm-up sets, perform "
        "one controlled work set per exercise and stop with about one clean rep left.",
        (
            WorkoutTemplate(
                "Low Volume Upper",
                "Warm up with progressively heavier sets before your first press "
                "and pull. Lower each rep under control and end the set if form slips.",
                (
                    ("Dumbbell Bench Press", 1, 8, 180),
                    ("Lat Pulldown", 1, 8, 150),
                    ("Seated Cable Row", 1, 10, 120),
                    ("Lateral Raise", 1, 12, 90),
                    ("Tricep Pushdown", 1, 10, 90),
                    ("Dumbbell Curl", 1, 10, 90),
                ),
            ),
            WorkoutTemplate(
                "Low Volume Lower",
                "Do progressively heavier warm-up sets on Leg Press. Keep the "
                "Romanian Deadlift about two clean reps short of failure.",
                (
                    ("Leg Press", 1, 10, 180),
                    ("Romanian Deadlift", 1, 8, 180),
                    ("Leg Curl", 1, 12, 120),
                    ("Calf Raise", 1, 12, 90),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "full-body-ab",
        "Full Body A/B",
        "Alternate A and B on two or three nonconsecutive days per week. "
        "Start with about two clean reps in reserve and add a small amount of "
        "weight when every prescribed set reaches its target with good form.",
        (
            WorkoutTemplate(
                "Full Body A",
                "Warm up the squat and bench press. Count split squat reps per leg.",
                (
                    ("Barbell Squat", 3, 6, 180),
                    ("Barbell Bench Press", 3, 8, 150),
                    ("Seated Cable Row", 3, 10, 120),
                    ("Bulgarian Split Squat", 2, 8, 120),
                    ("Leg Curl", 2, 12, 90),
                ),
            ),
            WorkoutTemplate(
                "Full Body B",
                "Warm up the Romanian Deadlift, then use a controlled lowering phase.",
                (
                    ("Romanian Deadlift", 3, 8, 180),
                    ("Overhead Press", 3, 8, 150),
                    ("Lat Pulldown", 3, 10, 120),
                    ("Leg Press", 3, 10, 150),
                    ("Calf Raise", 2, 15, 90),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "upper-lower",
        "Upper / Lower",
        "Repeat the Upper and Lower Workouts twice a week, with a rest day "
        "between each pair. Leave about two clean reps in reserve on each set.",
        (
            WorkoutTemplate(
                "Upper",
                "Warm up the bench press, then keep the row strict and controlled.",
                (
                    ("Barbell Bench Press", 3, 6, 180),
                    ("Barbell Row", 3, 8, 150),
                    ("Dumbbell Shoulder Press", 3, 8, 120),
                    ("Lat Pulldown", 3, 10, 120),
                    ("Lateral Raise", 2, 12, 75),
                    ("Dumbbell Curl", 2, 12, 75),
                    ("Tricep Pushdown", 2, 12, 75),
                ),
            ),
            WorkoutTemplate(
                "Lower",
                "Build up to your working weight on the squat and Romanian Deadlift.",
                (
                    ("Barbell Squat", 3, 6, 180),
                    ("Romanian Deadlift", 3, 8, 180),
                    ("Leg Press", 2, 10, 120),
                    ("Leg Curl", 2, 12, 90),
                    ("Calf Raise", 3, 12, 90),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "push-pull-legs",
        "Push / Pull / Legs",
        "Train Push, Pull and Legs once each per week, with rest days as needed. "
        "Add weight in small increments once you reach all the prescribed reps "
        "with about two clean reps in reserve.",
        (
            WorkoutTemplate(
                "Push",
                "Do progressively heavier warm-up sets before the first press.",
                (
                    ("Barbell Bench Press", 3, 8, 150),
                    ("Incline Dumbbell Press", 3, 10, 120),
                    ("Dumbbell Shoulder Press", 2, 10, 120),
                    ("Lateral Raise", 3, 12, 75),
                    ("Tricep Pushdown", 3, 12, 75),
                ),
            ),
            WorkoutTemplate(
                "Pull",
                "Use a controlled return on the pulldown and rows. Count dumbbell row reps per arm.",
                (
                    ("Lat Pulldown", 3, 8, 120),
                    ("Seated Cable Row", 3, 10, 120),
                    ("Single Arm Dumbbell Row", 2, 12, 90),
                    ("Face Pull", 2, 15, 75),
                    ("Hammer Curl", 3, 12, 75),
                ),
            ),
            WorkoutTemplate(
                "Legs",
                "Count split squat reps per leg. Warm up before the first working set.",
                (
                    ("Hack Squat", 3, 8, 180),
                    ("Romanian Deadlift", 3, 8, 180),
                    ("Bulgarian Split Squat", 2, 10, 120),
                    ("Leg Curl", 2, 12, 90),
                    ("Calf Raise", 3, 15, 90),
                ),
            ),
        ),
    ),
)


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

        existing_ids = set(
            await session.scalars(select(Program.id).where(Program.user_id == owner.id))
        )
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
            if program_id not in existing_ids:
                pending.append((program_id, template))

        names = {
            name
            for _, template in pending
            for workout in template.workouts
            for name, *_ in workout.exercises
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
                    workouts=[
                        Workout(
                            name=workout.name,
                            notes=workout.notes,
                            day_number=day,
                            exercises=[
                                WorkoutExercise(
                                    exercise=exercises[name],
                                    position=position,
                                    sets=sets,
                                    reps=reps,
                                    rest_seconds=rest,
                                )
                                for position, (name, sets, reps, rest) in enumerate(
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
