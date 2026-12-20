"""Descriptive Workout names for Official Programs and new local samples."""

from dataclasses import replace

from app.official_program_templates_v2 import PROGRAMS as ORIGINALS

WORKOUT_NAMES = {
    "full-body-ab": ("Full Body A · Squat and Bench", "Full Body B · Hinge and Press"),
    "upper-lower": ("Upper · Bench and Row", "Lower · Squat and Hinge"),
    "push-pull-legs": (
        "Push · Chest and Shoulders",
        "Pull · Back and Biceps",
        "Legs · Squats and Hinges",
    ),
    "core-and-balance": ("Floor-Based Core", "Squats, Steps and Balance"),
    "beginner-5x5": ("5×5 A · Bench and Row", "5×5 B · Overhead Press and Deadlift"),
    "classic-body-part-split": (
        "Chest Presses and Flyes",
        "Back Rows and Pulldowns",
        "Legs · Quads and Hamstrings",
        "Shoulder Press and Raises",
        "Arms · Biceps and Triceps",
    ),
}


def _rename(plan):
    if plan.key not in WORKOUT_NAMES:
        return plan
    return replace(
        plan,
        workouts=tuple(
            replace(day, name=name)
            for day, name in zip(plan.workouts, WORKOUT_NAMES[plan.key], strict=True)
        ),
    )


PROGRAMS = tuple(map(_rename, ORIGINALS))
