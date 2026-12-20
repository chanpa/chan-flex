"""Reviewed tendon routines shared by Discover and Program templates."""

from app.db.models import Exercise
from app.db.models.exercise import ExerciseMuscle, ExerciseType
from app.isometric_exercises_v1 import HOLDS
from app.services.exercise_revisions import official_id, reviewed_exercise

KNEE = ("Leg Extension Hold", "Wall Sit", "Spanish Squat Hold")
STRAIGHT_CALF = (
    "Standing Calf Raise Hold",
    "Single-Leg Calf Raise Hold",
    "Dumbbell Calf Raise Hold",
)
BENT_CALF = ("Bent-Knee Calf Raise Hold", "Seated Calf Raise Hold")
PRESS = ("Push-Up Hold", "Wall Press Hold", "Dumbbell Bench Press Hold")
ROTATION = ("Wall External Rotation Hold", "Cable External Rotation Hold")
CURL = ("Dumbbell Curl Hold", "Cable Curl Hold", "Self-Resisted Curl Hold")
EXTENSION = ("Dumbbell Wrist Extension Hold", "Self-Resisted Wrist Extension")
FLEXION = ("Dumbbell Wrist Flexion Hold", "Self-Resisted Wrist Flexion")
SEPARATE = {"Single-Leg Calf Raise Hold", *ROTATION, *CURL[1:], *EXTENSION, *FLEXION}

ROUTINES = {
    "Knee": (KNEE,),
    "Achilles": (STRAIGHT_CALF, BENT_CALF),
    "Shoulder": (PRESS, ROTATION),
    "Elbow and Forearm": (CURL, EXTENSION, FLEXION),
    "Upper Body": (PRESS, ROTATION, CURL),
    "Lower Body": (KNEE, STRAIGHT_CALF),
}


def listings():
    holds = {hold.name: hold for hold in HOLDS}

    def option(name):
        definition = holds[name].definition()
        muscles = [ExerciseMuscle(**row) for row in definition.pop("muscles")]
        exercise = Exercise(
            id=official_id(name),
            exercise_type=ExerciseType.STRENGTH,
            muscles=muscles,
            **definition,
        )
        return {
            "name": name,
            "exercise": reviewed_exercise(exercise),
            "requirements": exercise.requirements,
            "equipment": exercise.equipment.value,
            "sets": 3,
            "seconds": 30,
            "side": "separate" if name in SEPARATE else "together",
            "rest_seconds": 60,
        }

    for area, groups in ROUTINES.items():
        key = "tendon-" + area.lower().replace(" ", "-")
        yield (
            key,
            {
                "display_name": "Chan Flex",
                "usage": "Optional after training or in a separate session.",
                "frequency": "Every three days if it fits your training.",
                "workouts": [
                    {
                        "name": f"{area} Tendon Conditioning",
                        "role": "supplementary",
                        "notes": "Keep a controlled effort short of failure. When all three holds feel manageable, increase resistance slightly or try the harder variation.",
                        "exercises": [
                            {
                                **option(first),
                                "alternatives": [option(name) for name in others],
                            }
                            for first, *others in groups
                        ],
                    }
                ],
            },
        )
