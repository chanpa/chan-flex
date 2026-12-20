"""Reviewing the parent journey through the batch CLI."""

import json

import pytest
from tests import test_workflow

repo = test_workflow.repo
tracker = test_workflow.tracker
latest_pr = test_workflow.latest_pr
BATCH = test_workflow.BATCH


@pytest.fixture
def placement_audit(repo, tracker):
    db, save = tracker
    db["issues/100"].update(body="### Acceptance criteria\n- [ ] Placement")
    db["issues/100/sub_issues"] = [[{"number": 1}]]
    db["issues/1"]["body"] = "## Acceptance criteria\n- [x] Placement"
    pr = latest_pr(db)
    sha = pr["head"]["sha"]
    observation = "test_tendon_placement advanced only Upper / Lower on finish."
    pr["body"] = (
        f"## User story validation\n\n- PLAN-13 — {observation}\n\n"
        f"Reviewed {sha} against {sha}\n\n- Placement — {observation}\n\nCloses #1"
    )
    db["run"] = [
        dict(
            event="push",
            headBranch="main",
            headSha=sha,
            status="completed",
            conclusion="success",
        )
    ]
    save()
    return db, save


def test_audit_reports_current_observation_without_checking_parent(
    repo, placement_audit, tmp_path
):
    before = (tmp_path / "responses").read_bytes()
    report = repo(*BATCH, "audit").stdout
    assert "REVIEW: Placement" in report
    assert "#1 PR #9 reviewed " + latest_pr(placement_audit[0])["head"]["sha"] in report
    assert "PLAN-13 — test_tendon_placement advanced only Upper / Lower" in report
    assert (tmp_path / "responses").read_bytes() == before


def test_audit_keeps_negative_assertions(repo, placement_audit):
    db, save = placement_audit
    pr = latest_pr(db)
    pr["body"] = pr["body"].replace(
        "advanced only Upper / Lower on finish.",
        "confirmed a standalone finish did not run the schedule update.",
    )
    save()
    assert "REVIEW: Placement" in repo(*BATCH, "audit").stdout


@pytest.mark.parametrize(
    "change, reason",
    [
        ("head", "superseded review"),
        ("Gap (unverified)", "missing assertion"),
        ("test_ready was not run", "missing assertion"),
        ("Did not run test_ready on this branch.", "missing assertion"),
        ("Did not perform manual verification on this branch.", "missing assertion"),
        ("Please run test_ready before merging.", "missing assertion"),
        ("Manual check still pending", "missing assertion"),
        ("Manual verification still pending", "missing assertion"),
        ("test_ready was skipped", "missing assertion"),
        ("Manual verification has not been performed", "missing assertion"),
        ("test_ready has not been run", "missing assertion"),
        ("test_ready hasn't yet been executed", "missing assertion"),
        ("Manual check has not been completed", "missing assertion"),
        ("Manual review is yet to be performed", "missing assertion"),
        ("Manual verification has not taken place", "missing assertion"),
        ("Manual check remains outstanding", "missing assertion"),
        ("Manual check to be done", "missing assertion"),
        ("story", "missing or ambiguous story"),
        ("obsolete", "unknown story"),
        ("pending", "missing main verification"),
        ("criterion", "missing or ambiguous assertion"),
    ],
)
def test_audit_leaves_gaps_open(repo, placement_audit, change, reason):
    db, save = placement_audit
    pr = latest_pr(db)
    if change == "head":
        pr["body"] = pr["body"].replace(
            "Reviewed " + pr["head"]["sha"], "Reviewed " + "b" * 40
        )
    elif reason == "missing assertion":
        pr["body"] = pr["body"].replace(
            "test_tendon_placement advanced only Upper / Lower on finish.",
            change,
        )
    elif change == "obsolete":
        pr["body"] = pr["body"].replace("PLAN-13", "PLAN-999")
    elif change == "story":
        pr["body"] = pr["body"].replace("PLAN-13", "pending")
    elif change == "pending":
        db["run"][0].update(status="in_progress", conclusion=None)
    else:
        pr["body"] = pr["body"].replace("- Placement", "- Old")
    save()
    report = repo(*BATCH, "audit", check=False)
    assert report.returncode and "OPEN: Placement" in report.stdout
    assert reason in report.stdout


def test_cross_parent_placement_requires_both_observations(
    repo, placement_audit, tmp_path
):
    db, save = placement_audit
    db["issues/100"]["body"] = (
        "### Acceptance criteria\n- [x] Both schedules\n- [ ] Other"
    )
    db["issues/291"] = {"number": 291}
    db["issues/291/sub_issues"] = [[{"number": 300}]]
    db["issues/300"] = dict(db["issues/1"], number=300)
    body = (
        latest_pr(db)["body"]
        .replace("PLAN-13", "PLAN-09, PLAN-12")
        .replace(
            "test_tendon_placement advanced only Upper / Lower on finish.",
            "Manual finish left both dates unchanged.",
        )
        .replace("Closes #1", "Closes #300")
    )
    db["pulls?state=all&per_page=100"][0].append(
        dict(latest_pr(db), number=326, body=body)
    )
    save()
    mapping = tmp_path / "sources.json"
    mapping.write_text(
        json.dumps(
            {
                "Both schedules": [
                    dict(parent=291, issue=300, criterion="Placement"),
                    dict(issue=1, criterion="Placement"),
                ]
            }
        )
    )
    cmd = (*BATCH, "audit", "--mapping", mapping)
    report = repo(*cmd, check=False)
    assert report.returncode and "OPEN: Other" in report.stdout
    assert "REVIEW: Both schedules" in report.stdout
    assert "cross-parent #291" in report.stdout and "#300 PR #326" in report.stdout
    assert (
        "PLAN-09, PLAN-12 — Manual finish left both dates unchanged." in report.stdout
    )
    assert "#1 PR #9" in report.stdout
    db["issues/300"]["body"] += " changed"
    save()
    report = repo(*cmd, check=False)
    assert (
        "OPEN: Both schedules" in report.stdout and "changed criterion" in report.stdout
    )
    assert "#1 PR #9" in report.stdout


def test_audit_rejects_ambiguous_mappings(repo, placement_audit, tmp_path):
    mapping = tmp_path / "ambiguous.json"
    mapping.write_text(
        '{"Placement": [], "Placement": [{"issue":1, "criterion":"Placement"}]}'
    )
    report = repo(*BATCH, "audit", "--mapping", mapping, check=False)
    assert report.returncode and "Duplicate mapping" in report.stderr
