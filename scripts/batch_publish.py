"""Publish a reviewed ticket using explicit acceptance evidence."""

import json
import re
import subprocess

from batch_live import REPO, eligible, api, git, integrated, pulls, require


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


def checklist(body, criteria):
    lines = body.splitlines(keepends=True)
    active = False
    found = []
    marks = []
    for i, line in enumerate(lines):
        if line.startswith("#"):
            active = line.strip() == "## Acceptance criteria"
        elif active and line.strip():
            match = re.fullmatch(r"- \[([ xX])\] (.+)", line.rstrip("\r\n"))
            require(match, "Expected one checklist item per criterion")
            text = match[2]
            found.append(text)
            marks.append(match[1])
            if criteria.get(text) and match[1] == " ":
                lines[i] = line.replace("[ ]", "[x]", 1)
    require(found and found == list(criteria), "Acceptance criteria changed")
    return marks, "".join(lines)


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
    valid = [ticket["head"]]
    if before_push:
        valid.extend([ticket.get("published_head"), ticket.get("pending_head")])
    require(
        pr["number"] == ticket.get("pr", pr["number"])
        and pr["state"] == "open"
        and pr["title"] == ticket["title"]
        and pr["base"]["ref"] == "main"
        and pr["head"]["ref"] == ticket["branch"]
        and pr["head"]["sha"] in valid
        and (pr["head"]["repo"] or {}).get("full_name") == REPO,
        "PR identity changed",
    )
    return pr


def issue_state(ticket, criteria):
    issue = api(f"issues/{ticket['issue']}")
    require(issue["state"] == "open", "Issue closed")
    marks, updated = checklist(issue["body"], criteria)
    require(marks in ticket.get("expected_marks", [marks]), "Criterion changed")
    return marks, updated, updated != issue["body"]


def publish(ticket, report, save):
    body = description(ticket, report)
    head = integrated(ticket)
    require(ticket.get("verified") == head, "Run verify first")
    branch = ticket["branch"]
    criteria = report["criteria"]
    marks, updated, _ = issue_state(ticket, criteria)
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
    ticket.update(
        before_push=remote,
        pending_head=head,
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
    elif pr["body"] != body:
        require(old and pr["body"] == old, "PR changed")
        write("PATCH", f"pulls/{pr['number']}", body=body)
    pr = current_pr(ticket)
    require(pr and pr["body"] == body, "Confirm PR publication")
    ticket.update(pr=pr["number"], published_head=head, publication_body=body)
    save()
    _, updated, changed = issue_state(ticket, criteria)
    if changed:
        write("PATCH", f"issues/{ticket['issue']}", body=updated)
    marks, _, changed = issue_state(ticket, criteria)
    require(not changed, "Confirm checklist update")
    ticket["expected_marks"] = [marks]
    ticket.update(criteria=criteria, evidence_head=head, evidence_base=ticket["base"])
    del ticket["pending_body"], ticket["pending_head"], ticket["before_push"]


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
