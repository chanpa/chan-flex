from app.db.models.exercise import MuscleGroup, MuscleRole


MUSCLE_ROLE_COLORS = {
    MuscleRole.PRIMARY: "#ef4444",
    MuscleRole.SECONDARY: "#facc15",
    MuscleRole.TERTIARY: "#22c55e",
}


def muscle_palette(exercise):
    muscle_colors = {muscle.value: "#ffffff" for muscle in MuscleGroup}
    for exercise_muscle in exercise.muscles:
        muscle_colors[exercise_muscle.muscle.value] = MUSCLE_ROLE_COLORS[
            exercise_muscle.role
        ]
    return muscle_colors
