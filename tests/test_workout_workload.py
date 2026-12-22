import pytest

from app.db.models import Workout, WorkoutExercise
from app.services.published_workouts import published_workouts
from app.services.workout_workload import workout_facts, workout_set_total


def test_mixed_workload_counts_one_choice_and_estimates_both_sides():
    workout = Workout(
        exercises=[
            WorkoutExercise(position=1, sets=2, reps=8, rest_seconds=60),
            WorkoutExercise(position=1, sets=2, reps=8, rest_seconds=60),
            WorkoutExercise(position=2, sets=3, seconds=15, side="separate"),
            WorkoutExercise(position=3, targets={"duration": 900}),
        ]
    )
    # Two lifts take 244 and 150 seconds including setup, followed by 15 minutes.
    assert workout_set_total(workout) == 5
    assert workout_facts(workout) == ("5 sets · 15 min", 22)


@pytest.mark.parametrize(
    ("alternative", "expected"),
    [
        ({"sets": 2, "reps": 30}, ("2 sets", 2)),
        ({"sets": 1, "reps": 8}, ("Varies by choice", 2)),
        ({"targets": {"duration": 600}}, ("Varies by choice", 2)),
        ({"targets": {"distance": 1}}, ("Varies by choice", None)),
    ],
)
def test_published_workload_only_shows_totals_common_to_all_choices(
    alternative, expected
):
    squat = {
        "name": "Squat",
        "sets": 2,
        "reps": 8,
        "alternatives": [{"name": "Alternative", **alternative}],
    }
    snapshot = {"workouts": [{"name": "Lower body", "exercises": [squat]}]}
    (workout,) = published_workouts(snapshot)
    assert workout_facts(workout) == expected


def test_cardio_without_duration_does_not_invent_an_estimate():
    workout = Workout(exercises=[WorkoutExercise(position=1, targets={"distance": 5})])
    assert workout_facts(workout) == ("No duration target", None)
    workout.exercises[0].targets = {"duration": 90}
    assert workout_facts(workout) == ("1 min 30 s", 2)
