"""
Seed script for the core exercise library.
Run with: uv run python -m seed_exercises
Idempotent — skips exercises that already exist by name.
"""
import asyncio
from sqlalchemy import select
from app.db import engine
from app.db.models.exercise import Exercise, ExerciseMuscle, ExerciseCategory, Equipment, MuscleGroup, MuscleRole
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker

AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

EXERCISES = [
    {
        "name": "Barbell Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The foundational horizontal pressing movement for chest, shoulder, and tricep development.",
        "instructions": "Lie flat on the bench with eyes under the bar\nGrip the bar slightly wider than shoulder width\nUnrack and lower the bar to your lower chest with control\nPress back up to full extension, keeping shoulders packed",
        "video_url": "https://www.youtube.com/watch?v=vcBig73ojpE",
        "muscles": [
            (MuscleGroup.CHEST,       MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Barbell Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The king of lower body exercises. Builds quad, glute, and overall leg mass and strength.",
        "instructions": "Bar rests on upper traps, feet shoulder width apart\nBrace core and initiate with hips back and down\nDescend until hips are at or below parallel\nDrive through full foot to stand, keeping chest up",
        "video_url": "https://www.youtube.com/watch?v=Dy28eq2PjcM",
        "muscles": [
            (MuscleGroup.QUADS,      MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,     MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS,  MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The ultimate posterior chain compound lift. Builds total body strength and muscle.",
        "instructions": "Stand with bar over mid-foot, hip width stance\nHinge down and grip just outside legs\nCreate tension by pushing the floor away, not pulling the bar\nLock out hips and knees at the top, lower with control",
        "video_url": "https://www.youtube.com/watch?v=op9kVnSso6Q",
        "muscles": [
            (MuscleGroup.HAMSTRINGS,     MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.PRIMARY),
            (MuscleGroup.QUADS,          MuscleRole.SECONDARY),
            (MuscleGroup.LATS,           MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS,          MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Overhead Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A vertical pressing movement that builds shoulder mass and overhead strength.",
        "instructions": "Stand with bar at collarbone height, grip just outside shoulders\nBrace core and glutes\nPress bar overhead to full lockout\nLower back to starting position with control",
        "video_url": "https://www.youtube.com/watch?v=2yjwXTZQDDI",
        "muscles": [
            (MuscleGroup.FRONT_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.SIDE_DELTS,  MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS,       MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Barbell Row",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A heavy compound rowing movement for building thickness and strength across the back.",
        "instructions": "Hinge at hips until torso is roughly parallel to floor\nGrip bar just outside legs with overhand grip\nPull bar to lower chest/upper abdomen\nControl the descent — don't just drop it",
        "video_url": "https://www.youtube.com/watch?v=FWJR5Ve8bnQ",
        "muscles": [
            (MuscleGroup.LATS,       MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS,  MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS,     MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS,      MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Romanian Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A hip hinge movement that builds hamstring and glute strength through a long range of motion.",
        "instructions": "Stand holding bar at hips with overhand grip\nHinge at hips, pushing them back as bar travels down the legs\nFeel the hamstring stretch, then drive hips forward to stand\nKeep bar close, back flat throughout",
        "video_url": "https://www.youtube.com/watch?v=JCXUYuzwNrM",
        "muscles": [
            (MuscleGroup.HAMSTRINGS,     MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Hip Thrust",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "The most effective glute isolation exercise, loading the glutes at peak contraction.",
        "instructions": "Sit with upper back against bench, bar across hips\nFeet flat on floor, shoulder width apart\nDrive hips up to full extension, squeezing glutes hard at the top\nLower with control until hips nearly touch floor",
        "video_url": "https://www.youtube.com/watch?v=xDmFkJxPzeM",
        "muscles": [
            (MuscleGroup.GLUTES,     MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS,  MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Incline Dumbbell Press",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "Targets the upper chest with dumbbells on an incline bench for a fuller range of motion.",
        "instructions": "Set bench to 30–45 degrees\nHold dumbbells at shoulder height\nPress up and slightly inward to full extension\nLower with control through full range",
        "video_url": "https://www.youtube.com/watch?v=8iPEnn-ltC8",
        "muscles": [
            (MuscleGroup.CHEST,       MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Bulgarian Split Squat",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A unilateral leg exercise that builds quad and glute strength while improving balance.",
        "instructions": "Rest rear foot on bench, hold dumbbells at sides\nLower front leg until rear knee nearly touches the floor\nFront shin stays relatively vertical\nDrive through front heel to stand",
        "video_url": "https://www.youtube.com/watch?v=2C-uNgKwPLE",
        "muscles": [
            (MuscleGroup.QUADS,      MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,     MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS,  MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Lateral Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "An isolation exercise for the side delts that widens the shoulder silhouette.",
        "instructions": "Hold dumbbells at sides with a slight elbow bend\nRaise arms out to the sides to shoulder height\nPause briefly at the top\nLower with control — don't let them drop",
        "video_url": "https://www.youtube.com/watch?v=3VcKaXpzqRo",
        "muscles": [
            (MuscleGroup.SIDE_DELTS,  MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Pull-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A foundational upper body pulling movement that builds width and strength across the back.",
        "instructions": "Hang from bar with overhand grip, slightly wider than shoulders\nDepress and retract shoulder blades to initiate\nPull until chin clears the bar\nLower with full control to a dead hang",
        "video_url": "https://www.youtube.com/watch?v=eGo4IYlbE5g",
        "muscles": [
            (MuscleGroup.LATS,       MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS,     MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.RHOMBOIDS,  MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Face Pull",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A rear delt and external rotation exercise that is essential for shoulder health and posture.",
        "instructions": "Set cable to face height with rope attachment\nGrip rope with thumbs facing you\nPull to face, separating hands and externally rotating at the top\nHold briefly at end range, control back",
        "video_url": "https://www.youtube.com/watch?v=rep-qVOkqgk",
        "muscles": [
            (MuscleGroup.REAR_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS,  MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS,      MuscleRole.SECONDARY),
        ],
    },
]


async def seed():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Exercise.name))
        existing_names = set(result.scalars().all())

        added = 0
        skipped = 0

        for data in EXERCISES:
            if data["name"] in existing_names:
                skipped += 1
                continue

            exercise = Exercise(
                name=data["name"],
                category=data["category"],
                equipment=data["equipment"],
                description=data.get("description"),
                instructions=data.get("instructions"),
                video_url=data.get("video_url"),
            )
            session.add(exercise)
            await session.flush()

            for muscle_group, role in data["muscles"]:
                session.add(ExerciseMuscle(
                    exercise_id=exercise.id,
                    muscle=muscle_group,
                    role=role,
                ))

            added += 1

        await session.commit()
        print(f"Done — {added} exercises added, {skipped} skipped.")


if __name__ == "__main__":
    asyncio.run(seed())
