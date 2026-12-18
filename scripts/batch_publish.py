"""Publish a reviewed ticket using explicit acceptance evidence."""

import json
import re
import subprocess

from batch_live import (
    REPO,
    api,
    check_pr_identity,
    eligible,
    checklist,
    issue_state,
    git,
    integrated,
    pulls,
    require,
)


def write(method, path, **payload):
    subprocess.run(
        [
            "gh",
            "api",
            f"repos/{REPO}/{path}",
            "--method",
            method,
            "--input",
            "-",
            "--silent",
        ],
        input=json.dumps(payload),
        text=True,
        check=True,
    )


def description(ticket, report):
    require(
        all(report[k] == ticket[k] for k in ("head", "base")),
        "Evidence revision mismatch",
    )
    criteria = report["criteria"]
    require(isinstance(criteria, dict), "Expected criteria mapping")
    parts = [
        report["summary"],
        "## User story validation",
        report["stories"],
        f"Reviewed {ticket['head']} against {ticket['base']}",
    ]
    require(
        all(isinstance(part, str) and part.strip() for part in parts),
        "Supply summary and story validation",
    )
    for text, result in criteria.items():
        require(
            result is None or isinstance(result, str) and result.strip(),
            "Supply evidence or null",
        )
        parts.append(f"- {text} — {result or 'Gap (unverified)'}")
    require(
        not re.search(
            r"\b(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?\s+(?:[\w.-]+/[\w.-]+)?#\d+|\b(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?\s+https?://",
            "\n".join(parts),
            re.I,
        ),
        "Remove closing references from evidence",
    )
    if all(criteria.values()):
        parts.append(f"Closes #{ticket['issue']}")
    return "\n\n".join(parts)


def current_pr(ticket, *, before_push=False):
    candidates = [
        p
        for p in pulls()
        if p["state"] == "open"
        or p["head"]["ref"] == ticket["branch"]
        or p["number"] == ticket.get("pr")
    ]
    if not candidates and not ticket.get("pr"):
        return None
    require(len(candidates) == 1, "Missing or ambiguous PR")
    pr = candidates[0]
    check_pr_identity(ticket, pr, before_push=before_push)
    return pr


def publish(ticket, report, save):
    body = description(ticket, report)
    head = integrated(ticket)
    require(ticket.get("verified") == head, "Run verify first")
    branch = ticket["branch"]
    criteria = report["criteria"]
    marks, updated, original = issue_state(ticket, criteria)
    pr = current_pr(ticket, before_push=True)
    remote = git(
        "for-each-ref", "--format=%(objectname)", f"refs/remotes/origin/{branch}"
    )
    require(
        not remote
        or pr
        or remote in (ticket.get("pending_head"), ticket.get("before_push")),
        "Reconcile unexpected remote branch",
    )
    old = ticket.get("publication_body")
    if pr:
        require(
            pr["body"] and pr["body"] in (body, old, ticket.get("pending_body")),
            "PR changed",
        )
        old = pr["body"]
        ticket.update(
            pr=pr["number"], published_head=pr["head"]["sha"], publication_body=old
        )
    if ticket.get("pending_body") != body or "original_issue" not in ticket:
        ticket.update(original_issue=original, pending_issue=updated, original_pr=old)
    ticket.update(
        before_push=remote,
        pending_head=head,
        pending_base=ticket["base"],
        pending_body=body,
        expected_marks=[marks, checklist(updated, criteria)[0]],
    )
    save()
    if remote != head:
        git("push", "origin", f"{head}:refs/heads/{branch}", cwd=ticket["worktree"])
    integrated(ticket, published=True)
    pr = current_pr(ticket)
    if not pr:
        write(
            "POST", "pulls", head=branch, base="main", title=ticket["title"], body=body
        )
    pr = current_pr(ticket)
    require(pr, "Confirm PR publication")
    if pr["body"] != body:
        reason = "PR changed" if pr["body"] != old else "PR update pending"
        raise ValueError(
            f"{reason}. Use show to compare original_pr and pending_body "
            "with GitHub for manual resolution, then repeat publish"
        )
    ticket.update(pr=pr["number"], published_head=head, publication_body=body)
    save()
    marks, updated, live = issue_state(ticket, criteria)
    if live != updated:
        latest = api(f"issues/{ticket['issue']}")["body"]
        reason = (
            "Issue changed"
            if latest != ticket["original_issue"]
            else "Checklist pending"
        )
        raise ValueError(
            f"{reason}. Use show to compare original_issue and pending_issue "
            "with GitHub for manual resolution, then repeat publish"
        )
    require(current_pr(ticket)["body"] == body, "PR changed")
    integrated(ticket, published=True)
    ticket["expected_marks"] = [marks]
    ticket.update(criteria=criteria, evidence_head=head, evidence_base=ticket["base"])
    for key in (
        "original_pr",
        "original_issue",
        "pending_issue",
        "pending_body",
        "pending_head",
        "pending_base",
        "before_push",
    ):
        del ticket[key]


def merge(ticket, head):
    require(head == ticket["head"], "Merge authorization head mismatch")
    number = ticket["pr"]
    if any(p["number"] == number and p["merged_at"] for p in pulls()):
        return
    eligible(ticket)
    require(
        ticket.get("criteria"),
        "Finish publication",
    )
    issue_state(ticket, ticket["criteria"])
    require(current_pr(ticket)["body"] == ticket["publication_body"], "PR changed")
    integrated(ticket, published=True)
    write("PUT", f"pulls/{number}/merge", sha=head, merge_method="merge")
