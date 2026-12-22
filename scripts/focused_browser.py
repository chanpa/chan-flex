"""Run the Chromium journeys affected by a committed change."""

import os
import subprocess
import sys

PLANK = "e2e/test_exercise_alternatives.py::test_separate_plank_correction"
TIMER = "e2e/test_hold_timer.py::test_mobile_hold_and_cardio"
PROGRESS = "e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds"
RECORDS = (
    "e2e/test_progress_workout_journey.py::"
    "test_personal_records_agree_across_exercise_overview_and_finished_session"
)
CARDIO = "e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown"


def journeys(path):
    if path in {
        "app/frontend/static/active-session.js",
        "app/frontend/static/session-review.js",
        "app/frontend/templates/sessions/active.html",
        "app/routes/sessions.py",
        "app/services/session_writes.py",
    }:
        return PLANK, TIMER, PROGRESS
    if path in {
        "app/frontend/static/cardio-timers.js",
        "app/frontend/templates/sessions/_cardio.html",
        "app/services/cardio_timers.py",
    }:
        return (TIMER,)
    if path in {
        "app/frontend/templates/sessions/detail.html",
        "app/services/workout_history.py",
    }:
        return PLANK, TIMER, PROGRESS, RECORDS
    if path == "app/services/cardio_exercise_progress.py":
        return (CARDIO,)
    if path in {
        "app/frontend/templates/progress/_exercise.html",
        "app/services/progress.py",
        "app/routes/progress.py",
    }:
        return RECORDS, CARDIO
    if (
        path.startswith("app/frontend/templates/progress/")
        or path == "app/services/strength_progress.py"
    ):
        return (RECORDS,)
    return ()


def main(base):
    diff = subprocess.check_output(
        ["git", "diff", "--name-only", "--no-renames", "-z", base, "HEAD", "--"]
    )
    selected = {}
    for path in os.fsdecode(diff).split("\0"):
        for journey in journeys(path):
            selected.setdefault(journey, []).append(path)
    if not selected:
        return
    for journey, paths in selected.items():
        print(f"Chromium {journey} selected by {', '.join(paths)}", flush=True)
    subprocess.run(["make", "browser-deps"], check=True)
    os.execvp("uv", ["uv", "run", "--locked", "pytest", "-q", *selected])


if __name__ == "__main__":
    main(sys.argv[1])
