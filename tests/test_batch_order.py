"""Read-only coordinator decisions through the same CLI as the worker."""

import json

from tests import test_workflow

BATCH = test_workflow.BATCH
repo = test_workflow.repo
prepared = test_workflow.prepared
tracker = test_workflow.tracker


def test_handoff_expands_282_scope(repo, prepared, tracker):
    db, save = tracker
    db["issues/2"]["body"] = (
        "### Product stories\n\nEX-02–03, PLAN-03–04, PLAN-06, PLAN-08–11, "
        "\n- UI-only – SESSION-01–05, SESSION-07, HISTORY-02, PROGRESS-03–07.\n"
        "Also SESSION-02-SESSION-04, PLAN-08-09 and PLAN-06. See UTF-compatible-8 and HTTP-only headers."
    )
    save()
    output = repo(*BATCH, "handoff", "2", cwd=prepared).stdout
    assert "Pause" not in output
    assert output.split("Affected stories in docs/product-spec.md: ")[1].splitlines()[
        0
    ] == (
        "EX-02, EX-03, HISTORY-02, PLAN-03, PLAN-04, PLAN-06, PLAN-08, PLAN-09, "
        "PLAN-10, PLAN-11, PROGRESS-03, PROGRESS-04, PROGRESS-05, PROGRESS-06, "
        "PROGRESS-07, SESSION-01, SESSION-02, SESSION-03, SESSION-04, SESSION-05, SESSION-07"
    )


def test_correct_unresolved_scope_before_delegation(repo, prepared, tracker):
    db, save = tracker
    db["issues/2"]["body"] = (
        "OPS-08, new PLAN-99, PLAN-97–98 proposed, PLAN-90, MISSING-01, "
        "SESSION-05–01, EX-02–PLAN-04, PLAN-08–xx."
    )
    save()
    cmd = (*BATCH, "handoff", "2")
    output = repo(*cmd).stdout
    assert "Proposed stories requiring coverage: PLAN-97, PLAN-98, PLAN-99" in output
    assert "Unknown stories: MISSING-01, PLAN-90" in output
    for invalid in ("SESSION-05–01", "EX-02–PLAN-04", "PLAN-08–xx"):
        assert f"Invalid story range: {invalid}" in output
    assert "Pause" in output and "--stories" in output
    corrected = repo(*cmd, "--stories", "EX-02-03", "OPS-08").stdout
    assert "EX-02, EX-03, OPS-08" in corrected and "Pause" not in corrected
    assert "Pause" in repo(*cmd, "--stories", "OPS-99").stdout


def test_handoff_pauses_for_malformed_first_endpoint(repo, prepared, tracker):
    db, save = tracker
    db["issues/2"]["body"] = "### Product stories\nOPS-08, SESSION-xx–05"
    save()
    cmd = (*BATCH, "handoff", "2")
    output = repo(*cmd).stdout
    assert "Invalid story range: SESSION-xx–05" in output and "Pause" in output
    corrected = repo(*cmd, "--stories", "OPS-08", "SESSION-04–05").stdout
    assert "OPS-08, SESSION-04, SESSION-05" in corrected and "Pause" not in corrected


PLAN = """## Implementation order

Start with #292. Follow the phases in sequence across #291 (Library and Discover) and #280 (Tendon Health). Within each phase, work from left to right, one issue at a time.

| Phase | Issues in order | Focus |
| --- | --- | --- |
| 1 | #292 → #293 → #294 → #295 → #296 | Library |
| 2 | #281 → #282 → #283 → #284 → #285 | Equipment |
| 3 | #286 → #287 → #288 → #289 | Schedule |
| 4 | #297 → #298 → #299 | Standalone |
| 5 | #300 → #290 | Official |

## Issue map
| 6 | #999 | unrelated |
"""
ORDER = [*range(292, 297), *range(281, 290), 297, 298, 299, 300, 290]


def replay(repo, tracker, last):
    db, save = tracker
    pulls = db["pulls?state=all&per_page=100"][0]
    for parent, numbers in [(291, range(292, 301)), (280, range(281, 291))]:
        db[f"issues/{parent}"] = dict(number=parent, body=PLAN)
        children = []
        for number in numbers:
            merged = ORDER.index(number) <= ORDER.index(last)
            if merged:
                pulls.append(
                    dict(pulls[0], number=number + 100, body=f"Closes #{number}")
                )
            child = dict(db["issues/1" if merged else "issues/2"], number=number)
            children.append(child)
            db[f"issues/{number}"] = child
            db[f"issues/{number}/dependencies/blocked_by"] = [[]]
        db[f"issues/{parent}/sub_issues"] = [children]
        save()
        repo(*BATCH[:-1], str(parent), "init", "--github", *map(str, numbers))


def test_resume_shared_plan_from_linked_worktree(repo, tracker, tmp_path):
    work = tmp_path / "linked"
    repo("git", "worktree", "add", "--detach", work)
    (work / "notes").write_text("private")
    for last, phase, parent, issue in [
        (296, 2, 280, 281),
        (285, 3, 280, 286),
        (289, 4, 291, 297),
        (299, 5, 291, 300),
        (300, 5, 280, 290),
    ]:
        replay(repo, tracker, last)
        paths = list((tmp_path / ".git/batches").glob("*.json"))
        before = [p.read_bytes() for p in paths]
        output = repo(*BATCH[:-1], "291", "status", cwd=work).stdout
        assert f"Phase {phase}, parent #{parent}, ticket #{issue}" in output
        assert (
            "Implementation order" in output and "#291" in output and "#280" in output
        )
        assert f"repeat prepare for #{issue}" in output
        assert [p.read_bytes() for p in paths] == before
        assert (work / "notes").read_text() == "private"
        for path in paths:
            path.unlink()
        del tracker[0]["pulls?state=all&per_page=100"][0][1:]


def test_pause_on_conflicting_or_unavailable_observations(repo, tracker):
    replay(repo, tracker, 296)
    db, save = tracker
    cmd = (*BATCH[:-1], "291", "status")

    db["issues/291"]["body"] = PLAN.replace("## Implementation", "### Implementation")
    save()
    for parent in ("291", "280"):
        output = repo(*BATCH[:-1], parent, "status").stdout
        assert "repeat prepare for #281" in output
        assert "repeat prepare for #297" not in output

    def paused(reason, *args):
        save()
        output = repo(*cmd, *args).stdout
        assert reason in output and "Next: Pause" in output
        assert "repeat prepare" not in output

    db["issues/291"]["body"] = PLAN.replace("Implementation order", "Roadmap")
    paused("Implementation order")
    db["issues/291"]["body"] = PLAN
    db["issues/281/dependencies/blocked_by"] = [[dict(number=9, state="open")]]
    paused("Dependency #9 unresolved")
    db["issues/281/dependencies/blocked_by"] = [[]]
    db["issues/280"]["body"] = PLAN.replace("#281 → #282", "#282 → #281")
    paused("Conflicting Implementation order")
    db["issues/280"]["body"] = PLAN
    paused("current instructions", "--order", "282", "281")
    db["issues/296"]["state"] = "open"
    paused("stale checkpoint for #296")
    db["issues/296"]["state"] = "closed"
    del db["issues/280"]
    paused("Observation unavailable")


def test_explicit_single_parent_order(repo, prepared):
    output = repo(*BATCH, "status", "--order", "2").stdout
    assert "explicit checkpoint order for #100" in output
    assert "continue implementation for #2" in output
    assert "Pause" in repo(*BATCH, "status", "--order", "3").stdout


def test_cross_parent_status_keeps_review_gate(repo, tracker, tmp_path):
    replay(repo, tracker, 296)
    owner = (*BATCH[:-1], "280")
    repo(*owner, "prepare", "281", "feature", tmp_path / "work")
    repo(*owner, "record", "281", "review")
    path = tmp_path / ".git/batches/280.json"
    checkpoint = json.loads(path.read_text())
    ticket = checkpoint["tickets"][0]
    ticket["verified"] = ticket["head"]
    path.write_text(json.dumps(checkpoint))
    output = repo(*BATCH[:-1], "291", "status").stdout
    assert "Next: complete independent Standards and Spec reviews" in output
    assert "coordinator can publish" not in output
