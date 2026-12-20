"""Exercise definitions shared by seeding and following Programs."""

from app.db.models.exercise import (
    ActivityType,
    Equipment,
    ExerciseCategory,
    ExerciseType,
    MuscleGroup,
    MuscleRole,
)
from app.isometric_exercises import HOLDS
from app.official_exercise import validate_definition
from app.services.exercise_revisions import official_id

CORE_EXERCISES = [
    {
        "key": "Barbell Bench Press",
        "requirements": ["barbell", "plates", "rack", "bench"],
        "ppl": {
            "description": "The king of chest exercises. A horizontal pressing movement that builds mass and strength across the chest, shoulders, and triceps."
        },
        "name": "Barbell Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The foundational horizontal pressing movement for chest, shoulder, and tricep development.",
        "instructions": "Lie flat on the bench with eyes under the bar\nGrip the bar slightly wider than shoulder width\nUnrack and lower the bar to your lower chest with control\nPress back up to full extension, keeping shoulders packed",
        "video_url": "https://www.youtube.com/watch?v=vcBig73ojpE",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Barbell Squat",
        "requirements": ["barbell", "plates", "rack"],
        "ppl": {
            "description": "The foundational lower body compound movement for quad, glute and overall leg development.",
            "instructions": "Bar rests on upper traps, feet shoulder width apart\nBreath, brace core, and initiate with hips back and down\nDescend until hips are at or below parallel\nDrive through full foot to stand, keeping chest up",
        },
        "name": "Barbell Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The king of lower body exercises. Builds quad, glute, and overall leg mass and strength.",
        "instructions": "Bar rests on upper traps, feet shoulder width apart\nBrace core and initiate with hips back and down\nDescend until hips are at or below parallel\nDrive through full foot to stand, keeping chest up",
        "video_url": "",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Deadlift",
        "requirements": ["barbell", "plates"],
        "ppl": {
            "description": "The ultimate posterior chain compound lift — builds total body strength and muscle.",
            "instructions": "Stand with bar over mid-foot, hip width stance\nHinge down and grip just outside legs\nCreate tension by pushing floor away, not pulling bar up\nLock out hips and knees at the top, lower with control",
        },
        "name": "Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "The ultimate posterior chain compound lift. Builds total body strength and muscle.",
        "instructions": "Stand with bar over mid-foot, hip width stance\nHinge down and grip just outside legs\nCreate tension by pushing the floor away, not pulling the bar\nLock out hips and knees at the top, lower with control",
        "video_url": "https://www.youtube.com/watch?v=AweC3UaM14o",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.QUADS, MuscleRole.SECONDARY),
            (MuscleGroup.LATS, MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Overhead Press",
        "requirements": ["barbell", "plates", "rack"],
        "name": "Overhead Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A vertical pressing movement that builds shoulder mass and overhead strength.",
        "instructions": "Stand with bar at collarbone height, grip just outside shoulders\nBrace core and glutes\nPress bar overhead to full lockout\nLower back to starting position with control",
        "video_url": "https://www.youtube.com/watch?v=G2qpTG1Eh40",
        "muscles": [
            (MuscleGroup.FRONT_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.SIDE_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Barbell Row",
        "requirements": ["barbell", "plates"],
        "ppl": {
            "description": "A heavy compound rowing movement for building thickness and strength in the back.",
            "instructions": "Hinge at hips until torso is roughly parallel to floor\nGrip bar just outside legs with overhand grip\nPull bar to lower chest/upper abdomen\nControl the descent",
        },
        "name": "Barbell Row",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A heavy compound rowing movement for building thickness and strength across the back.",
        "instructions": "Hinge at hips until torso is roughly parallel to floor\nGrip bar just outside legs with overhand grip\nPull bar to lower chest/upper abdomen\nControl the descent — don't just drop it",
        "video_url": "https://www.youtube.com/watch?v=6FZHJGzMFEc",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Romanian Deadlift",
        "requirements": ["barbell", "plates"],
        "ppl": {
            "instructions": "Stand holding bar at hips with overhand grip\nHinge at hips, pushing them back as bar travels down legs\nFeel hamstring stretch, then drive hips forward to stand\nKeep bar close, back flat throughout"
        },
        "name": "Romanian Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A hip hinge movement that builds hamstring and glute strength through a long range of motion.",
        "instructions": "Stand holding bar at hips with overhand grip\nHinge at hips, pushing them back as bar travels down the legs\nFeel the hamstring stretch, then drive hips forward to stand\nKeep bar close, back flat throughout",
        "video_url": "",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Hip Thrust",
        "requirements": ["barbell", "plates", "bench"],
        "ppl": {
            "instructions": "Sit with upper back against bench, bar across hips\nFeet flat on floor, shoulder width\nDrive hips up to full extension, squeezing glutes hard\nLower with control until hips nearly touch floor"
        },
        "name": "Hip Thrust",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "The most effective glute isolation exercise, loading the glutes at peak contraction.",
        "instructions": "Sit with upper back against bench, bar across hips\nFeet flat on floor, shoulder width apart\nDrive hips up to full extension, squeezing glutes hard at the top\nLower with control until hips nearly touch floor",
        "video_url": "https://www.youtube.com/watch?v=xDmFkJxPzeM",
        "muscles": [
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Incline Dumbbell Press",
        "requirements": ["dumbbell", "bench"],
        "ppl": {
            "category": ExerciseCategory.STRENGTH,
            "description": "Targets the upper chest with dumbbells on an incline bench.",
            "instructions": "Set bench to 30–45 degrees\nHold dumbbells at shoulder height\nPress up and slightly inward\nLower with control",
        },
        "name": "Incline Dumbbell Press",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "Targets the upper chest with dumbbells on an incline bench for a fuller range of motion.",
        "instructions": "Set bench to 30–45 degrees\nHold dumbbells at shoulder height\nPress up and slightly inward to full extension\nLower with control through full range",
        "video_url": "https://www.youtube.com/watch?v=5CECBjd7HLQ",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Bulgarian Split Squat",
        "requirements": ["dumbbell", "bench"],
        "ppl": {
            "instructions": "Rest rear foot on bench, hold dumbbells at sides\nLower front leg until rear knee nearly touches floor\nFront shin stays relatively vertical\nDrive through front heel to stand"
        },
        "name": "Bulgarian Split Squat",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A unilateral leg exercise that builds quad and glute strength while improving balance.",
        "instructions": "Rest rear foot on bench, hold dumbbells at sides\nLower front leg until rear knee nearly touches the floor\nFront shin stays relatively vertical\nDrive through front heel to stand",
        "video_url": "",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Lateral Raise",
        "requirements": ["dumbbell"],
        "ppl": {
            "instructions": "Hold dumbbells at sides with slight elbow bend\nRaise arms out to the sides to shoulder height\nPause briefly at the top\nLower with control"
        },
        "name": "Lateral Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "An isolation exercise for the side delts that widens the shoulder silhouette.",
        "instructions": "Hold dumbbells at sides with a slight elbow bend\nRaise arms out to the sides to shoulder height\nPause briefly at the top\nLower with control — don't let them drop",
        "video_url": "",
        "muscles": [
            (MuscleGroup.SIDE_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Pull-Up",
        "requirements": ["pull_up_bar"],
        "ppl": {
            "description": "A foundational upper body pulling movement that builds width and strength in the back.",
            "instructions": "Hang from bar with overhand grip, slightly wider than shoulders\nDepress and retract shoulder blades to initiate\nPull until chin clears the bar\nLower with full control to dead hang",
        },
        "name": "Pull-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A foundational upper body pulling movement that builds width and strength across the back.",
        "instructions": "Hang from bar with overhand grip, slightly wider than shoulders\nDepress and retract shoulder blades to initiate\nPull until chin clears the bar\nLower with full control to a dead hang",
        "video_url": "https://www.youtube.com/watch?v=iWpoegdfgtc",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Face Pull",
        "requirements": ["cable", "rope_attachment"],
        "ppl": {
            "description": "A rear delt and external rotation exercise important for shoulder health.",
            "instructions": "Set cable to face height with rope attachment\nGrip rope with thumbs facing you\nPull to face, separating hands and externally rotating\nHold briefly at end range, control back",
        },
        "name": "Face Pull",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A rear delt and external rotation exercise that is essential for shoulder health and posture.",
        "instructions": "Set cable to face height with rope attachment\nGrip rope with thumbs facing you\nPull to face, separating hands and externally rotating at the top\nHold briefly at end range, control back",
        "video_url": "",
        "muscles": [
            (MuscleGroup.REAR_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS, MuscleRole.SECONDARY),
        ],
    },
]


PPL_EXERCISES = [
    # ── PUSH ──────────────────────────────────────────────────────
    {
        "key": "Incline Barbell Bench Press",
        "requirements": ["barbell", "plates", "rack", "bench"],
        "name": "Incline Barbell Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "An incline variation that shifts emphasis to the upper chest and front delts.",
        "instructions": "Set bench to 30–45 degrees\nGrip slightly wider than shoulder width\nLower bar to upper chest\nPress back to full extension",
        "video_url": "https://www.youtube.com/watch?v=lJ2o89kcnxY",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Bench Press",
        "requirements": ["dumbbell", "bench"],
        "name": "Dumbbell Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A chest press using dumbbells allowing greater range of motion and independent arm movement.",
        "instructions": "Lie flat on bench holding dumbbells at chest height\nPress up and slightly inward to full extension\nLower with control through full range of motion\nKeep shoulders retracted throughout",
        "video_url": "https://www.youtube.com/watch?v=YQ2s_Y7g5Qk",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Shoulder Press",
        "requirements": ["dumbbell"],
        "name": "Dumbbell Shoulder Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A seated or standing overhead press with dumbbells for shoulder development.",
        "instructions": "Hold dumbbells at shoulder height, palms facing forward\nPress up to full extension\nLower with control back to shoulder height\nKeep core braced throughout",
        "video_url": "https://www.youtube.com/watch?v=HzIiNhHhhtA",
        "muscles": [
            (MuscleGroup.FRONT_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.SIDE_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Cable Lateral Raise",
        "requirements": ["cable"],
        "name": "Cable Lateral Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A lateral raise using a cable for constant tension throughout the range of motion.",
        "instructions": "Set cable to lowest position, hold handle with cross-body arm\nRaise arm out to the side to shoulder height\nControl the descent\nComplete reps then switch sides",
        "video_url": "",
        "muscles": [
            (MuscleGroup.SIDE_DELTS, MuscleRole.PRIMARY),
        ],
    },
    {
        "key": "Tricep Pushdown",
        "requirements": ["cable", "pushdown_attachment"],
        "name": "Tricep Pushdown",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable isolation exercise for the triceps using a rope or bar attachment.",
        "instructions": "Set cable to high position with rope or bar attachment\nGrip attachment, tuck elbows to sides\nExtend arms to full lockout\nControl the return",
        "video_url": "https://www.youtube.com/watch?v=6Fzep104f0s",
        "muscles": [
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
        ],
    },
    {
        "key": "Overhead Tricep Extension",
        "requirements": ["dumbbell"],
        "name": "Overhead Tricep Extension",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A tricep isolation exercise that places the long head under a full stretch.",
        "instructions": "Hold one dumbbell with both hands overhead\nLower behind head by bending at the elbows\nExtend back to full lockout\nKeep upper arms close to head throughout",
        "video_url": "",
        "muscles": [
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
        ],
    },
    {
        "key": "Chest Fly",
        "requirements": ["dual_cable"],
        "name": "Chest Fly",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable fly that isolates the chest through a wide arc with constant tension.",
        "instructions": "Set cables to high position, stand in the middle\nWith slight elbow bend, bring hands together in front of chest\nControl the stretch as you open back out\nFocus on squeezing the chest at the top",
        "video_url": "https://www.youtube.com/watch?v=4mfLHnFL0Uw",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.TERTIARY),
        ],
    },
    # ── PULL ──────────────────────────────────────────────────────
    {
        "key": "Chin-Up",
        "requirements": ["pull_up_bar"],
        "name": "Chin-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "An underhand grip pull-up variation with greater bicep involvement.",
        "instructions": "Hang from bar with supinated grip, shoulder width\nPull until chin clears the bar\nFocus on driving elbows down and back\nLower with full control",
        "video_url": "",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Seated Cable Row",
        "requirements": ["cable_row"],
        "name": "Seated Cable Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable row that allows constant tension and a full stretch at the bottom.",
        "instructions": "Sit at cable row station, feet on platform\nGrip handle, sit tall with slight forward lean\nPull handle to abdomen, driving elbows back\nControl forward to full stretch before next rep",
        "video_url": "https://www.youtube.com/watch?v=UCXxvVItLoM",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Lat Pulldown",
        "requirements": ["lat_pulldown"],
        "name": "Lat Pulldown",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.CABLE,
        "description": "A cable pulldown targeting the lats, great for building width.",
        "instructions": "Grip bar wider than shoulders, sit with thighs under pads\nLean back slightly and depress shoulder blades\nPull bar to upper chest, driving elbows down\nControl the return to full arm extension",
        "video_url": "https://www.youtube.com/watch?v=EUIri47Epcg",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Single Arm Dumbbell Row",
        "requirements": ["dumbbell", "bench"],
        "name": "Single Arm Dumbbell Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A unilateral row that allows heavy loading and a full range of motion.",
        "instructions": "Place one knee and hand on bench for support\nHold dumbbell in opposite hand, arm extended\nPull dumbbell to hip, driving elbow back\nLower with full control to full stretch",
        "video_url": "https://www.youtube.com/watch?v=DMo3HJoawrU",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.SECONDARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Barbell Curl",
        "requirements": ["barbell", "plates"],
        "name": "Barbell Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A classic bicep mass builder using a barbell for heavy loading.",
        "instructions": "Stand holding barbell with supinated grip, shoulder width\nCurl bar to shoulder height, keeping elbows tucked\nSqueeze at the top\nLower with control to full extension",
        "video_url": "https://www.youtube.com/watch?v=JnLFSFurrqQ",
        "muscles": [
            (MuscleGroup.BICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.BRACHIALIS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Dumbbell Curl",
        "requirements": ["dumbbell"],
        "name": "Dumbbell Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A unilateral bicep curl allowing independent arm training and supination.",
        "instructions": "Hold dumbbells at sides with neutral grip\nCurl up while rotating palms to face ceiling\nSqueeze at top\nLower with full control",
        "video_url": "",
        "muscles": [
            (MuscleGroup.BICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.BRACHIALIS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Hammer Curl",
        "requirements": ["dumbbell"],
        "name": "Hammer Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A neutral grip curl targeting the brachialis and brachioradialis alongside the bicep.",
        "instructions": "Hold dumbbells with neutral grip (palms facing each other)\nCurl without rotating the wrist\nSqueeze at the top\nLower with control",
        "video_url": "https://www.youtube.com/watch?v=XOEL4MgekYE",
        "muscles": [
            (MuscleGroup.BRACHIALIS, MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.SECONDARY),
        ],
    },
    # ── LEGS ──────────────────────────────────────────────────────
    {
        "key": "Leg Press",
        "requirements": ["leg_press"],
        "name": "Leg Press",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine-based quad dominant compound movement allowing heavy loading without spinal compression.",
        "instructions": "Sit in machine with feet shoulder width on platform\nRelease safety and lower sled until knees reach 90 degrees\nPress through full foot back to near lockout\nDon't lock knees fully at the top",
        "video_url": "https://www.youtube.com/watch?v=yZmx_Ac3880",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Hack Squat",
        "requirements": ["hack_squat"],
        "name": "Hack Squat",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine squat that isolates the quads with less lower back involvement.",
        "instructions": "Position back against pad, feet shoulder width on platform\nRelease safety and descend until thighs are parallel\nPress through heels back to start\nKeep lower back pressed against pad throughout",
        "video_url": "https://www.youtube.com/watch?v=rYgNArpwE7E",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Leg Curl",
        "requirements": ["leg_curl"],
        "name": "Leg Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine isolation exercise for the hamstrings.",
        "instructions": "Lie face down on machine, pad resting on lower calves\nCurl heels toward glutes through full range\nHold briefly at top\nLower with control",
        "video_url": "",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Leg Extension",
        "requirements": ["leg_extension"],
        "name": "Leg Extension",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine isolation exercise for the quadriceps.",
        "instructions": "Sit in machine with pad resting on lower shins\nExtend legs to full lockout\nHold briefly at top, squeezing quads\nLower with control",
        "video_url": "https://www.youtube.com/watch?v=m0FOpMEgero",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
        ],
    },
    {
        "key": "Calf Raise",
        "requirements": ["calf_raise"],
        "name": "Calf Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A calf isolation exercise targeting the gastrocnemius and soleus.",
        "instructions": "Stand on platform with heels hanging off edge\nRaise onto toes as high as possible\nHold briefly at top\nLower heels below platform level for full stretch",
        "video_url": "",
        "muscles": [
            (MuscleGroup.CALF, MuscleRole.PRIMARY),
            (MuscleGroup.ACHILLES, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Walking Lunge",
        "requirements": ["dumbbell"],
        "name": "Walking Lunge",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A dynamic unilateral leg exercise building quad, glute and balance.",
        "instructions": "Hold dumbbells at sides, stand tall\nStep forward and lower back knee toward floor\nPush through front heel and step forward into next rep\nKeep torso upright throughout",
        "video_url": "",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.TERTIARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.TERTIARY),
        ],
    },
]


EXPANDED_EXERCISES = [
    {
        "key": "Push-Up",
        "requirements": [],
        "name": "Push-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A floor press that trains the chest, shoulders and triceps while the trunk stays braced.",
        "instructions": (
            "Start with your hands just outside shoulder width and your body in a straight line.\n"
            "Bend your elbows to bring your chest close to the floor.\n"
            "Press the floor away until your arms straighten."
        ),
        "video_url": "https://www.youtube.com/watch?v=mm6_WcoCVTA",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Parallel Bar Dip",
        "requirements": ["parallel_bars"],
        "name": "Parallel Bar Dip",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A bodyweight press using parallel bars that works the chest and triceps.",
        "instructions": (
            "Support yourself on straight arms with the bars at your sides.\n"
            "Lean slightly forward and lower with control to a comfortable depth.\n"
            "Press back up without swinging."
        ),
        "video_url": "https://www.youtube.com/watch?v=4LA1kF7yCGo",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Close-Grip Bench Press",
        "requirements": ["barbell", "plates", "rack", "bench"],
        "name": "Close-Grip Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A bench press variation that emphasizes the triceps with a narrower grip.",
        "instructions": (
            "Lie on the bench and grip the bar about shoulder-width apart.\n"
            "Lower the bar to your lower chest with your wrists stacked over your forearms.\n"
            "Press it back up while keeping your feet planted."
        ),
        "video_url": "https://www.youtube.com/watch?v=FiQUzPtS90E",
        "muscles": [
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.CHEST, MuscleRole.SECONDARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Machine Chest Press",
        "requirements": ["machine_chest_press"],
        "name": "Machine Chest Press",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A seated chest press that follows the path set by the machine.",
        "instructions": (
            "Set the seat so the handles line up with your mid-chest.\n"
            "Keep your back against the pad and press the handles forward.\n"
            "Return slowly until your chest feels a comfortable stretch."
        ),
        "video_url": "https://www.youtube.com/watch?v=NwzUje3z0qY",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Skull Crusher",
        "requirements": ["ez_bar", "plates", "bench"],
        "name": "Skull Crusher",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A lying elbow extension that isolates the triceps.",
        "instructions": (
            "Lie on a bench and hold an EZ bar above your chest with your arms extended.\n"
            "Bend your elbows to bring the bar near or just behind your head.\n"
            "Straighten your elbows while keeping your upper arms steady."
        ),
        "video_url": "https://www.youtube.com/watch?v=l3rHYPtMUo8",
        "muscles": [
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
        ],
    },
    {
        "key": "Dumbbell Reverse Fly",
        "requirements": ["dumbbell"],
        "name": "Dumbbell Reverse Fly",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A bent-over raise for the rear shoulders and upper back.",
        "instructions": (
            "Hinge forward and let the dumbbells hang below your shoulders.\n"
            "With a slight elbow bend, raise the dumbbells out to the sides.\n"
            "Lower them slowly while holding your torso still."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.REAR_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Shrug",
        "requirements": ["dumbbell"],
        "name": "Dumbbell Shrug",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A shoulder elevation that targets the upper trapezius.",
        "instructions": (
            "Stand with the dumbbells hanging at your sides.\n"
            "Lift both shoulders toward your ears without rolling them.\n"
            "Pause briefly and lower your shoulders with control."
        ),
        "video_url": "https://www.youtube.com/watch?v=_t3lrPI6Ns4",
        "muscles": [
            (MuscleGroup.TRAPS, MuscleRole.PRIMARY),
            (MuscleGroup.FOREARMS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Farmer's Walk",
        "requirements": ["dumbbell"],
        "name": "Farmer's Walk",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A loaded carry that trains grip, upper-back strength and trunk stability.",
        "instructions": (
            "Hold a dumbbell at each side and stand tall.\n"
            "Walk with even steps while keeping the weights from swinging.\n"
            "Put the weights down with control at the end of the carry."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.FOREARMS, MuscleRole.PRIMARY),
            (MuscleGroup.TRAPS, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Front Squat",
        "requirements": ["barbell", "plates", "rack"],
        "name": "Front Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A barbell squat with the load supported across the front of the shoulders.",
        "instructions": (
            "Rest the bar across your front shoulders and lift your elbows.\n"
            "Brace and bend your knees and hips to descend between your feet.\n"
            "Drive through your whole foot to stand while keeping your elbows lifted."
        ),
        "video_url": "https://www.youtube.com/watch?v=v-mQm_droHg",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.TERTIARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Trap Bar Deadlift",
        "requirements": ["trap_bar", "plates"],
        "name": "Trap Bar Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A deadlift performed inside a hexagonal bar using a neutral grip.",
        "instructions": (
            "Stand in the center of the bar and grip the handles evenly.\n"
            "Brace with your arms straight and push through your feet to stand.\n"
            "Bend your knees and hips to return the bar to the floor."
        ),
        "video_url": "https://www.youtube.com/watch?v=v709aJKv-gM",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Sumo Deadlift",
        "requirements": ["barbell", "plates"],
        "name": "Sumo Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A wide-stance barbell deadlift with the hands between the knees.",
        "instructions": (
            "Set your feet wide with your toes turned out and the bar over midfoot.\n"
            "Grip inside your knees, brace your torso and push the floor away.\n"
            "Stand tall, then guide the bar back to the floor."
        ),
        "video_url": "https://www.youtube.com/watch?v=pfSMst14EFk",
        "muscles": [
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Barbell Good Morning",
        "requirements": ["barbell", "plates", "rack"],
        "name": "Barbell Good Morning",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A barbell hip hinge loaded across the upper back.",
        "instructions": (
            "Set a light bar across your upper back and soften your knees.\n"
            "Push your hips back while keeping your spine steady.\n"
            "Stop when you feel a hamstring stretch, then drive your hips forward to stand."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Romanian Deadlift",
        "requirements": ["dumbbell"],
        "name": "Dumbbell Romanian Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A dumbbell hip hinge for the hamstrings and glutes.",
        "instructions": (
            "Stand with the dumbbells in front of your thighs and soften your knees.\n"
            "Push your hips back and keep the weights close as they travel down your legs.\n"
            "Return to standing once you reach a comfortable hamstring stretch."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Goblet Squat",
        "requirements": ["dumbbell"],
        "name": "Goblet Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A front-loaded squat with one dumbbell held against the chest.",
        "instructions": (
            "Hold one end of the dumbbell with both hands against your chest.\n"
            "Bend at the knees and hips while keeping your heels grounded.\n"
            "Push through your whole foot to return to standing."
        ),
        "video_url": "https://www.youtube.com/watch?v=lrqtGXD32FA",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Bodyweight Squat",
        "requirements": [],
        "name": "Bodyweight Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "An unloaded squat that trains the legs and hips.",
        "instructions": (
            "Stand with your feet about shoulder-width apart.\n"
            "Bend your knees and hips and sit down between your feet.\n"
            "Keep your feet flat as you stand back up."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Reverse Lunge",
        "requirements": ["dumbbell"],
        "name": "Dumbbell Reverse Lunge",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A single-leg movement performed by stepping backward with dumbbells at your sides.",
        "instructions": (
            "Stand tall with a dumbbell in each hand and step one foot back.\n"
            "Bend both knees until your back knee nearly reaches the floor.\n"
            "Press through your front foot to stand and bring your feet together."
        ),
        "video_url": "https://www.youtube.com/watch?v=D-c2CWwEweo",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Step-Up",
        "requirements": ["dumbbell", "step"],
        "name": "Dumbbell Step-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A single-leg exercise that uses a stable step or box to train the legs and hips.",
        "instructions": (
            "Hold dumbbells at your sides and place one whole foot on the platform.\n"
            "Drive through that foot to stand on top with minimal push from the trailing leg.\n"
            "Lower under control and repeat on the other side."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Glute Bridge",
        "requirements": [],
        "name": "Glute Bridge",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A floor-based hip extension that works the glutes.",
        "instructions": (
            "Lie on your back with knees bent and feet flat.\n"
            "Press into the floor and lift your hips until your shoulders, hips and knees align.\n"
            "Lower slowly while keeping your ribs down."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Seated Leg Curl",
        "requirements": ["seated_leg_curl"],
        "name": "Seated Leg Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine exercise that trains knee flexion with the hips in a seated position.",
        "instructions": (
            "Line your knees up with the machine pivot and secure the thigh pad.\n"
            "Curl the lower pad down and back by bending your knees.\n"
            "Let your legs straighten slowly without lifting your hips."
        ),
        "video_url": "https://www.youtube.com/watch?v=Orxowest56U",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.CALF, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Seated Calf Raise",
        "requirements": ["seated_calf_raise"],
        "name": "Seated Calf Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A seated calf raise with bent knees that emphasizes the soleus.",
        "instructions": (
            "Place the balls of your feet on the platform and set the pad across your thighs.\n"
            "Press through your forefeet to lift your heels as high as you can control.\n"
            "Lower your heels below the platform for a comfortable stretch."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.CALF, MuscleRole.PRIMARY),
        ],
    },
    {
        "key": "Kettlebell Swing",
        "requirements": ["kettlebell"],
        "name": "Kettlebell Swing",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.KETTLEBELL,
        "description": "A two-handed kettlebell swing powered by hip extension.",
        "instructions": (
            "Start with the bell on the floor ahead of you and hinge to take a two-handed grip.\n"
            "Hike it between your legs and quickly extend your hips to send it toward chest height.\n"
            "Let it swing back between your legs and hinge again."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Plank",
        "requirements": [],
        "name": "Plank",
        "strength_unit": "seconds",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "An isometric hold that trains the trunk to resist extension.",
        "instructions": (
            "Set your forearms on the floor with elbows below your shoulders.\n"
            "Extend your legs and brace so your ribs and pelvis stay aligned.\n"
            "Breathe evenly while holding your body steady."
        ),
        "video_url": "https://www.youtube.com/watch?v=Ff4_A3y7JR0",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Side Plank",
        "requirements": [],
        "name": "Side Plank",
        "strength_unit": "seconds",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A side-supported hold that trains the trunk to resist bending sideways.",
        "instructions": (
            "Lie on your side with your elbow directly below your shoulder.\n"
            "Stack your feet and lift your hips to form a straight line.\n"
            "Keep breathing while holding the position, then switch sides."
        ),
        "video_url": "https://www.youtube.com/watch?v=KzEakx0Oja8",
        "muscles": [
            (MuscleGroup.OBLIQUES, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dead Bug",
        "requirements": [],
        "name": "Dead Bug",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A floor exercise that trains trunk control while the arms and legs move.",
        "instructions": (
            "Lie on your back with your arms up and your knees bent above your hips.\n"
            "Extend one leg and the opposite arm while keeping your lower back steady.\n"
            "Return to the start and repeat with the other arm and leg."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Bird Dog",
        "requirements": [],
        "name": "Bird Dog",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A quadruped exercise for hip and trunk stability.",
        "instructions": (
            "Start on your hands and knees with your trunk braced.\n"
            "Extend one leg and the opposite arm without turning your hips.\n"
            "Return slowly and repeat on the other side."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Crunch",
        "requirements": [],
        "name": "Crunch",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A short-range trunk curl that targets the abdominals.",
        "instructions": (
            "Lie on your back with knees bent and feet flat.\n"
            "Curl your ribs toward your pelvis until your shoulder blades lift slightly.\n"
            "Lower slowly without pulling on your neck."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
        ],
    },
    {
        "key": "Hanging Knee Raise",
        "requirements": ["pull_up_bar"],
        "name": "Hanging Knee Raise",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A hanging exercise that combines knee lift with a pelvic curl.",
        "instructions": (
            "Hang from a pull-up bar and let your body settle.\n"
            "Bend your knees toward your chest and curl your pelvis up slightly.\n"
            "Lower slowly without swinging."
        ),
        "video_url": "https://www.youtube.com/watch?v=RD_A-Z15ER4",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.HIP_FLEXORS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ],
    },
    {
        "key": "Barbell Ab Rollout",
        "requirements": ["barbell", "plates"],
        "name": "Barbell Ab Rollout",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A kneeling rollout that trains the trunk to resist extension.",
        "instructions": (
            "Kneel behind a barbell loaded with round plates and grip it at shoulder width.\n"
            "Roll forward only as far as you can without arching your lower back.\n"
            "Pull the bar back to the starting position with control."
        ),
        "video_url": "",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
            (MuscleGroup.LATS, MuscleRole.SECONDARY),
        ],
    },
]


CARDIO_EXERCISES = [
    {
        "key": "Outdoor Walking",
        "requirements": [],
        "name": "Outdoor Walking",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.WALKING,
        "equipment": None,
        "description": "A steady walk outdoors at a comfortable, conversational effort.",
        "instructions": (
            "Choose a route with a safe, continuous path.\n"
            "Start at an easy pace and let your arms swing naturally.\n"
            "Keep breathing comfortable and finish with a short cool-down."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Outdoor Running",
        "requirements": [],
        "name": "Outdoor Running",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.RUNNING,
        "equipment": None,
        "description": "A continuous run outdoors, recorded by duration and distance.",
        "instructions": (
            "Begin with a few minutes of easy walking or jogging.\n"
            "Settle into a sustainable pace and keep your stride relaxed.\n"
            "Slow to a walk for the final few minutes."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Treadmill Walking",
        "requirements": ["treadmill"],
        "name": "Treadmill Walking",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.TREADMILL,
        "equipment": Equipment.MACHINE,
        "description": "A controlled walk on a treadmill, with optional incline.",
        "instructions": (
            "Set a comfortable walking speed before stepping on the belt.\n"
            "Stand tall and keep a light hold on the rails only if needed.\n"
            "Adjust incline gradually and walk easy for the final minute."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Treadmill Running",
        "requirements": ["treadmill"],
        "name": "Treadmill Running",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.TREADMILL,
        "equipment": Equipment.MACHINE,
        "description": "A sustained run on a treadmill, with optional incline.",
        "instructions": (
            "Start with an easy walk and build to a running pace.\n"
            "Run tall with a short, quiet stride and avoid gripping the rails.\n"
            "Lower the speed gradually for a walking cool-down."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Cycling",
        "requirements": ["bicycle"],
        "name": "Cycling",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.CYCLING,
        "equipment": Equipment.OTHER,
        "description": "Riding a bicycle outdoors, recorded by duration and distance.",
        "instructions": (
            "Set the saddle so your knee stays slightly bent at the bottom of the stroke.\n"
            "Pedal smoothly and keep a relaxed grip on the bars.\n"
            "Ease off for the last few minutes before stopping."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Stationary Cycling",
        "requirements": ["stationary_bike"],
        "name": "Stationary Cycling",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.STATIONARY_CYCLING,
        "equipment": Equipment.MACHINE,
        "description": "A bike-machine effort with optional resistance and power readings.",
        "instructions": (
            "Adjust the saddle and handlebars before starting.\n"
            "Warm up at an easy resistance, then settle into a steady cadence.\n"
            "Reduce resistance for a short cool-down."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Rowing",
        "requirements": ["rowing_machine"],
        "name": "Rowing",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.ROWING,
        "equipment": Equipment.MACHINE,
        "description": "A rowing-machine effort measured in metres, with optional power.",
        "instructions": (
            "Start with the legs, then swing the torso and finish with the arms.\n"
            "Reverse the order on the recovery and keep the stroke smooth.\n"
            "Finish with several minutes of easy rowing."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Swimming",
        "requirements": ["pool"],
        "name": "Swimming",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.SWIMMING,
        "equipment": None,
        "description": "A swim recorded in metres, with optional average heart rate.",
        "instructions": (
            "Warm up with an easy length or two.\n"
            "Swim at a sustainable effort and keep your breathing rhythmic.\n"
            "Finish with an easy length to cool down."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Elliptical",
        "requirements": ["elliptical"],
        "name": "Elliptical",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.ELLIPTICAL,
        "equipment": Equipment.MACHINE,
        "description": "A low-impact machine effort with optional resistance.",
        "instructions": (
            "Step on and begin with a gentle stride.\n"
            "Stand tall and drive through the whole foot without leaning on the handles.\n"
            "Lower the resistance for the final minute."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Stair Climbing",
        "requirements": ["stair_climber"],
        "name": "Stair Climbing",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.STAIR_CLIMBING,
        "equipment": Equipment.MACHINE,
        "description": "A stair-climber effort recorded by duration and floors climbed.",
        "instructions": (
            "Start at a slow step rate and stand upright.\n"
            "Use the rails lightly for balance rather than support.\n"
            "Slow down for the final minute before stepping off."
        ),
        "video_url": "",
        "muscles": [],
    },
    {
        "key": "Jump Rope",
        "requirements": ["jump_rope"],
        "name": "Jump Rope",
        "exercise_type": ExerciseType.CARDIO,
        "activity_type": ActivityType.JUMP_ROPE,
        "equipment": Equipment.OTHER,
        "description": "Skipping with a rope, recorded by duration and jumps.",
        "instructions": (
            "Hold the handles with relaxed elbows and keep the rope close to your sides.\n"
            "Jump just high enough to clear the rope and land softly.\n"
            "Take short rests as needed and finish with easy walking."
        ),
        "video_url": "",
        "muscles": [],
    },
]


FREE_WEIGHT_EXERCISES = [
    {
        "key": "Dumbbell Fly",
        "requirements": ["dumbbell", "bench"],
        "name": "Dumbbell Fly",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A chest isolation lift on a flat bench.",
        "instructions": "Lie on the bench holding light weights above your chest. Lower out to the sides with soft elbows and bring your hands back together.",
        "video_url": "",
        "muscles": [(MuscleGroup.CHEST, MuscleRole.PRIMARY)],
    },
    {
        "key": "Barbell Reverse Lunge",
        "requirements": ["barbell", "plates", "rack"],
        "name": "Barbell Reverse Lunge",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A loaded backward step for the legs.",
        "instructions": "Unrack the bar across your upper back. Step back, bend both knees and push through your front foot to stand.",
        "video_url": "",
        "muscles": [(MuscleGroup.QUADS, MuscleRole.PRIMARY)],
    },
    {
        "key": "Lying Barbell Triceps Extension",
        "requirements": ["barbell", "plates", "bench"],
        "name": "Lying Barbell Triceps Extension",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "An elbow extension on a flat bench.",
        "instructions": "Lie back and hold a light bar above your shoulders. Bend the elbows to lower behind your head and extend to return.",
        "video_url": "",
        "muscles": [(MuscleGroup.TRICEPS, MuscleRole.PRIMARY)],
    },
    {
        "key": "Barbell Reverse Curl",
        "requirements": ["barbell", "plates"],
        "name": "Barbell Reverse Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "An overhand curl for the elbow flexors.",
        "instructions": "Grip a light bar with palms down. Keep wrists straight and elbows close as you curl and lower.",
        "video_url": "",
        "muscles": [(MuscleGroup.BRACHIALIS, MuscleRole.PRIMARY)],
    },
    {
        "key": "Barbell Rear Delt Row",
        "requirements": ["barbell", "plates"],
        "name": "Barbell Rear Delt Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A wide row for the rear shoulders.",
        "instructions": "Hinge forward with a wide overhand grip. Pull toward the upper chest with elbows wide and lower under control.",
        "video_url": "",
        "muscles": [(MuscleGroup.REAR_DELTS, MuscleRole.PRIMARY)],
    },
    {
        "key": "Underhand Barbell Row",
        "requirements": ["barbell", "plates"],
        "name": "Underhand Barbell Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A bent-over row with a supinated grip.",
        "instructions": "Hinge with soft knees and palms forward. Pull toward your waist with elbows tucked and lower slowly.",
        "video_url": "",
        "muscles": [(MuscleGroup.LATS, MuscleRole.PRIMARY)],
    },
    {
        "key": "Barbell Pullover",
        "requirements": ["barbell", "plates", "bench"],
        "name": "Barbell Pullover",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A straight-arm pull for the back.",
        "instructions": "Lie on a flat bench holding the bar above your chest. Keep elbows slightly bent as you lower it behind your head, then pull it back above your chest.",
        "video_url": "",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.CHEST, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Pullover",
        "requirements": ["dumbbell", "bench"],
        "name": "Dumbbell Pullover",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A single dumbbell pull through shoulder extension.",
        "instructions": "Lie on a bench holding one dumbbell with both hands. Lower it behind your head with a slight elbow bend and pull it back over your chest.",
        "video_url": "",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.CHEST, MuscleRole.SECONDARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Deadlift",
        "requirements": ["dumbbell"],
        "name": "Dumbbell Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A two-dumbbell lift from the floor.",
        "instructions": "Stand between the dumbbells. Bend your hips and knees to grip them, brace and push through your feet to stand. Reverse the movement under control.",
        "video_url": "",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.QUADS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Barbell Calf Raise",
        "requirements": ["barbell", "plates", "rack"],
        "name": "Barbell Calf Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "Standing calf work on level ground.",
        "instructions": "Unrack the bar across your upper back. Rise onto the balls of your feet, pause and lower your heels to the floor.",
        "video_url": "",
        "muscles": [(MuscleGroup.CALF, MuscleRole.PRIMARY)],
    },
    {
        "key": "Standing Dumbbell Calf Raise",
        "requirements": ["dumbbell"],
        "name": "Standing Dumbbell Calf Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A floor calf raise with weights at your sides.",
        "instructions": "Hold a dumbbell in each hand and stand tall. Raise your heels, pause at the top and lower slowly to the floor.",
        "video_url": "",
        "muscles": [(MuscleGroup.CALF, MuscleRole.PRIMARY)],
    },
    {
        "key": "Chest-Supported Dumbbell Row",
        "requirements": ["dumbbell", "bench"],
        "name": "Chest-Supported Dumbbell Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A supported row for the upper back.",
        "instructions": "Lie chest down on an incline bench holding the dumbbells below your shoulders. Pull your elbows toward your hips, pause and lower slowly.",
        "video_url": "",
        "muscles": [
            (MuscleGroup.LATS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.PRIMARY),
            (MuscleGroup.REAR_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Hamstring Walkout",
        "requirements": [],
        "name": "Hamstring Walkout",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A bridge with alternating heel steps.",
        "instructions": "Lie on your back with knees bent. Lift your hips and take small steps away with your heels. Walk them back while keeping your hips up.",
        "video_url": "",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Barbell Upright Row",
        "requirements": ["barbell", "plates"],
        "name": "Barbell Upright Row",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A standing pull for shoulders and upper traps.",
        "instructions": "Hold the bar with a wide overhand grip. Lead with your elbows up to a comfortable height below your shoulders and lower slowly.",
        "video_url": "",
        "muscles": [
            (MuscleGroup.SIDE_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.TRAPS, MuscleRole.PRIMARY),
            (MuscleGroup.BICEPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "key": "Dumbbell Skull Crusher",
        "requirements": ["dumbbell", "bench"],
        "name": "Dumbbell Skull Crusher",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A lying elbow extension using two dumbbells.",
        "instructions": "Lie on a flat bench with dumbbells above your shoulders. Bend your elbows to lower the weights beside your head and extend them to return.",
        "video_url": "",
        "muscles": [(MuscleGroup.TRICEPS, MuscleRole.PRIMARY)],
    },
]


RETIRED: dict[str, str] = {}

DEFINITIONS = [
    *CORE_EXERCISES,
    *PPL_EXERCISES,
    *EXPANDED_EXERCISES,
    *CARDIO_EXERCISES,
    *FREE_WEIGHT_EXERCISES,
    *(hold.definition() for hold in HOLDS),
]


def catalog_rows(definitions, *, ppl=False):
    keys = set()
    names = set()
    for definition in definitions:
        row = definition.copy()
        variants = row.pop("ppl", {})
        if variants.keys() - {"category", "description", "instructions"}:
            raise ValueError(f"Invalid ppl overrides for {row.get('key')!r}")
        if ppl:
            row.update(variants)
        validate_definition(row)
        key = row.pop("key")
        if key in keys:
            raise ValueError(f"Duplicate key {key!r}")
        keys.add(key)
        if row["name"] in names:
            raise ValueError(f"Duplicate Official name {row['name']!r}")
        names.add(row["name"])
        row["official_key"] = key
        row["id"] = official_id(key)
        row["muscles"] = [
            {"muscle": muscle, "role": role} for muscle, role in row["muscles"]
        ]
        yield row


DEFAULT_EXERCISES = list(catalog_rows(DEFINITIONS))
DEFAULT_EXERCISES_BY_NAME = {row["name"]: row for row in DEFAULT_EXERCISES}
DEFAULT_EXERCISES_BY_ID = {row["id"]: row for row in DEFAULT_EXERCISES}
SELECTIONS = {
    "core": list(catalog_rows(CORE_EXERCISES)),
    "ppl": list(catalog_rows([*CORE_EXERCISES, *PPL_EXERCISES], ppl=True)),
    "default": DEFAULT_EXERCISES,
}
