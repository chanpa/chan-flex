"""Frozen requirements at the introduction of per-option equipment."""

from copy import deepcopy

from app.published_equipment_v1 import PUBLISHED_EQUIPMENT

REQUIREMENTS = {
    "Barbell Ab Rollout": ["barbell", "plates"],
    "Barbell Bench Press": ["barbell", "plates", "rack", "bench"],
    "Barbell Curl": ["barbell", "plates"],
    "Barbell Good Morning": ["barbell", "plates", "rack"],
    "Barbell Row": ["barbell", "plates"],
    "Barbell Squat": ["barbell", "plates", "rack"],
    "Bird Dog": [],
    "Bodyweight Squat": [],
    "Bulgarian Split Squat": ["dumbbell", "bench"],
    "Cable Lateral Raise": ["cable"],
    "Calf Raise": ["calf_raise"],
    "Chest Fly": ["dual_cable"],
    "Chin-Up": ["pull_up_bar"],
    "Close-Grip Bench Press": ["barbell", "plates", "rack", "bench"],
    "Crunch": [],
    "Cycling": ["bicycle"],
    "Dead Bug": [],
    "Deadlift": ["barbell", "plates"],
    "Dumbbell Bench Press": ["dumbbell", "bench"],
    "Dumbbell Curl": ["dumbbell"],
    "Dumbbell Reverse Fly": ["dumbbell"],
    "Dumbbell Reverse Lunge": ["dumbbell"],
    "Dumbbell Romanian Deadlift": ["dumbbell"],
    "Dumbbell Shoulder Press": ["dumbbell"],
    "Dumbbell Shrug": ["dumbbell"],
    "Dumbbell Step-Up": ["dumbbell", "step"],
    "Elliptical": ["elliptical"],
    "Face Pull": ["cable", "rope_attachment"],
    "Farmer's Walk": ["dumbbell"],
    "Front Squat": ["barbell", "plates", "rack"],
    "Glute Bridge": [],
    "Goblet Squat": ["dumbbell"],
    "Hack Squat": ["hack_squat"],
    "Hammer Curl": ["dumbbell"],
    "Hanging Knee Raise": ["pull_up_bar"],
    "Hip Thrust": ["barbell", "plates", "bench"],
    "Incline Barbell Bench Press": ["barbell", "plates", "rack", "bench"],
    "Incline Dumbbell Press": ["dumbbell", "bench"],
    "Jump Rope": ["jump_rope"],
    "Kettlebell Swing": ["kettlebell"],
    "Lat Pulldown": ["lat_pulldown"],
    "Lateral Raise": ["dumbbell"],
    "Leg Curl": ["leg_curl"],
    "Leg Extension": ["leg_extension"],
    "Leg Press": ["leg_press"],
    "Machine Chest Press": ["machine_chest_press"],
    "Outdoor Running": [],
    "Outdoor Walking": [],
    "Overhead Press": ["barbell", "plates", "rack"],
    "Overhead Tricep Extension": ["dumbbell"],
    "Parallel Bar Dip": ["parallel_bars"],
    "Plank": [],
    "Pull-Up": ["pull_up_bar"],
    "Push-Up": [],
    "Romanian Deadlift": ["barbell", "plates"],
    "Rowing": ["rowing_machine"],
    "Seated Cable Row": ["cable_row"],
    "Seated Calf Raise": ["seated_calf_raise"],
    "Seated Leg Curl": ["seated_leg_curl"],
    "Side Plank": [],
    "Single Arm Dumbbell Row": ["dumbbell", "bench"],
    "Skull Crusher": ["ez_bar", "plates", "bench"],
    "Stair Climbing": ["stair_climber"],
    "Stationary Cycling": ["stationary_bike"],
    "Sumo Deadlift": ["barbell", "plates"],
    "Swimming": ["pool"],
    "Trap Bar Deadlift": ["trap_bar", "plates"],
    "Treadmill Running": ["treadmill"],
    "Treadmill Walking": ["treadmill"],
    "Tricep Pushdown": ["cable", "pushdown_attachment"],
    "Walking Lunge": ["dumbbell"],
    "Barbell Pullover": ["barbell", "plates", "bench"],
    "Dumbbell Pullover": ["dumbbell", "bench"],
    "Dumbbell Deadlift": ["dumbbell"],
    "Barbell Calf Raise": ["barbell", "plates", "rack"],
    "Standing Dumbbell Calf Raise": ["dumbbell"],
    "Chest-Supported Dumbbell Row": ["dumbbell", "bench"],
    "Hamstring Walkout": [],
    "Barbell Upright Row": ["barbell", "plates"],
    "Dumbbell Skull Crusher": ["dumbbell", "bench"],
}


def official_workouts(workouts: list[dict]) -> list[dict]:
    """Only original Official choices have reliable provenance without a list."""
    result = deepcopy(workouts)
    for workout in result:
        for position in workout["exercises"]:
            for row in [position, *position.get("alternatives", [])]:
                name = row["name"]
                if "requirements" in row or name not in PUBLISHED_EQUIPMENT:
                    continue
                category = PUBLISHED_EQUIPMENT[name]
                if row.get("equipment", category) == category:
                    row["requirements"] = REQUIREMENTS[name].copy()
    return result
