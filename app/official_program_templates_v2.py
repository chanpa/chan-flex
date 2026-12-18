"""Frozen second publication, also used to create fresh developer samples."""

from dataclasses import asdict, dataclass, replace

from app.equipment_requirements_v2 import REQUIREMENTS
from app.official_program_templates_v1 import PROGRAMS as ORIGINALS
from app.official_program_templates_v1 import (
    ExerciseTemplate,
    ProgramTemplate,
    WorkoutTemplate,
)
from app.published_equipment_v1 import PUBLISHED_EQUIPMENT

# Each position inherits its day's volume and intensity unless the movement
# needs a different rep target or more recovery.
CHOICES = {
    "Dumbbell Bench Press": ("Barbell Bench Press",),
    "Barbell Bench Press": ("Dumbbell Bench Press",),
    "Incline Dumbbell Press": ("Incline Barbell Bench Press",),
    "Chest Fly": ("Dumbbell Fly", "Close-Grip Bench Press", "Push-Up"),
    "Lat Pulldown": ("Pull-Up", "Dumbbell Pullover", "Barbell Pullover"),
    "Seated Cable Row": ("Barbell Row", "Single Arm Dumbbell Row"),
    "Barbell Row": ("Chest-Supported Dumbbell Row",),
    "Single Arm Dumbbell Row": ("Barbell Row",),
    "Dumbbell Shoulder Press": ("Overhead Press",),
    "Overhead Press": ("Dumbbell Shoulder Press",),
    "Lateral Raise": ("Barbell Upright Row",),
    "Face Pull": ("Dumbbell Reverse Fly", "Barbell Rear Delt Row"),
    "Dumbbell Reverse Fly": ("Barbell Rear Delt Row",),
    "Tricep Pushdown": ("Close-Grip Bench Press", "Dumbbell Skull Crusher"),
    "Overhead Tricep Extension": ("Lying Barbell Triceps Extension",),
    "Barbell Curl": ("Dumbbell Curl",),
    "Dumbbell Curl": ("Barbell Curl",),
    "Hammer Curl": ("Barbell Reverse Curl",),
    "Leg Press": ("Barbell Squat", "Goblet Squat"),
    "Hack Squat": ("Barbell Squat", "Goblet Squat"),
    "Barbell Squat": ("Goblet Squat",),
    "Leg Extension": ("Barbell Reverse Lunge", "Dumbbell Reverse Lunge"),
    "Dumbbell Step-Up": ("Dumbbell Reverse Lunge", "Barbell Reverse Lunge"),
    "Bulgarian Split Squat": ("Barbell Reverse Lunge",),
    "Deadlift": ("Dumbbell Deadlift",),
    "Romanian Deadlift": ("Dumbbell Romanian Deadlift",),
    "Dumbbell Romanian Deadlift": ("Romanian Deadlift",),
    "Leg Curl": ("Hamstring Walkout",),
    "Seated Leg Curl": ("Hamstring Walkout",),
    "Calf Raise": ("Barbell Calf Raise", "Standing Dumbbell Calf Raise"),
    "Seated Calf Raise": ("Barbell Calf Raise", "Standing Dumbbell Calf Raise"),
}
DAY_CHOICES = {
    ("Upper Hypertrophy", "Tricep Pushdown"): (
        "Lying Barbell Triceps Extension",
        "Dumbbell Skull Crusher",
    ),
    ("Pull", "Seated Cable Row"): ("Barbell Row", "Chest-Supported Dumbbell Row"),
    ("Pull", "Single Arm Dumbbell Row"): ("Underhand Barbell Row",),
    ("Back", "Seated Cable Row"): ("Underhand Barbell Row", "Single Arm Dumbbell Row"),
    ("Lower", "Leg Press"): ("Barbell Reverse Lunge", "Dumbbell Reverse Lunge"),
    ("Lower Power", "Leg Press"): ("Barbell Reverse Lunge", "Dumbbell Reverse Lunge"),
}
DAY_NOTES = {
    "Low Volume Lower": "Warm up progressively on your first leg exercise. Keep about two clean reps in reserve on the hinge.",
    "Full Body B": "Warm up the hinge, then use a controlled lowering phase.",
    "Lower": "Build up to your working weights on the squat and hinge.",
    "Pull": "Control the return on each pull. Keep the two rows distinct with a different grip or support.",
    "Hinge, Step and Press": "Start light and practise the step or lunge without weights.",
    "Standing Control": "Stay near a sturdy support. Practise the step or lunge without weights first.",
    "Back": "Warm up on the first row and keep the torso steady during the pulls.",
    "Arms": "Warm up your elbows with light curls and extensions.",
    "Squat, Push and Pull": "Use the bench for incline push-ups if needed. Count dead bug reps per side.",
}
CUES = {
    "Dumbbell Bench Press": "Lower both weights evenly and press over the chest.",
    "Barbell Bench Press": "Set the rack safeties and pause briefly at the chest.",
    "Incline Dumbbell Press": "Use a low incline and keep the weights level.",
    "Incline Barbell Bench Press": "Use a low incline and lower toward the upper chest.",
    "Chest Fly": "Bring the handles together with soft elbows.",
    "Dumbbell Fly": "Use light weights and limit the stretch to a comfortable range.",
    "Push-Up": "Keep the body straight. Raise your hands on the bench to make reps easier.",
    "Lat Pulldown": "Drive the elbows down without rocking.",
    "Pull-Up": "Start from a controlled hang. Build clean reps before adding difficulty.",
    "Dumbbell Pullover": "Hold one light dumbbell securely and keep the ribs down.",
    "Barbell Pullover": "Start with a light bar and shorten the arc if needed.",
    "Seated Cable Row": "Pause at the torso without leaning back.",
    "Barbell Row": "Brace the hinge and row toward the lower ribs.",
    "Chest-Supported Dumbbell Row": "Keep your chest against the inclined bench.",
    "Single Arm Dumbbell Row": "Brace on the bench. Count reps per arm.",
    "Underhand Barbell Row": "Turn palms forward and draw the bar toward the waist.",
    "Dumbbell Shoulder Press": "Keep the wrists stacked over the elbows.",
    "Overhead Press": "Brace before unracking and press without leg drive.",
    "Lateral Raise": "Lead with the elbows and avoid swinging.",
    "Barbell Upright Row": "Use a light bar and wide grip. Stop at a comfortable height.",
    "Face Pull": "Pull the rope toward eye level.",
    "Dumbbell Reverse Fly": "Keep the elbows soft and spread the weights wide.",
    "Barbell Rear Delt Row": "Use a light load and row with elbows out.",
    "Tricep Pushdown": "Keep elbows by the ribs throughout.",
    "Close-Grip Bench Press": "Warm up with a light bar and use a shoulder-width grip.",
    "Dumbbell Skull Crusher": "Lower the weights beside the head with steady elbows.",
    "Overhead Tricep Extension": "Keep the ribs down and upper arms still.",
    "Lying Barbell Triceps Extension": "Start light and bend only at the elbows.",
    "Barbell Curl": "Keep your torso still and palms up.",
    "Dumbbell Curl": "Turn palms up. Count reps per arm.",
    "Hammer Curl": "Keep a neutral grip. Count reps per arm.",
    "Barbell Reverse Curl": "Use an overhand grip and a lighter load than for regular curls.",
    "Leg Press": "Keep hips against the pad.",
    "Hack Squat": "Keep the back supported and heels planted.",
    "Barbell Squat": "Set the safeties and build up with lighter sets.",
    "Goblet Squat": "Hold one dumbbell close to the chest and keep heels planted.",
    "Leg Extension": "Pause at the top without swinging.",
    "Dumbbell Step-Up": "Use a low stable step. Count reps per leg.",
    "Dumbbell Reverse Lunge": "Keep the front heel planted. Count reps per leg.",
    "Barbell Reverse Lunge": "Practise without weight before using the rack. Count reps per leg.",
    "Bulgarian Split Squat": "Rest the rear foot on the bench. Count reps per leg.",
    "Deadlift": "Build up with warm-up sets and reset on the floor between reps.",
    "Dumbbell Deadlift": "Warm up light and keep both weights close to the legs.",
    "Romanian Deadlift": "Hinge with the bar close to the thighs.",
    "Dumbbell Romanian Deadlift": "Keep the weights close and stop at a hamstring stretch.",
    "Leg Curl": "Keep hips down and control the return.",
    "Seated Leg Curl": "Keep thighs against the pad.",
    "Hamstring Walkout": "Count one walk out and back as a rep. Increase step length gradually.",
    "Calf Raise": "Pause on the balls of the feet before lowering.",
    "Seated Calf Raise": "Keep knees bent and control the stretch.",
    "Barbell Calf Raise": "Use the rack and work on level ground.",
    "Standing Dumbbell Calf Raise": "Keep weights at your sides and lower to the floor.",
}


@dataclass(frozen=True)
class Position(ExerciseTemplate):
    notes: str | None = None
    equipment: str | None = None
    requirements: list[str] | None = None
    alternatives: tuple[ExerciseTemplate, ...] = ()


def _option(row, name):
    requirements = REQUIREMENTS[name]
    equipment = (
        PUBLISHED_EQUIPMENT[name]
        if name in PUBLISHED_EQUIPMENT
        else (requirements[0] if requirements else "bodyweight")
    )
    option = Position(
        **{**asdict(row), "name": name},
        equipment=equipment,
        requirements=requirements,
        notes=CUES.get(name, ""),
    )
    if name == row.name:
        return option
    if name in {"Hamstring Walkout", "Pull-Up"}:
        return replace(option, reps=6, rest_seconds=max(row.rest_seconds, 120))
    if name in {"Barbell Pullover", "Dumbbell Pullover"}:
        return replace(option, reps=12, rest_seconds=90)
    if name in {
        "Barbell Reverse Lunge",
        "Dumbbell Reverse Lunge",
        "Close-Grip Bench Press",
    }:
        return replace(
            option, reps=min(row.reps, 8), rest_seconds=max(row.rest_seconds, 120)
        )
    if name in {
        "Barbell Row",
        "Underhand Barbell Row",
        "Barbell Squat",
        "Overhead Press",
        "Romanian Deadlift",
        "Barbell Bench Press",
    }:
        return replace(
            option, reps=min(row.reps, 8), rest_seconds=max(row.rest_seconds, 150)
        )
    return option


def _position(day, row):
    choices = DAY_CHOICES.get((day, row.name), CHOICES.get(row.name, ()))
    return replace(
        _option(row, row.name),
        alternatives=tuple(_option(row, name) for name in choices),
    )


def _workout(day: WorkoutTemplate):
    return replace(
        day,
        notes=DAY_NOTES.get(day.name, day.notes),
        exercises=tuple(_position(day.name, row) for row in day.exercises),
    )


def _program(plan: ProgramTemplate):
    guidance = plan.progression
    if plan.key != "walk-and-build":
        guidance += " Warm up each new lift with lighter practice reps. Track loads separately for each Exercise. For bodyweight work, improve control and range first."
    return replace(
        plan, progression=guidance, workouts=tuple(map(_workout, plan.workouts))
    )


PROGRAMS = tuple(map(_program, ORIGINALS))
