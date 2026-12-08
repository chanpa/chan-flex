from collections.abc import Iterable

from app.db.models import WorkoutExercise
from app.db.models.exercise import MuscleGroup, MuscleRole
from app.services.muscles import MUSCLE_ROLE_COLORS


MUSCLE_ROLE_PRIORITY = {
    MuscleRole.PRIMARY: 3,
    MuscleRole.SECONDARY: 2,
    MuscleRole.TERTIARY: 1,
}


def build_workout_muscle_colors(
    workout_exercises: Iterable[WorkoutExercise],
) -> dict[str, str]:
    """Return the muscle map colors for a workout detail page."""
    muscle_roles: dict[MuscleGroup, MuscleRole] = {}
    for workout_exercise in workout_exercises:
        for exercise_muscle in workout_exercise.exercise.muscles:
            current_role = muscle_roles.get(exercise_muscle.muscle)
            if (
                current_role is None
                or MUSCLE_ROLE_PRIORITY[exercise_muscle.role]
                > MUSCLE_ROLE_PRIORITY[current_role]
            ):
                muscle_roles[exercise_muscle.muscle] = exercise_muscle.role

    muscle_colors = {
        muscle.value: MUSCLE_ROLE_COLORS.get(muscle_roles.get(muscle), "#ffffff")
        for muscle in MuscleGroup
    }
    return muscle_colors
