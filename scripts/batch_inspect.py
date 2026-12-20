"""Read-only views of an atomic checkpoint and current remote observations."""

import fcntl
from functools import cache
import os
import subprocess

import batch_live as live
import batch_order
import batch_stories

OBSERVATION_ERRORS = (
    OSError,
    KeyError,
    ValueError,
    TypeError,
    subprocess.CalledProcessError,
)
ISSUES = f"https://github.com/{live.REPO}/issues/"


def dependencies(numbers):
    return ", ".join(ISSUES + str(d) for d in numbers) or "none"


def awaiting_reconciliation(ticket):
    return (
        ticket["stage"] == "review"
        and ticket.get("pr")
        and ticket.get("published_head") == ticket["head"]
        and live.current_publication(ticket)
    )


def missing_evidence(ticket):
    return live.current_publication(ticket) and not all(
        ticket.get("criteria", {}).values()
    )


def ci(ticket, prs, main, issue):
    _, run_id, run, details = live.evidence(
        ticket, prs, allow_pending=True, observed_main=main, issue=issue
    )
    if ticket["stage"] == "verifying":
        live.require(run_id == ticket["run"], "stale CI run")
    failures = live.failed_checks(details)
    for check in failures:
        print(
            check.get("name") or check.get("context"),
            check.get("conclusion") or check.get("state"),
        )
    outcome = "failed checks" if failures else run["conclusion"] or run["status"]
    print(f"CI {run_id} {outcome} (gh run view {run_id} --log-failed)")
    blockers = []
    if outcome in {"queued", "in_progress"}:
        print("Wait for verify and successful CI before checking eligibility")
    if outcome not in {"queued", "in_progress", "success"}:
        blockers.append("CI failed")
    if details["reviewDecision"] == "CHANGES_REQUESTED":
        blockers.append("changes requested")
    return blockers


def observe(ticket, prs, main, children, *, waiting, issue, history):
    number = ticket["issue"]
    live.require(number in children, "no longer a child")
    info = live.inspect_issue(number, issue=issue, history=history)
    blockers = info["blockers"]
    if info.get("stage"):
        blockers.append("already merged, reconcile")
    if ticket["stage"] != "queued":
        if set(info["depends"]) != set(ticket["depends"]):
            blockers.append(
                f"stale dependencies, live: {dependencies(info['depends'])}"
            )
        if main != ticket["base"]:
            blockers.append(f"stale base, main at {main}")
        if ticket["stage"] == "verifying" or awaiting_reconciliation(ticket):
            if waiting:
                live.checkout(ticket, published=True)
                return [*blockers, f"local verification {waiting}"]
            blockers.extend(ci(ticket, prs, main, issue))
            live.require(not ticket.get("reviews_stale"), "stale reviews")
            if missing_evidence(ticket):
                blockers.append("missing evidence for acceptance criteria")
            else:
                live.require_publication(ticket)
        else:
            live.checkout(ticket)
        if "blocked" in (ticket.get("standards"), ticket.get("spec")):
            blockers.append("review blocked")
    return blockers


def verification_status(ticket):
    current = ticket.get("verification_attempt")
    attempts = ticket.get("attempts")
    if attempts and attempts[-1]["id"] == current:
        return attempts[-1], attempt_outcome(attempts[-1])
    if ticket.get("verified") and ticket["verified"] == ticket["head"]:
        return {"id": current or "(unknown attempt)"}, "passed"
    if current:
        return {"id": current}, "uncertain"
    if attempts:
        return attempts[-1], "superseded"
    return None, None


def attempt_outcome(last):
    if "outcome" in last:
        return last["outcome"]
    try:
        with open(last["log"], "rb") as log:
            try:
                fcntl.flock(log, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                return "running"
    except OSError:
        pass
    return "uncertain"


def status(parent, batch, checkpoint, *, worker=None, read=live.api, order=None):
    os.environ["GIT_OPTIONAL_LOCKS"] = "0"
    unavailable = False
    history = cache(live.pulls)
    try:
        parent, batch, children = batch_order.select(
            parent, batch, read, order, worker, history, checkpoint
        )
    except OBSERVATION_ERRORS as exc:
        print(f"Observation unavailable: {exc}")
        unavailable = True
    tickets = [t for t in batch["tickets"] if t["stage"] != "merged"]
    if not tickets:
        print(
            "Next: Pause and reconcile before continuing"
            if unavailable
            else f"Next: audit #{parent}"
        )
        return
    first = tickets[0]
    focus = [t for t in tickets if t["stage"] != "queued"]
    later = focus[1] if len(focus) > 1 else None
    hold_later = later and (first["stage"] != "verifying" or not batch["overlap"])
    if hold_later and worker == first:
        focus.remove(later)
    queued = next((t for t in tickets if t["stage"] == "queued"), None)
    if queued and worker is None:
        focus.append(queued)
    waiting = None
    for ticket in focus:
        stage = ticket["stage"]
        role = {"queued": "Queued", "verifying": "Verifying"}.get(stage, "Worker")
        if hold_later and ticket == later:
            role = "Paused"
        print(f"{role} #{ticket['issue']} ({stage})", end=" ")
        if ticket.get("pr"):
            print(f"PR #{ticket['pr']}", end=" ")
        if ticket.get("run"):
            print(f"recorded run {ticket['run']}", end=" ")
        if ticket.get("blockers"):
            print("recorded blockers:", ", ".join(ticket["blockers"]))
        print(
            "recorded:",
            *(f"{key}={ticket.get(key, '-')}" for key in ("standards", "spec")),
        )
        attempt, outcome = verification_status(ticket)
        if outcome:
            print("Local verification", attempt["id"], outcome)
            if outcome == "superseded":
                print(
                    "Confirm earlier checks have stopped, then review and verify the current revision"
                )
            if outcome in {"failed", "cancelled"}:
                print(
                    "Inspect private log",
                    attempt["log"],
                    "and resolve blockers before you retry verify",
                )
            if ticket == first and outcome in {"running", "uncertain"}:
                waiting = outcome
    if unavailable:
        if later:
            print(
                f"Pause later worker #{later['issue']} until earlier work is resolved"
            )
        if waiting:
            print("Next: Pause and confirm checks have stopped before retrying verify")
        else:
            print("Next: Pause and reconcile before continuing")
        return
    queued_clear = False
    paused = False
    later_blocked = hold_later
    if hold_later and later in focus:
        print(f"Pause later worker #{later['issue']} until earlier work is resolved")
        focus.remove(later)
    try:
        if children is None:
            children = {i["number"] for i in live.pages(f"issues/{parent}/sub_issues")}
        prs = live.open_pulls()
        branches = [f"refs/heads/{t['branch']}" for t in focus if t.get("branch")]
        refs = live.git("ls-remote", "origin", "refs/heads/main", *branches)
        remote = {ref: sha for sha, ref in (line.split() for line in refs.splitlines())}
        main = remote["refs/heads/main"]
        for branch in branches:
            cached = live.git(
                "for-each-ref",
                "--format=%(objectname)",
                branch.replace("refs/heads/", "refs/remotes/origin/", 1),
            )
            if cached != remote.get(branch, ""):
                print(f"Blocker: stale remote tracking ref for {branch}")
                paused = True
        if main != live.git("rev-parse", "origin/main"):
            print("Blocker: stale origin/main")
            paused = True
        for pr in prs:
            if pr["state"] == "open" and pr["number"] != first.get("pr"):
                print(f"Blocker: check unrecorded open PR #{pr['number']}")
                paused = True
        for ticket in focus:
            try:
                blockers = observe(
                    ticket,
                    prs,
                    main,
                    children,
                    issue=read(f"issues/{ticket['issue']}"),
                    history=history,
                    waiting=waiting if ticket == first else None,
                )
            except ValueError as exc:
                blockers = [f"stale or unavailable: {exc}"]
            if ticket == queued:
                queued_clear = not blockers
            if blockers:
                print(f"Blockers #{ticket['issue']}:", ", ".join(blockers))
                if ticket == later:
                    later_blocked = True
                    print(
                        f"Pause later worker #{ticket['issue']} until its blockers clear"
                    )
                elif ticket == first:
                    paused = True
    except OBSERVATION_ERRORS as exc:
        print(f"Observation unavailable: {exc}")
        paused = True
    if paused and later and not hold_later:
        print(f"Pause later worker #{later['issue']} until earlier work is resolved")
    if waiting == "running":
        print(
            "Next: Pause while verification is running and confirm checks have stopped before retrying verify"
        )
    elif waiting:
        print("Next: Pause and confirm checks have stopped before retrying verify")
    elif first.get("pending_body"):
        ready = (
            first["stage"] in {"review", "verifying"}
            and not first.get("reviews_stale")
            and first.get("verified") == first["head"] == first.get("pending_head")
            and first.get("pending_base") == first["base"]
        )
        instruction = (
            "resume publish with the same evidence before reconciliation"
            if ready
            else "ensure current reviews and verification and publish with fresh evidence"
        )
        print(
            f"Next: Pause for coordinator to check drift and resolve blockers, then {instruction}"
        )
    elif (
        first["stage"] == "verifying" or awaiting_reconciliation(first)
    ) and missing_evidence(first):
        print(
            "Next: Pause for coordinator to resolve blockers, fill evidence gaps and repeat publish"
        )
    elif paused:
        print("Next: Pause and reconcile before continuing")
    elif first["stage"] == "verifying":
        if later and not later_blocked:
            print(
                f"Resume #{later['issue']} only after confirming overlap permission again"
            )
        if not later and batch["overlap"] and queued_clear:
            print(
                f"If CI is still running, prepare #{queued['issue']} with --allow-overlap "
                "only if independent and authorized. Hold shared edits until merge."
            )
        print("Next: monitor CI and run eligible before any authorized merge")
    elif first["stage"] == "implementing" and first.get("pr"):
        print(f"Next: repair #{first['issue']} and record the revised head for review")
    elif first["stage"] == "implementing":
        print(
            f"Next: continue implementation for #{first['issue']} and record the integrated head"
        )
    elif awaiting_reconciliation(first):
        print(f"Next: reconcile PR #{first['pr']} and its CI run")
    elif first["stage"] == "review":
        if first.get("reviews_stale"):
            print("Next: complete independent Standards and Spec reviews")
        elif first.get("verified") != first["head"]:
            print("Next: run verify on the reviewed head")
        else:
            print("Next: coordinator can publish with current evidence")
    else:
        print(f"Next: check manual blockers and repeat prepare for #{first['issue']}")


def handoff(args, batch, checkpoint):
    ticket = next((t for t in batch["tickets"] if t["issue"] == args.issue), None)
    live.require(
        ticket and ticket["stage"] in {"implementing", "review"},
        "Select a prepared worker",
    )
    read = cache(live.api)
    try:
        body = (
            " ".join(args.stories)
            if args.stories
            else read(f"issues/{args.issue}").get("body") or ""
        )
        stories = batch_stories.scope(body, explicit=bool(args.stories))
    except OBSERVATION_ERRORS as exc:
        print(
            f"Pause and confirm affected stories with --stories before delegation: {exc}"
        )
        stories = []
    status(args.parent, batch, checkpoint, worker=ticket, read=read, order=args.order)
    print(f"""Respect any pause above before starting a fresh session (fork_turns="none"). Read AGENTS.md and the tracker workflow.
Ticket {ISSUES}{args.issue}
Parent spec {ISSUES}{args.parent}
Affected stories in docs/product-spec.md: {", ".join(stories or ["unavailable, confirm before editing"])}
Recorded dependencies: {dependencies(ticket["depends"])}
Absolute worktree {ticket["worktree"]}
Integration branch {ticket["branch"]}
Recorded base against origin/main {ticket["base"]}
Recorded head {ticket["head"]} ({ticket["stage"]})
Shared edits: {args.shared}. Serialize overlapping files and pause for preceding repairs.
Recovery: {ticket.get("note", "No recorded note")}. Preserve edits. Confirm status, authorization,
blockers and checkout with the coordinator before starting or resuming.

Invoke $mattpocock-skills:implement-spec for #{args.issue} only. Its acceptance criteria and
linked story outcomes are the scoped spec. Treat #{args.issue} as the entire ticket graph.
Use parent and siblings for context only. Update affected stories first.
Delegate implementation and debugging to fresh subagents. Use $mattpocock-skills:tdd
in the implementer worktree and a merger subagent to integrate the commit into {ticket["branch"]}.
Run focused tests for the change. Include migration and privacy checks where applicable.
Use $mattpocock-skills:code-review on the integrated branch. Initially review against
the supplied base. For a bounded repair with both reports on the same base, use
the prior reviewed ancestor as the fixed point. Review the repair diff, original
findings and affected behavior on both axes. Otherwise repeat full reviews.
Record minor suggestions as follow-ups.
Notify the coordinator on integration with the full base and head. Once the coordinator
records review, use python3 scripts/batch.py {args.parent} reports {args.issue} for the private directory.
Save evidence.json per docs/testing.md and independent Standards and Spec reports
in standards.md and spec.md. Line one is pass or blocked. Line two is the full
base SHA, one space and the full head SHA. Write findings below.
Return only the two lines from python3 scripts/batch.py {args.parent} summary {args.issue}
and at most one short blocker or follow-up line. Keep raw logs out of chat.
Leave pushes, PR creation and updates, issue closure and merging to main to the coordinator.
If a required skill or fresh worker is unavailable, pause and report the blocker.""")
