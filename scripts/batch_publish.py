"""Publish a reviewed ticket using explicit acceptance evidence."""

import difflib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlencode

from batch_live import (
    REPO,
    api,
    check_pr_identity,
    eligible,
    checklist,
    issue_lines,
    issue_state,
    git,
    integrated,
    open_pulls,
    pages,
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
    if ticket.get("pr"):
        # Check for competing open PRs and previous uses of this branch.
        head = urlencode({"head": f"{REPO.split('/')[0]}:{ticket['branch']}"})
        prs = open_pulls() + pages(f"pulls?state=closed&per_page=100&{head}")
    else:
        prs = pulls()
    candidates = [
        p
        for p in prs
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


def comparison(folder, name, number, original, proposed, live):
    versions = {"original": original, "proposed": proposed, "live": live}
    for label, text in versions.items():
        if text is not None:
            (folder / f"{name.lower()}.{label}.md").write_bytes(text.encode())
    if live == proposed:
        status = "already applied"
    elif live is None:
        status = "absent"
    else:
        status = "unchanged" if original == live else "changed"
    print(f"{name} #{number}: {status}")
    for label, text in versions.items():
        if text is None or text == original or (label == "live" and text == proposed):
            continue
        print(f"  original -> {label}")
        lines = difflib.unified_diff(
            issue_lines(original),
            issue_lines(text),
            n=0,
        )
        for index, line in enumerate(lines):
            if index < 2:
                continue
            if index >= 12:
                print("  … see files for full text")
                break
            visible = json.dumps(line.rstrip("\r\n"), ensure_ascii=False)[1:-1]
            print("  " + (visible if len(visible) <= 160 else visible[:159] + "…"))


def compare(ticket, folder, approved):
    require(ticket.get("pending_body"), "No pending publication")
    issue = api(f"issues/{ticket['issue']}")
    pr = current_pr(ticket, before_push=True)
    files = Path(tempfile.mkdtemp(prefix="publication-", dir=folder))
    head = ticket.get("pending_head")
    base = ticket.get("pending_base")
    print(f"Proposal for {head or 'unknown'} against {base or 'unknown'}")
    stale = (
        not approved
        or head != ticket["head"]
        or base != ticket["base"]
        or head != ticket.get("verified")
    )
    if stale:
        print(
            "Proposal is stale. Refresh reviews, verification and evidence before editing."
        )
    comparison(
        files,
        "Issue",
        ticket["issue"],
        ticket["original_issue"],
        ticket["pending_issue"],
        issue["body"] or "",
    )
    comparison(
        files,
        "PR",
        pr["number"] if pr else "new",
        ticket.get("original_pr"),
        ticket["pending_body"],
        (pr["body"] or "") if pr else None,
    )
    print(f"Files: {files}")
    if not stale:
        print(
            "Preserve live edits during manual resolution. Repeat publish with current evidence."
        )


def pr_conflict(reason="PR changed"):
    raise ValueError(
        f"{reason}. Use compare ISSUE (or show) "
        "with GitHub for manual resolution, then repeat publish"
    )


def publish(ticket, report, save, *, body_guards=None):
    # Only an authorized atomic compare-and-swap adapter may replace a body.
    # Neither GitHub resource provides that guarantee. Default to manual edits.
    guards = body_guards or {}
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
    pending = ticket.get("pending_body")
    changed = False
    if pr:
        ticket.update(pr=pr["number"], published_head=pr["head"]["sha"])
        changed = not pr["body"] or pr["body"] not in (body, old, pending)
        if not changed:
            old = ticket["publication_body"] = pr["body"]
        elif not old:
            # A lost create response leaves only the submitted proposal.
            old = ticket.get("original_pr") or pending
            ticket["original_pr"] = old
    if pending != body or "original_issue" not in ticket:
        ticket.update(original_issue=original, pending_issue=updated, original_pr=old)
    ticket.update(
        before_push=remote,
        pending_head=head,
        pending_base=ticket["base"],
        pending_body=body,
        expected_marks=[marks, checklist(updated, criteria)[0]],
    )
    save()
    if changed:
        pr_conflict()
    if remote != head:
        git("push", "origin", f"{head}:refs/heads/{branch}", cwd=ticket["worktree"])
    integrated(ticket, published=True)
    # Reuse an exact match only when nothing was pushed. Recheck after
    # checklist confirmation even on this path.
    if remote != head or not pr or pr["head"]["sha"] != head or pr["body"] != body:
        pr = current_pr(ticket)
    if not pr:
        write(
            "POST", "pulls", head=branch, base="main", title=ticket["title"], body=body
        )
    if not pr or pr["body"] != body:
        pr = current_pr(ticket)
    require(pr, "Confirm PR publication")
    if pr["body"] != body and pr["body"] == old and old and "pulls" in guards:
        guards["pulls"](f"pulls/{pr['number']}", old, body)
        pr = current_pr(ticket)
    if pr["body"] != body:
        pr_conflict("PR update pending" if pr["body"] == old else "PR changed")
    ticket.update(pr=pr["number"], published_head=head, publication_body=body)
    save()
    marks, updated, live = issue_state(ticket, criteria)
    if live != updated and live == ticket["original_issue"] and "issues" in guards:
        guards["issues"](f"issues/{ticket['issue']}", live, updated)
        marks, updated, live = issue_state(ticket, criteria)
    if live != updated:
        latest = api(f"issues/{ticket['issue']}")["body"]
        reason = (
            "Issue changed"
            if latest != ticket["original_issue"]
            else "Checklist pending"
        )
        raise ValueError(
            f"{reason}. Use compare ISSUE (or show) "
            "with GitHub for manual resolution, then repeat publish"
        )
    if current_pr(ticket)["body"] != body:
        pr_conflict()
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
