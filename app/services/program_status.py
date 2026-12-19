from datetime import date

from app.db.models import Program, Workout
from app.services.timezones import local_today


def start_blocker(program: Program | None, workout: Workout) -> str | None:
    """Check availability before resuming or creating a Session."""
    if program is None:
        return "This workout is archived." if workout.is_archived else None
    if not workout.is_available_in(program):
        return "This workout is archived or belongs to an archived program."
    if program.run_paused:
        return "Resume this Program before starting a Workout."
    if program.following_paused:
        return "Follow this Program before starting a Workout."
    return None


class ProgramStatus:
    def __init__(
        self, program: Program, timezone_name: str | None, today: date | None = None
    ):
        self.program = program
        self.followed = not program.is_archived and not program.following_paused
        self.paused = program.run_paused
        self.training_open = self.followed and not self.paused
        run = program.current_run
        self.week = (
            run.week(today or local_today(timezone_name), timezone_name)
            if run
            else None
        )
        self.established = bool(run and run.started_on)
        self.provisional = bool(self.week and not self.established)
        self.duration_reached = bool(
            self.established
            and program.duration_weeks
            and self.week
            and self.week > program.duration_weeks
        )

    @property
    def run_action(self) -> str | None:
        if not self.followed or not self.established:
            return None
        return "resume" if self.paused else "pause"

    def first_start(self) -> Workout | None:
        if self.week:
            return None
        return next(
            (
                w
                for w in self.program.workouts
                if w.role == "regular" and self.can_start(w)
            ),
            None,
        )

    def can_start(self, workout: Workout) -> bool:
        return start_blocker(self.program, workout) is None and bool(workout.exercises)
