"""Versioned source templates for Official Programs and local samples."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExerciseTemplate:
    name: str
    sets: int | None = None
    reps: int | None = None
    rest_seconds: int | None = None
    targets: dict | None = None
    measurement_units: dict | None = None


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
    progression: str
    workouts: tuple[WorkoutTemplate, ...]


PROGRAMS = (
    ProgramTemplate(
        "mentzer-inspired",
        "Mentzer-Inspired Low Volume",
        "An original Mike Mentzer-inspired split built around brief sessions, "
        "high effort and recovery. Alternate Upper and Lower about twice a week, "
        "with at least two rest days between sessions. After warm-up sets, perform "
        "one controlled work set per exercise and stop with about one clean rep left.",
        "When you can complete the target reps with the same controlled form and "
        "effort, add the smallest available amount of weight next time.",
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
        "Add a small amount of weight once you reach the target reps on every set "
        "with good form and about two reps in reserve.",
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
        "Keep the same weight until you can complete every prescribed rep with "
        "about two reps in reserve. Then increase by the smallest increment.",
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
    ProgramTemplate(
        "everyday-strength",
        "Everyday Strength",
        "Two short full-body sessions with bodyweight and dumbbell exercises. "
        "Alternate them on nonconsecutive days and use loads that leave a few "
        "clean reps in reserve.",
        "When every set feels controlled and leaves a few clean reps in reserve, "
        "add a small amount of weight or choose a slightly harder variation.",
        (
            WorkoutTemplate(
                "Squat, Push and Pull",
                "Use a wall or a sturdy counter for push-ups if floor push-ups are "
                "too challenging. Count row and dead bug reps per side.",
                (
                    ExerciseTemplate("Bodyweight Squat", 2, 8, 60),
                    ExerciseTemplate("Push-Up", 2, 6, 60),
                    ExerciseTemplate("Single Arm Dumbbell Row", 2, 8, 60),
                    ExerciseTemplate("Dead Bug", 2, 5, 45),
                ),
            ),
            WorkoutTemplate(
                "Hinge, Step and Press",
                "Start with light dumbbells. Use a low, stable step and count "
                "step-up reps per leg.",
                (
                    ExerciseTemplate("Dumbbell Romanian Deadlift", 2, 8, 60),
                    ExerciseTemplate("Dumbbell Step-Up", 2, 6, 60),
                    ExerciseTemplate("Dumbbell Bench Press", 2, 8, 60),
                    ExerciseTemplate("Bird Dog", 2, 5, 45),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "walk-and-build",
        "Walk and Build",
        "Pair a standalone walk with a shorter walk and bodyweight strength "
        "session on another day. Start with a pace that lets you talk comfortably.",
        "Keep walks at a comfortable conversational pace. When the strength "
        "exercises feel steady, add a few reps while keeping good form.",
        (
            WorkoutTemplate(
                "Outdoor Walk",
                "Choose a route that suits you. Start and finish at an easy pace.",
                (
                    ExerciseTemplate(
                        "Outdoor Walking",
                        targets={"duration": 1200},
                        measurement_units={"duration": "hh:mm:ss"},
                    ),
                ),
            ),
            WorkoutTemplate(
                "Walk and Bodyweight Strength",
                "Walk first, then take a short break before the strength "
                "exercises. Count bird dog reps per side.",
                (
                    ExerciseTemplate(
                        "Outdoor Walking",
                        targets={"duration": 600},
                        measurement_units={"duration": "hh:mm:ss"},
                    ),
                    ExerciseTemplate("Bodyweight Squat", 2, 8, 60),
                    ExerciseTemplate("Glute Bridge", 2, 8, 60),
                    ExerciseTemplate("Bird Dog", 2, 5, 45),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "core-and-balance",
        "Core and Balance",
        "Two short sessions focused on trunk control and steady movement. "
        "Move slowly and rest between sets.",
        "Build control before adding repetitions. Use a stable support for "
        "standing exercises and increase the range of motion only when steady.",
        (
            WorkoutTemplate(
                "Floor-Based Core",
                "Breathe throughout each set. Count dead bug and bird dog reps per side.",
                (
                    ExerciseTemplate("Dead Bug", 2, 6, 45),
                    ExerciseTemplate("Bird Dog", 2, 6, 45),
                    ExerciseTemplate("Glute Bridge", 2, 10, 45),
                ),
            ),
            WorkoutTemplate(
                "Standing Control",
                "Keep a hand near a sturdy support. Start step-ups without "
                "dumbbells on a low, stable step and count reps per leg.",
                (
                    ExerciseTemplate("Bodyweight Squat", 2, 8, 60),
                    ExerciseTemplate("Dumbbell Step-Up", 2, 6, 60),
                    ExerciseTemplate("Calf Raise", 2, 10, 45),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "beginner-5x5",
        "Beginner 5×5",
        "Alternate A and B on three nonconsecutive days. Start light and use "
        "the same weight across each lift's working sets. Add a small amount of "
        "weight the next time you do a lift after completing all its working reps "
        "with good form. Repeat the weight if you miss reps.",
        "Add a small amount of weight the next time you do a lift after completing "
        "all its working reps with good form. Repeat the weight if you miss reps.",
        (
            WorkoutTemplate(
                "5×5 A",
                "Warm up with lighter sets before the working sets.",
                (
                    ExerciseTemplate("Barbell Squat", 5, 5, 180),
                    ExerciseTemplate("Barbell Bench Press", 5, 5, 180),
                    ExerciseTemplate("Barbell Row", 5, 5, 180),
                ),
            ),
            WorkoutTemplate(
                "5×5 B",
                "Warm up with lighter sets. The deadlift has one working set of five.",
                (
                    ExerciseTemplate("Barbell Squat", 5, 5, 180),
                    ExerciseTemplate("Overhead Press", 5, 5, 180),
                    ExerciseTemplate("Deadlift", 1, 5, 180),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "classic-body-part-split",
        "Classic Body-Part Split",
        "Train chest, back, legs, shoulders and arms on separate days. Take a "
        "rest day after legs and another after arms. Add a small amount of "
        "weight when you can finish all prescribed reps with good form.",
        "Add a small amount of weight when you can finish all prescribed reps "
        "with good form.",
        (
            WorkoutTemplate(
                "Chest",
                "Warm up on the bench press before the working sets.",
                (
                    ExerciseTemplate("Barbell Bench Press", 3, 8, 150),
                    ExerciseTemplate("Incline Dumbbell Press", 3, 10, 120),
                    ExerciseTemplate("Chest Fly", 3, 12, 90),
                ),
            ),
            WorkoutTemplate(
                "Back",
                "Warm up on the barbell row and keep the torso steady during the pulls.",
                (
                    ExerciseTemplate("Barbell Row", 3, 8, 150),
                    ExerciseTemplate("Lat Pulldown", 3, 10, 120),
                    ExerciseTemplate("Seated Cable Row", 3, 12, 90),
                ),
            ),
            WorkoutTemplate(
                "Legs",
                "Warm up the squat and Romanian deadlift before their working sets.",
                (
                    ExerciseTemplate("Barbell Squat", 3, 8, 180),
                    ExerciseTemplate("Romanian Deadlift", 3, 10, 120),
                    ExerciseTemplate("Leg Extension", 3, 12, 90),
                    ExerciseTemplate("Leg Curl", 3, 12, 90),
                    ExerciseTemplate("Calf Raise", 3, 15, 60),
                ),
            ),
            WorkoutTemplate(
                "Shoulders",
                "Warm up on the shoulder press before the working sets.",
                (
                    ExerciseTemplate("Dumbbell Shoulder Press", 3, 8, 120),
                    ExerciseTemplate("Lateral Raise", 3, 12, 75),
                    ExerciseTemplate("Dumbbell Reverse Fly", 3, 15, 75),
                ),
            ),
            WorkoutTemplate(
                "Arms",
                "Count dumbbell curl reps per arm.",
                (
                    ExerciseTemplate("Barbell Curl", 3, 10, 90),
                    ExerciseTemplate("Tricep Pushdown", 3, 10, 90),
                    ExerciseTemplate("Hammer Curl", 2, 12, 75),
                    ExerciseTemplate("Overhead Tricep Extension", 2, 12, 75),
                ),
            ),
        ),
    ),
    ProgramTemplate(
        "power-hypertrophy-upper-lower",
        "Power / Hypertrophy Upper / Lower",
        "Train upper and lower body with heavier sets early in the week and "
        "higher reps later in the week. Leave a rest day between the two pairs "
        "of workouts. Track each day's loads separately and increase them after "
        "hitting every target with controlled reps.",
        "Track each day's loads separately and increase them after hitting every "
        "target with controlled reps.",
        (
            WorkoutTemplate(
                "Upper Power",
                "Warm up the bench press and row before their working sets.",
                (
                    ExerciseTemplate("Barbell Bench Press", 3, 5, 180),
                    ExerciseTemplate("Barbell Row", 3, 5, 180),
                    ExerciseTemplate("Overhead Press", 3, 6, 120),
                    ExerciseTemplate("Lat Pulldown", 3, 8, 120),
                ),
            ),
            WorkoutTemplate(
                "Lower Power",
                "Build up to your working weights on the squat and deadlift.",
                (
                    ExerciseTemplate("Barbell Squat", 3, 5, 180),
                    ExerciseTemplate("Deadlift", 2, 5, 180),
                    ExerciseTemplate("Leg Press", 2, 8, 120),
                    ExerciseTemplate("Calf Raise", 3, 10, 90),
                ),
            ),
            WorkoutTemplate(
                "Upper Hypertrophy",
                "Choose loads that let you complete each set with controlled reps.",
                (
                    ExerciseTemplate("Incline Dumbbell Press", 3, 10, 120),
                    ExerciseTemplate("Seated Cable Row", 3, 12, 120),
                    ExerciseTemplate("Chest Fly", 2, 12, 90),
                    ExerciseTemplate("Lateral Raise", 3, 15, 60),
                    ExerciseTemplate("Dumbbell Curl", 2, 12, 60),
                    ExerciseTemplate("Tricep Pushdown", 2, 12, 60),
                ),
            ),
            WorkoutTemplate(
                "Lower Hypertrophy",
                "Count split squat reps per leg.",
                (
                    ExerciseTemplate("Leg Press", 3, 12, 120),
                    ExerciseTemplate("Bulgarian Split Squat", 3, 10, 120),
                    ExerciseTemplate("Seated Leg Curl", 3, 12, 90),
                    ExerciseTemplate("Seated Calf Raise", 3, 15, 60),
                ),
            ),
        ),
    ),
)
