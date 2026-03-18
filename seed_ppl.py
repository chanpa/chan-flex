"""
Seed script for a Push / Pull / Legs exercise library.
Run with: uv run python -m seed_ppl
Idempotent — skips exercises that already exist by name.
"""
import asyncio
from sqlalchemy import select
from app.db import engine
from app.db.models.exercise import Exercise, ExerciseMuscle, ExerciseCategory, Equipment, MuscleGroup, MuscleRole
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker
import uuid

AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

EXERCISES = [

    # ── PUSH ──────────────────────────────────────────────────────

    {
        "name": "Barbell Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The king of chest exercises. A horizontal pressing movement that builds mass and strength across the chest, shoulders, and triceps.",
        "instructions": "Lie flat on the bench with eyes under the bar\nGrip the bar slightly wider than shoulder width\nUnrack and lower the bar to your lower chest with control\nPress back up to full extension, keeping shoulders packed",
        "video_url": "https://www.youtube.com/watch?v=vcBig73ojpE",
        "muscles": [
            (MuscleGroup.CHEST,       MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Incline Barbell Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "An incline variation that shifts emphasis to the upper chest and front delts.",
        "instructions": "Set bench to 30–45 degrees\nGrip slightly wider than shoulder width\nLower bar to upper chest\nPress back to full extension",
        "video_url": "https://www.youtube.com/watch?v=jPLdzuHckI8",
        "muscles": [
            (MuscleGroup.CHEST,       MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Dumbbell Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A chest press using dumbbells allowing greater range of motion and independent arm movement.",
        "instructions": "Lie flat on bench holding dumbbells at chest height\nPress up and slightly inward to full extension\nLower with control through full range of motion\nKeep shoulders retracted throughout",
        "video_url": "https://www.youtube.com/watch?v=VmB1G1K7v94",
        "muscles": [
            (MuscleGroup.CHEST,       MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Incline Dumbbell Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "Targets the upper chest with dumbbells on an incline bench.",
        "instructions": "Set bench to 30–45 degrees\nHold dumbbells at shoulder height\nPress up and slightly inward\nLower with control",
        "video_url": "https://www.youtube.com/watch?v=8iPEnn-ltC8",
        "muscles": [
            (MuscleGroup.CHEST,       MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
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
        "name": "Dumbbell Shoulder Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A seated or standing overhead press with dumbbells for shoulder development.",
        "instructions": "Hold dumbbells at shoulder height, palms facing forward\nPress up to full extension\nLower with control back to shoulder height\nKeep core braced throughout",
        "video_url": "https://www.youtube.com/watch?v=qEwKCR5JCog",
        "muscles": [
            (MuscleGroup.FRONT_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.SIDE_DELTS,  MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS,     MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Lateral Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "An isolation exercise for the side delts that widens the shoulder silhouette.",
        "instructions": "Hold dumbbells at sides with slight elbow bend\nRaise arms out to the sides to shoulder height\nPause briefly at the top\nLower with control",
        "video_url": "https://www.youtube.com/watch?v=3VcKaXpzqRo",
        "muscles": [
            (MuscleGroup.SIDE_DELTS,  MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Cable Lateral Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A lateral raise using a cable for constant tension throughout the range of motion.",
        "instructions": "Set cable to lowest position, hold handle with cross-body arm\nRaise arm out to the side to shoulder height\nControl the descent\nComplete reps then switch sides",
        "video_url": "https://www.youtube.com/watch?v=PPMiCSMBNu0",
        "muscles": [
            (MuscleGroup.SIDE_DELTS,  MuscleRole.PRIMARY),
        ],
    },
    {
        "name": "Tricep Pushdown",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable isolation exercise for the triceps using a rope or bar attachment.",
        "instructions": "Set cable to high position with rope or bar attachment\nGrip attachment, tuck elbows to sides\nExtend arms to full lockout\nControl the return",
        "video_url": "https://www.youtube.com/watch?v=2-LAMcpzODU",
        "muscles": [
            (MuscleGroup.TRICEPS,     MuscleRole.PRIMARY),
        ],
    },
    {
        "name": "Overhead Tricep Extension",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A tricep isolation exercise that places the long head under a full stretch.",
        "instructions": "Hold one dumbbell with both hands overhead\nLower behind head by bending at the elbows\nExtend back to full lockout\nKeep upper arms close to head throughout",
        "video_url": "https://www.youtube.com/watch?v=_gsUck-7M74",
        "muscles": [
            (MuscleGroup.TRICEPS,     MuscleRole.PRIMARY),
        ],
    },
    {
        "name": "Chest Fly",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable fly that isolates the chest through a wide arc with constant tension.",
        "instructions": "Set cables to high position, stand in the middle\nWith slight elbow bend, bring hands together in front of chest\nControl the stretch as you open back out\nFocus on squeezing the chest at the top",
        "video_url": "https://www.youtube.com/watch?v=taI4XduLpTk",
        "muscles": [
            (MuscleGroup.CHEST,       MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.TERTIARY),
        ],
    },

    # ── PULL ──────────────────────────────────────────────────────

    {
        "name": "Pull-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A foundational upper body pulling movement that builds width and strength in the back.",
        "instructions": "Hang from bar with overhand grip, slightly wider than shoulders\nDepress and retract shoulder blades to initiate\nPull until chin clears the bar\nLower with full control to dead hang",
        "video_url": "https://www.youtube.com/watch?v=eGo4IYlbE5g",
        "muscles": [
            (MuscleGroup.LATS,        MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS,      MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS,  MuscleRole.SECONDARY),
            (MuscleGroup.RHOMBOIDS,   MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Chin-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "An underhand grip pull-up variation with greater bicep involvement.",
        "instructions": "Hang from bar with supinated grip, shoulder width\nPull until chin clears the bar\nFocus on driving elbows down and back\nLower with full control",
        "video_url": "https://www.youtube.com/watch?v=52SRspnQnA8",
        "muscles": [
            (MuscleGroup.LATS,        MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS,      MuscleRole.PRIMARY),
            (MuscleGroup.REAR_DELTS,  MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Barbell Row",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A heavy compound rowing movement for building thickness and strength in the back.",
        "instructions": "Hinge at hips until torso is roughly parallel to floor\nGrip bar just outside legs with overhand grip\nPull bar to lower chest/upper abdomen\nControl the descent",
        "video_url": "https://www.youtube.com/watch?v=FWJR5Ve8bnQ",
        "muscles": [
            (MuscleGroup.LATS,        MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS,   MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS,  MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS,      MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS,       MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Seated Cable Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable row that allows constant tension and a full stretch at the bottom.",
        "instructions": "Sit at cable row station, feet on platform\nGrip handle, sit tall with slight forward lean\nPull handle to abdomen, driving elbows back\nControl forward to full stretch before next rep",
        "video_url": "https://www.youtube.com/watch?v=GZbfZ033f74",
        "muscles": [
            (MuscleGroup.LATS,        MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS,   MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS,  MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS,      MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Lat Pulldown",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable pulldown targeting the lats, great for building width.",
        "instructions": "Grip bar wider than shoulders, sit with thighs under pads\nLean back slightly and depress shoulder blades\nPull bar to upper chest, driving elbows down\nControl the return to full arm extension",
        "video_url": "https://www.youtube.com/watch?v=CAwf7n6Luuc",
        "muscles": [
            (MuscleGroup.LATS,        MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS,      MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS,  MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Single Arm Dumbbell Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A unilateral row that allows heavy loading and a full range of motion.",
        "instructions": "Place one knee and hand on bench for support\nHold dumbbell in opposite hand, arm extended\nPull dumbbell to hip, driving elbow back\nLower with full control to full stretch",
        "video_url": "https://www.youtube.com/watch?v=pYcpY20QaE8",
        "muscles": [
            (MuscleGroup.LATS,        MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS,   MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS,  MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS,      MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Face Pull",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A rear delt and external rotation exercise important for shoulder health.",
        "instructions": "Set cable to face height with rope attachment\nGrip rope with thumbs facing you\nPull to face, separating hands and externally rotating\nHold briefly at end range, control back",
        "video_url": "https://www.youtube.com/watch?v=rep-qVOkqgk",
        "muscles": [
            (MuscleGroup.REAR_DELTS,  MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS,   MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS,       MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Barbell Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A classic bicep mass builder using a barbell for heavy loading.",
        "instructions": "Stand holding barbell with supinated grip, shoulder width\nCurl bar to shoulder height, keeping elbows tucked\nSqueeze at the top\nLower with control to full extension",
        "video_url": "https://www.youtube.com/watch?v=kwG2ipFRgfo",
        "muscles": [
            (MuscleGroup.BICEPS,      MuscleRole.PRIMARY),
            (MuscleGroup.BRACHIALIS,  MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS,    MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Dumbbell Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A unilateral bicep curl allowing independent arm training and supination.",
        "instructions": "Hold dumbbells at sides with neutral grip\nCurl up while rotating palms to face ceiling\nSqueeze at top\nLower with full control",
        "video_url": "https://www.youtube.com/watch?v=ykJmrZ5v0Oo",
        "muscles": [
            (MuscleGroup.BICEPS,      MuscleRole.PRIMARY),
            (MuscleGroup.BRACHIALIS,  MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Hammer Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A neutral grip curl targeting the brachialis and brachioradialis alongside the bicep.",
        "instructions": "Hold dumbbells with neutral grip (palms facing each other)\nCurl without rotating the wrist\nSqueeze at the top\nLower with control",
        "video_url": "https://www.youtube.com/watch?v=zC3nLlEvin4",
        "muscles": [
            (MuscleGroup.BRACHIALIS,  MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS,      MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS,    MuscleRole.SECONDARY),
        ],
    },

    # ── LEGS ──────────────────────────────────────────────────────

    {
        "name": "Barbell Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The foundational lower body compound movement for quad, glute and overall leg development.",
        "instructions": "Bar rests on upper traps, feet shoulder width apart\nBreath, brace core, and initiate with hips back and down\nDescend until hips are at or below parallel\nDrive through full foot to stand, keeping chest up",
        "video_url": "https://www.youtube.com/watch?v=Dy28eq2PjcM",
        "muscles": [
            (MuscleGroup.QUADS,          MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS,     MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS,      MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Romanian Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A hip hinge movement that builds hamstring and glute strength through a long range of motion.",
        "instructions": "Stand holding bar at hips with overhand grip\nHinge at hips, pushing them back as bar travels down legs\nFeel hamstring stretch, then drive hips forward to stand\nKeep bar close, back flat throughout",
        "video_url": "https://www.youtube.com/watch?v=JCXUYuzwNrM",
        "muscles": [
            (MuscleGroup.HAMSTRINGS,     MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The ultimate posterior chain compound lift — builds total body strength and muscle.",
        "instructions": "Stand with bar over mid-foot, hip width stance\nHinge down and grip just outside legs\nCreate tension by pushing floor away, not pulling bar up\nLock out hips and knees at the top, lower with control",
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
        "name": "Leg Press",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine-based quad dominant compound movement allowing heavy loading without spinal compression.",
        "instructions": "Sit in machine with feet shoulder width on platform\nRelease safety and lower sled until knees reach 90 degrees\nPress through full foot back to near lockout\nDon't lock knees fully at the top",
        "video_url": "https://www.youtube.com/watch?v=IZxyjW7MPJQ",
        "muscles": [
            (MuscleGroup.QUADS,          MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS,     MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS,      MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Hack Squat",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine squat that isolates the quads with less lower back involvement.",
        "instructions": "Position back against pad, feet shoulder width on platform\nRelease safety and descend until thighs are parallel\nPress through heels back to start\nKeep lower back pressed against pad throughout",
        "video_url": "https://www.youtube.com/watch?v=0tn5K9NlCfo",
        "muscles": [
            (MuscleGroup.QUADS,          MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS,      MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Bulgarian Split Squat",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A unilateral leg exercise that builds quad and glute strength while improving balance.",
        "instructions": "Rest rear foot on bench, hold dumbbells at sides\nLower front leg until rear knee nearly touches floor\nFront shin stays relatively vertical\nDrive through front heel to stand",
        "video_url": "https://www.youtube.com/watch?v=2C-uNgKwPLE",
        "muscles": [
            (MuscleGroup.QUADS,          MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS,     MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS,      MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Leg Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine isolation exercise for the hamstrings.",
        "instructions": "Lie face down on machine, pad resting on lower calves\nCurl heels toward glutes through full range\nHold briefly at top\nLower with control",
        "video_url": "https://www.youtube.com/watch?v=1Tq3QdYUuHs",
        "muscles": [
            (MuscleGroup.HAMSTRINGS,     MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Leg Extension",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine isolation exercise for the quadriceps.",
        "instructions": "Sit in machine with pad resting on lower shins\nExtend legs to full lockout\nHold briefly at top, squeezing quads\nLower with control",
        "video_url": "https://www.youtube.com/watch?v=YyvSfVjQeL0",
        "muscles": [
            (MuscleGroup.QUADS,          MuscleRole.PRIMARY),
        ],
    },
    {
        "name": "Hip Thrust",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "The most effective glute isolation exercise, loading the glutes at peak contraction.",
        "instructions": "Sit with upper back against bench, bar across hips\nFeet flat on floor, shoulder width\nDrive hips up to full extension, squeezing glutes hard\nLower with control until hips nearly touch floor",
        "video_url": "https://www.youtube.com/watch?v=xDmFkJxPzeM",
        "muscles": [
            (MuscleGroup.GLUTES,         MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS,     MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS,      MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Calf Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A calf isolation exercise targeting the gastrocnemius and soleus.",
        "instructions": "Stand on platform with heels hanging off edge\nRaise onto toes as high as possible\nHold briefly at top\nLower heels below platform level for full stretch",
        "video_url": "https://www.youtube.com/watch?v=-M4-G8p1fCI",
        "muscles": [
            (MuscleGroup.CALF,           MuscleRole.PRIMARY),
            (MuscleGroup.ACHILLES,       MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Walking Lunge",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A dynamic unilateral leg exercise building quad, glute and balance.",
        "instructions": "Hold dumbbells at sides, stand tall\nStep forward and lower back knee toward floor\nPush through front heel and step forward into next rep\nKeep torso upright throughout",
        "video_url": "https://www.youtube.com/watch?v=L8fvypPrzzs",
        "muscles": [
            (MuscleGroup.QUADS,          MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES,         MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS,     MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS,      MuscleRole.TERTIARY),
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
                id=str(uuid.uuid4()),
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
