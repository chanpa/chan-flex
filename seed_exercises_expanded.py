"""Additional exercises in the default development catalog."""

from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole


EXERCISES = [
    {
        "name": "Push-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A floor press that trains the chest, shoulders and triceps while the trunk stays braced.",
        "instructions": (
            "Start with your hands just outside shoulder width and your body in a straight line.\n"
            "Bend your elbows to bring your chest close to the floor.\n"
            "Press the floor away until your arms straighten."
        ),
        "video_url": "https://www.youtube.com/watch?v=vh72hbUqqfs",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Parallel Bar Dip",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A bodyweight press using parallel bars that works the chest and triceps.",
        "instructions": (
            "Support yourself on straight arms with the bars at your sides.\n"
            "Lean slightly forward and lower with control to a comfortable depth.\n"
            "Press back up without swinging."
        ),
        "video_url": "https://www.youtube.com/watch?v=8UugSoVJLag",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Close-Grip Bench Press",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A bench press variation that emphasizes the triceps with a narrower grip.",
        "instructions": (
            "Lie on the bench and grip the bar about shoulder-width apart.\n"
            "Lower the bar to your lower chest with your wrists stacked over your forearms.\n"
            "Press it back up while keeping your feet planted."
        ),
        "video_url": "https://www.youtube.com/watch?v=UYJsFzqdgK4",
        "muscles": [
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
            (MuscleGroup.CHEST, MuscleRole.SECONDARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Machine Chest Press",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A seated chest press that follows the path set by the machine.",
        "instructions": (
            "Set the seat so the handles line up with your mid-chest.\n"
            "Keep your back against the pad and press the handles forward.\n"
            "Return slowly until your chest feels a comfortable stretch."
        ),
        "video_url": "https://www.youtube.com/watch?v=xUm0BiZCWlQ",
        "muscles": [
            (MuscleGroup.CHEST, MuscleRole.PRIMARY),
            (MuscleGroup.TRICEPS, MuscleRole.SECONDARY),
            (MuscleGroup.FRONT_DELTS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Skull Crusher",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BARBELL,
        "description": "A lying elbow extension that isolates the triceps.",
        "instructions": (
            "Lie on a bench and hold an EZ bar above your chest with your arms extended.\n"
            "Bend your elbows to bring the bar near or just behind your head.\n"
            "Straighten your elbows while keeping your upper arms steady."
        ),
        "video_url": "https://www.youtube.com/watch?v=RavQHfFxbdA",
        "muscles": [
            (MuscleGroup.TRICEPS, MuscleRole.PRIMARY),
        ],
    },
    {
        "name": "Dumbbell Reverse Fly",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A bent-over raise for the rear shoulders and upper back.",
        "instructions": (
            "Hinge forward and let the dumbbells hang below your shoulders.\n"
            "With a slight elbow bend, raise the dumbbells out to the sides.\n"
            "Lower them slowly while holding your torso still."
        ),
        "video_url": "https://www.youtube.com/watch?v=ttvfGg9d76c",
        "muscles": [
            (MuscleGroup.REAR_DELTS, MuscleRole.PRIMARY),
            (MuscleGroup.RHOMBOIDS, MuscleRole.SECONDARY),
            (MuscleGroup.TRAPS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Dumbbell Shrug",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.DUMBBELL,
        "description": "A shoulder elevation that targets the upper trapezius.",
        "instructions": (
            "Stand with the dumbbells hanging at your sides.\n"
            "Lift both shoulders toward your ears without rolling them.\n"
            "Pause briefly and lower your shoulders with control."
        ),
        "video_url": "https://www.youtube.com/watch?v=cJRVVxmytaM",
        "muscles": [
            (MuscleGroup.TRAPS, MuscleRole.PRIMARY),
            (MuscleGroup.FOREARMS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Farmer's Walk",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A loaded carry that trains grip, upper-back strength and trunk stability.",
        "instructions": (
            "Hold a dumbbell at each side and stand tall.\n"
            "Walk with even steps while keeping the weights from swinging.\n"
            "Put the weights down with control at the end of the carry."
        ),
        "video_url": "https://www.youtube.com/watch?v=Tgi5SNDbBZQ",
        "muscles": [
            (MuscleGroup.FOREARMS, MuscleRole.PRIMARY),
            (MuscleGroup.TRAPS, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Front Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A barbell squat with the load supported across the front of the shoulders.",
        "instructions": (
            "Rest the bar across your front shoulders and lift your elbows.\n"
            "Brace and bend your knees and hips to descend between your feet.\n"
            "Drive through your whole foot to stand while keeping your elbows lifted."
        ),
        "video_url": "https://www.youtube.com/watch?v=tlfahNdNPPI",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.TERTIARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Trap Bar Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A deadlift performed inside a hexagonal bar using a neutral grip.",
        "instructions": (
            "Stand in the center of the bar and grip the handles evenly.\n"
            "Brace with your arms straight and push through your feet to stand.\n"
            "Bend your knees and hips to return the bar to the floor."
        ),
        "video_url": "https://www.youtube.com/watch?v=VNgxEhOoOjo",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Sumo Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A wide-stance barbell deadlift with the hands between the knees.",
        "instructions": (
            "Set your feet wide with your toes turned out and the bar over midfoot.\n"
            "Grip inside your knees, brace your torso and push the floor away.\n"
            "Stand tall, then guide the bar back to the floor."
        ),
        "video_url": "https://www.youtube.com/watch?v=1v4r9hht_K4",
        "muscles": [
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Barbell Good Morning",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A barbell hip hinge loaded across the upper back.",
        "instructions": (
            "Set a light bar across your upper back and soften your knees.\n"
            "Push your hips back while keeping your spine steady.\n"
            "Stop when you feel a hamstring stretch, then drive your hips forward to stand."
        ),
        "video_url": "https://www.youtube.com/watch?v=Daq-wJMUnes",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Dumbbell Romanian Deadlift",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A dumbbell hip hinge for the hamstrings and glutes.",
        "instructions": (
            "Stand with the dumbbells in front of your thighs and soften your knees.\n"
            "Push your hips back and keep the weights close as they travel down your legs.\n"
            "Return to standing once you reach a comfortable hamstring stretch."
        ),
        "video_url": "https://www.youtube.com/watch?v=FQKfr1YDhEk",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Goblet Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A front-loaded squat with one dumbbell held against the chest.",
        "instructions": (
            "Hold one end of the dumbbell with both hands against your chest.\n"
            "Bend at the knees and hips while keeping your heels grounded.\n"
            "Push through your whole foot to return to standing."
        ),
        "video_url": "https://www.youtube.com/watch?v=MeIiIdhvXT4",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Bodyweight Squat",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "An unloaded squat that trains the legs and hips.",
        "instructions": (
            "Stand with your feet about shoulder-width apart.\n"
            "Bend your knees and hips and sit down between your feet.\n"
            "Keep your feet flat as you stand back up."
        ),
        "video_url": "https://www.youtube.com/watch?v=nFAscG0XUNY",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Dumbbell Reverse Lunge",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A single-leg movement performed by stepping backward with dumbbells at your sides.",
        "instructions": (
            "Stand tall with a dumbbell in each hand and step one foot back.\n"
            "Bend both knees until your back knee nearly reaches the floor.\n"
            "Press through your front foot to stand and bring your feet together."
        ),
        "video_url": "https://www.youtube.com/watch?v=sjlsISvHyZs",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.ADDUCTORS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Dumbbell Step-Up",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.DUMBBELL,
        "description": "A single-leg exercise that uses a stable box or bench to train the legs and hips.",
        "instructions": (
            "Hold dumbbells at your sides and place one whole foot on the platform.\n"
            "Drive through that foot to stand on top with minimal push from the trailing leg.\n"
            "Lower under control and repeat on the other side."
        ),
        "video_url": "https://www.youtube.com/watch?v=hgkk12L_Umk",
        "muscles": [
            (MuscleGroup.QUADS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Glute Bridge",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A floor-based hip extension that works the glutes.",
        "instructions": (
            "Lie on your back with knees bent and feet flat.\n"
            "Press into the floor and lift your hips until your shoulders, hips and knees align.\n"
            "Lower slowly while keeping your ribs down."
        ),
        "video_url": "https://www.youtube.com/watch?v=8bbE64NuDTU",
        "muscles": [
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.SECONDARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Seated Leg Curl",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A machine exercise that trains knee flexion with the hips in a seated position.",
        "instructions": (
            "Line your knees up with the machine pivot and secure the thigh pad.\n"
            "Curl the lower pad down and back by bending your knees.\n"
            "Let your legs straighten slowly without lifting your hips."
        ),
        "video_url": "https://www.youtube.com/watch?v=ELOCsoDSmrg",
        "muscles": [
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.CALF, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Seated Calf Raise",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.MACHINE,
        "description": "A seated calf raise with bent knees that emphasizes the soleus.",
        "instructions": (
            "Place the balls of your feet on the platform and set the pad across your thighs.\n"
            "Press through your forefeet to lift your heels as high as you can control.\n"
            "Lower your heels below the platform for a comfortable stretch."
        ),
        "video_url": "https://www.youtube.com/watch?v=eT8tqSyjsWg",
        "muscles": [
            (MuscleGroup.CALF, MuscleRole.PRIMARY),
        ],
    },
    {
        "name": "Kettlebell Swing",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.KETTLEBELL,
        "description": "A two-handed kettlebell swing powered by hip extension.",
        "instructions": (
            "Start with the bell on the floor ahead of you and hinge to take a two-handed grip.\n"
            "Hike it between your legs and quickly extend your hips to send it toward chest height.\n"
            "Let it swing back between your legs and hinge again."
        ),
        "video_url": "https://www.youtube.com/watch?v=bDCeXbMJVNs",
        "muscles": [
            (MuscleGroup.GLUTES, MuscleRole.PRIMARY),
            (MuscleGroup.HAMSTRINGS, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Plank",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "An isometric hold that trains the trunk to resist extension.",
        "instructions": (
            "Set your forearms on the floor with elbows below your shoulders.\n"
            "Extend your legs and brace so your ribs and pelvis stay aligned.\n"
            "Breathe evenly while holding your body steady."
        ),
        "video_url": "https://www.youtube.com/watch?v=pSHjTRCQxIw",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Side Plank",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A side-supported hold that trains the trunk to resist bending sideways.",
        "instructions": (
            "Lie on your side with your elbow directly below your shoulder.\n"
            "Stack your feet and lift your hips to form a straight line.\n"
            "Keep breathing while holding the position, then switch sides."
        ),
        "video_url": "https://www.youtube.com/watch?v=44ND4bOB-T0",
        "muscles": [
            (MuscleGroup.OBLIQUES, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.SECONDARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Dead Bug",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A floor exercise that trains trunk control while the arms and legs move.",
        "instructions": (
            "Lie on your back with your arms up and your knees bent above your hips.\n"
            "Extend one leg and the opposite arm while keeping your lower back steady.\n"
            "Return to the start and repeat with the other arm and leg."
        ),
        "video_url": "https://www.youtube.com/watch?v=bxn9FBrt4-A",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Bird Dog",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A quadruped exercise for hip and trunk stability.",
        "instructions": (
            "Start on your hands and knees with your trunk braced.\n"
            "Extend one leg and the opposite arm without turning your hips.\n"
            "Return slowly and repeat on the other side."
        ),
        "video_url": "https://www.youtube.com/watch?v=ZdAHe9_HeEw",
        "muscles": [
            (MuscleGroup.SPINE_ERECTORS, MuscleRole.PRIMARY),
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.GLUTES, MuscleRole.SECONDARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
        ],
    },
    {
        "name": "Crunch",
        "category": ExerciseCategory.HYPERTROPHY,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A short-range trunk curl that targets the abdominals.",
        "instructions": (
            "Lie on your back with knees bent and feet flat.\n"
            "Curl your ribs toward your pelvis until your shoulder blades lift slightly.\n"
            "Lower slowly without pulling on your neck."
        ),
        "video_url": "https://www.youtube.com/watch?v=NGRKFMKhF8s",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
        ],
    },
    {
        "name": "Hanging Knee Raise",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BODYWEIGHT,
        "description": "A hanging exercise that combines knee lift with a pelvic curl.",
        "instructions": (
            "Hang from a pull-up bar and let your body settle.\n"
            "Bend your knees toward your chest and curl your pelvis up slightly.\n"
            "Lower slowly without swinging."
        ),
        "video_url": "https://www.youtube.com/watch?v=X-ACS9vpRyU",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.HIP_FLEXORS, MuscleRole.SECONDARY),
            (MuscleGroup.FOREARMS, MuscleRole.TERTIARY),
        ],
    },
    {
        "name": "Barbell Ab Rollout",
        "category": ExerciseCategory.STRENGTH,
        "equipment": Equipment.BARBELL,
        "description": "A kneeling rollout that trains the trunk to resist extension.",
        "instructions": (
            "Kneel behind a barbell loaded with round plates and grip it at shoulder width.\n"
            "Roll forward only as far as you can without arching your lower back.\n"
            "Pull the bar back to the starting position with control."
        ),
        "video_url": "https://www.youtube.com/watch?v=mIYuVpQF3N8",
        "muscles": [
            (MuscleGroup.ABS, MuscleRole.PRIMARY),
            (MuscleGroup.OBLIQUES, MuscleRole.SECONDARY),
            (MuscleGroup.LATS, MuscleRole.SECONDARY),
        ],
    },
]
