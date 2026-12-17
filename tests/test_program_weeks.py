from datetime import date, datetime

from app.db.models import ProgramRun


def test_local_program_weeks_exclude_multiple_pauses_across_dst():
    # Friday just after midnight in Helsinki. Summer time starts Sunday.
    run = ProgramRun(started_on=datetime(2026, 3, 26, 22, 30))

    def week(month, day):
        return run.week(date(2026, month, day), "Europe/Helsinki")

    assert week(3, 30) == week(4, 2) == 1
    assert week(4, 3) == 2
    run.pause(date(2026, 3, 30))
    assert week(4, 9) == 1
    run.resume(date(2026, 4, 1))
    assert week(4, 4) == 1
    assert week(4, 5) == 2
    run.pause(date(2026, 4, 5))
    run.resume(date(2026, 4, 5))
    assert week(4, 5) == 2
    run.pause(date(2026, 4, 6))
    run.resume(date(2026, 4, 14))
    assert week(4, 19) == 2
    assert week(4, 20) == 3
