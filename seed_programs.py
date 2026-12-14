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
class ExerciseTemplate:
    name: str
    sets: int
    reps: int
    rest_seconds: int


@dataclass(frozen=True)
class WorkoutTemplate:
    name: str
    notes: str
    exercises: tuple[ExerciseTemplate, ...]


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
                    ExerciseTemplate(
                        "Dumbbell Bench Press", sets=1, reps=8, rest_seconds=180
                    ),
                    ExerciseTemplate("Lat Pulldown", sets=1, reps=8, rest_seconds=150),
                    ExerciseTemplate(
                        "Seated Cable Row", sets=1, reps=10, rest_seconds=120
                    ),
                    ExerciseTemplate("Lateral Raise", sets=1, reps=12, rest_seconds=90),
                    ExerciseTemplate(
                        "Tricep Pushdown", sets=1, reps=10, rest_seconds=90
                    ),
                    ExerciseTemplate("Dumbbell Curl", sets=1, reps=10, rest_seconds=90),
                ),
            ),
            WorkoutTemplate(
                "Low Volume Lower",
                "Do progressively heavier warm-up sets on Leg Press. Keep the "
                "Romanian Deadlift about two clean reps short of failure.",
                (
                    ExerciseTemplate("Leg Press", sets=1, reps=10, rest_seconds=180),
                    ExerciseTemplate(
                        "Romanian Deadlift", sets=1, reps=8, rest_seconds=180
                    ),
                    ExerciseTemplate("Leg Curl", sets=1, reps=12, rest_seconds=120),
                    ExerciseTemplate("Calf Raise", sets=1, reps=12, rest_seconds=90),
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
                    ExerciseTemplate("Barbell Squat", sets=3, reps=6, rest_seconds=180),
                    ExerciseTemplate(
                        "Barbell Bench Press", sets=3, reps=8, rest_seconds=150
                    ),
                    ExerciseTemplate(
                        "Seated Cable Row", sets=3, reps=10, rest_seconds=120
                    ),
                    ExerciseTemplate(
                        "Bulgarian Split Squat", sets=2, reps=8, rest_seconds=120
                    ),
                    ExerciseTemplate("Leg Curl", sets=2, reps=12, rest_seconds=90),
                ),
            ),
            WorkoutTemplate(
                "Full Body B",
                "Warm up the Romanian Deadlift, then use a controlled lowering phase.",
                (
                    ExerciseTemplate(
                        "Romanian Deadlift", sets=3, reps=8, rest_seconds=180
                    ),
                    ExerciseTemplate(
                        "Overhead Press", sets=3, reps=8, rest_seconds=150
                    ),
                    ExerciseTemplate("Lat Pulldown", sets=3, reps=10, rest_seconds=120),
                    ExerciseTemplate("Leg Press", sets=3, reps=10, rest_seconds=150),
                    ExerciseTemplate("Calf Raise", sets=2, reps=15, rest_seconds=90),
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
                    ExerciseTemplate(
                        "Barbell Bench Press", sets=3, reps=6, rest_seconds=180
                    ),
                    ExerciseTemplate("Barbell Row", sets=3, reps=8, rest_seconds=150),
                    ExerciseTemplate(
                        "Dumbbell Shoulder Press", sets=3, reps=8, rest_seconds=120
                    ),
                    ExerciseTemplate("Lat Pulldown", sets=3, reps=10, rest_seconds=120),
                    ExerciseTemplate("Lateral Raise", sets=2, reps=12, rest_seconds=75),
                    ExerciseTemplate("Dumbbell Curl", sets=2, reps=12, rest_seconds=75),
                    ExerciseTemplate(
                        "Tricep Pushdown", sets=2, reps=12, rest_seconds=75
                    ),
                ),
            ),
            WorkoutTemplate(
                "Lower",
                "Build up to your working weight on the squat and Romanian Deadlift.",
                (
                    ExerciseTemplate("Barbell Squat", sets=3, reps=6, rest_seconds=180),
                    ExerciseTemplate(
                        "Romanian Deadlift", sets=3, reps=8, rest_seconds=180
                    ),
                    ExerciseTemplate("Leg Press", sets=2, reps=10, rest_seconds=120),
                    ExerciseTemplate("Leg Curl", sets=2, reps=12, rest_seconds=90),
                    ExerciseTemplate("Calf Raise", sets=3, reps=12, rest_seconds=90),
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
                    ExerciseTemplate(
                        "Barbell Bench Press", sets=3, reps=8, rest_seconds=150
                    ),
                    ExerciseTemplate(
                        "Incline Dumbbell Press", sets=3, reps=10, rest_seconds=120
                    ),
                    ExerciseTemplate(
                        "Dumbbell Shoulder Press", sets=2, reps=10, rest_seconds=120
                    ),
                    ExerciseTemplate("Lateral Raise", sets=3, reps=12, rest_seconds=75),
                    ExerciseTemplate(
                        "Tricep Pushdown", sets=3, reps=12, rest_seconds=75
                    ),
                ),
            ),
            WorkoutTemplate(
                "Pull",
                "Use a controlled return on the pulldown and rows. Count dumbbell row reps per arm.",
                (
                    ExerciseTemplate("Lat Pulldown", sets=3, reps=8, rest_seconds=120),
                    ExerciseTemplate(
                        "Seated Cable Row", sets=3, reps=10, rest_seconds=120
                    ),
                    ExerciseTemplate(
                        "Single Arm Dumbbell Row", sets=2, reps=12, rest_seconds=90
                    ),
                    ExerciseTemplate("Face Pull", sets=2, reps=15, rest_seconds=75),
                    ExerciseTemplate("Hammer Curl", sets=3, reps=12, rest_seconds=75),
                ),
            ),
            WorkoutTemplate(
                "Legs",
                "Count split squat reps per leg. Warm up before the first working set.",
                (
                    ExerciseTemplate("Hack Squat", sets=3, reps=8, rest_seconds=180),
                    ExerciseTemplate(
                        "Romanian Deadlift", sets=3, reps=8, rest_seconds=180
                    ),
                    ExerciseTemplate(
                        "Bulgarian Split Squat", sets=2, reps=10, rest_seconds=120
                    ),
                    ExerciseTemplate("Leg Curl", sets=2, reps=12, rest_seconds=90),
                    ExerciseTemplate("Calf Raise", sets=3, reps=15, rest_seconds=90),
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
