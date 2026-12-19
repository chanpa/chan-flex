"""Small coordinator handoffs derived from checkpoints, never approval records."""

import json
import os
import re
from tempfile import NamedTemporaryFile

from batch_live import require


def commands(parsers):
    for action in ("reports", "summary", "diagnose"):
        command = parsers.add_parser(action)
        command.add_argument("issue", type=int)
    command = parsers.add_parser("phase")
    command.add_argument("issue", type=int)
    command.add_argument("--next-parent", type=int)
    command.add_argument("--next-issue", required=True, type=int)
    command.add_argument("--note", default="")


def checkpoint(path):
    batch = json.loads(path.read_text())
    require(batch["version"] == 1, "Unknown checkpoint version")
    return batch["tickets"]


def phase(args, path, tickets, ticket):
    require(ticket["stage"] == "merged", "Reconcile the completed phase first")
    require(
        all(t["stage"] == "merged" for t in tickets[: tickets.index(ticket)]),
        "Earlier tickets remain unfinished",
    )
    parent = args.next_parent if args.next_parent is not None else args.parent
    target = path.with_name(f"{parent}.json")
    following = tickets if target == path else checkpoint(target)
    pending = next((t for t in following if t["stage"] != "merged"), None)
    require(pending and pending["issue"] == args.next_issue, "Check next ticket order")
    require(len(args.note) <= 500, "Keep phase notes within 500 characters")
    snapshot = {
        "completed": dict(
            parent=args.parent,
            issue=args.issue,
            merge=ticket["merge"],
            checkpoint=str(path),
        ),
        "next": dict(parent=parent, issue=args.next_issue, checkpoint=str(target)),
        "note": args.note,
        "resume": (
            "Read AGENTS.md and the implement-batch skill. Confirm current user instructions, "
            "phase order and permissions. Run status for both checkpoints, fetch and reconcile "
            "stale observations before continuing. This file grants no permissions."
        ),
    }
    # Keep prior handoffs, including a previous stop point for the same phase.
    with NamedTemporaryFile(
        mode="w",
        dir=path.parent,
        prefix=f"phase-{args.parent}-{args.issue}-",
        suffix=".json",
        delete=False,
    ) as report:
        json.dump(snapshot, report, indent=2)
    print(report.name)


def reports(path, ticket):
    require(
        ticket["stage"] in {"review", "verifying", "merged"},
        "Record the integrated review revision first",
    )
    base, head = ticket.get("base"), ticket.get("head")
    require(
        all(re.fullmatch("[0-9a-f]{40}", sha or "") for sha in (base, head)),
        "Missing reviewed revision",
    )
    folder = path.parent / "reports" / path.stem / str(ticket["issue"]) / base / head
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = folder.lstat()
    require(
        folder.resolve() == folder
        and info.st_uid == os.getuid()
        and not info.st_mode & 0o077,
        "Expected a private owner-only report directory",
    )
    return folder


def summary(folder, ticket):
    from batch_publish import description

    evidence = json.loads((folder / "evidence.json").read_text())
    description(ticket, evidence)
    results = []
    for axis in ("standards", "spec"):
        with (folder / f"{axis}.md").open() as report:
            decision = report.readline(16).removesuffix("\n")
            require(
                report.readline(84).removesuffix("\n")
                == f"{ticket['base']} {ticket['head']}",
                f"{axis} revision mismatch",
            )
        require(decision in {"pass", "blocked"}, f"Invalid {axis} report verdict")
        results.append(f"{axis}={decision}")
    gaps = sum(value is None for value in evidence["criteria"].values())
    print(f"#{ticket['issue']} base={ticket['base']} head={ticket['head']}")
    print("Worker reports", *results, f"gaps={gaps}", folder)


def run(args, path):
    tickets = checkpoint(path)
    ticket = next((t for t in tickets if t["issue"] == args.issue), None)
    require(ticket, "Unknown ticket")
    if args.action == "phase":
        return phase(args, path, tickets, ticket)
    if args.action == "diagnose":
        require(
            ticket["stage"] == "verifying" and ticket.get("run") and ticket.get("pr"),
            "Reconcile the CI run first",
        )
        run_id = ticket["run"]
        print(f"""Fresh read-only CI diagnosis for #{args.issue}, PR #{ticket["pr"]}, head {ticket["head"]}.
Confirm gh run view {run_id} matches the PR, head and failed job before inspecting
gh run view {run_id} --log-failed. Report unavailable or stale observations.
Save a redacted diagnosis and focused reproduction steps in {reports(path, ticket) / f"ci-{run_id}.md"}.
Return at most three lines with the failing job, cause or uncertainty and report path.
No logs in chat, edits to the checkout, checkpoint updates or remote writes.""")
        return
    folder = reports(path, ticket)
    if args.action == "summary":
        summary(folder, ticket)
    else:
        print(folder)
