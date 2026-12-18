from app.equipment_requirements_v1 import REQUIREMENTS as ORIGINAL

ADDITIONAL_REQUIREMENTS = {
    "Underhand Barbell Row": ["barbell", "plates"],
    "Barbell Rear Delt Row": ["barbell", "plates"],
    "Barbell Reverse Curl": ["barbell", "plates"],
    "Lying Barbell Triceps Extension": ["barbell", "plates", "bench"],
    "Barbell Reverse Lunge": ["barbell", "plates", "rack"],
    "Dumbbell Fly": ["dumbbell", "bench"],
}

REQUIREMENTS = {**ORIGINAL, **ADDITIONAL_REQUIREMENTS}
