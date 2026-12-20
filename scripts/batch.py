"""Keep a local checkpoint for one ordered GitHub issue batch."""

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

STAGES = {
    "queued": {"implementing"},
    "implementing": {"review"},
    "review": {"implementing", "verifying"},
    "verifying": {"implementing", "merged"},
    "merged": set(),
}


def initialize(order, overlap):
    if not order or len(order) != len(set(order)) or min(order) < 1:
        raise ValueError("Supply unique, positive ticket numbers in order")
    return {
        "version": 1,
        "overlap": overlap,
        "tickets": [
            {"issue": number, "stage": "queued", "history": []} for number in order
        ],
    }


REVIEWS = {"standards", "spec"}


def approved(ticket):
    revision = (ticket.get("base"), ticket.get("head"))
    if not all(re.fullmatch("[a-f0-9]{40}", sha or "") for sha in revision):
        return False
    if any(ticket.get(key) != "pass" for key in REVIEWS):
        return False
    seen = set()
    for event in reversed(ticket["history"]):
        if (
            event["stage"] == "implementing"
            or (event.get("base", revision[0]), event.get("head", revision[1]))
            != revision
        ):
            break
        decisions = REVIEWS.intersection(event)
        if not decisions:
            continue
        if (
            event["stage"] != "review"
            or len(decisions) != 1
            or (event.get("base"), event.get("head")) != revision
            or any(event[key] != "pass" for key in decisions)
        ):
            break
        seen.update(decisions)
        if seen == REVIEWS:
            return True
    return False


def check_order(batch, ticket, stage, allow_overlap=False):
    tickets = batch["tickets"]
    prior = [t for t in tickets[: tickets.index(ticket)] if t["stage"] != "merged"]
    if not prior or stage == "queued":
        return
    if stage in {"verifying", "merged"}:
        raise ValueError("Wait for prior merges before publishing")
    if not (
        allow_overlap
        and batch["overlap"]
        and len(prior) == 1
        and prior[0]["stage"] == "verifying"
        and approved(prior[0])
        and prior[0].get("pr")
        and prior[0].get("run")
    ):
        raise ValueError(
            "Wait for earlier tickets or confirm authorized overlap during verification"
        )

    return prior[0]


def update(batch, issue, stage, fields, *, allow_overlap=False):
    tickets = batch["tickets"]
    index = next((i for i, t in enumerate(tickets) if t["issue"] == issue), None)
    if index is None:
        raise ValueError("Unknown ticket")
    old = tickets[index]
    if (
        stage != old["stage"]
        and stage not in STAGES[old["stage"]]
        or old["stage"] == "merged"
    ):
        raise ValueError("Invalid stage transition")
    preceding = check_order(batch, old, stage, allow_overlap)
    if (preceding or stage == "queued") and {
        "pr",
        "run",
        "merge",
    }.intersection(fields):
        raise ValueError("Wait for prior merges before publishing")
    if (
        old.get("blockers")
        and "blockers" not in fields
        and (stage != "queued" or "depends" in fields)
    ):
        raise ValueError("Refresh blockers with prepare before recording work")
    if "depends" in fields and any(
        t["issue"] in old.get("depends", [])
        and t["stage"] != "merged"
        and t["issue"] not in fields["depends"]
        for t in tickets
    ):
        raise ValueError("Cannot drop an unmerged dependency")
    ticket = {**old, **fields, "stage": stage}
    if stage != "queued":
        if "depends" not in ticket:
            raise ValueError("Record dependencies, including an explicit empty list")
        if any(
            t["issue"] in ticket["depends"] and t["stage"] != "merged" for t in tickets
        ):
            raise ValueError("Unmerged dependency")
        if (
            not ticket.get("branch")
            or not Path(ticket.get("worktree", "")).is_absolute()
        ):
            raise ValueError("Record branch and absolute worktree")
        for key in ["base", "head"]:
            if not re.fullmatch("[a-f0-9]{40}", ticket.get(key, "")):
                raise ValueError(f"Record full {key} SHA")
    decisions = REVIEWS.intersection(fields)
    if decisions and (stage != "review" or len(decisions) != 1):
        raise ValueError("Record one decision at a time in review")
    changed = any(old.get(k) != ticket.get(k) for k in ("base", "head"))
    if changed and (decisions or stage in {"verifying", "merged"}):
        raise ValueError("Review the updated tree first")
    if (
        changed
        or stage == "implementing"
        or any(fields[k] == "blocked" for k in decisions)
    ):
        supersede(ticket)
        for key in ("standards", "spec", "run", "verified", "verification_attempt"):
            ticket.pop(key, None)
    if stage in {"verifying", "merged"} and not (
        ticket.get("pr") and ticket.get("run") and approved(old)
    ):
        raise ValueError("Require both reviews, PR and CI run")
    if stage == "merged" and not re.fullmatch("[a-f0-9]{40}", ticket.get("merge", "")):
        raise ValueError("Record merge SHA verified on main")
    if decisions:
        fields = dict(fields, base=ticket["base"], head=ticket["head"])
    ticket["history"] = [*old["history"], {**fields, "stage": stage}]
    tickets[index] = ticket
    return preceding


def invalidate_legacy_verification(ticket):
    # Older checkpoints kept local verification after a blocking review.
    if "verified" not in ticket:
        return
    for event in reversed(ticket["history"]):
        if any(event.get(key) == "blocked" for key in REVIEWS):
            break
        if event.get("verified") == ticket["verified"]:
            return
    ticket.pop("verified")


def save(path, batch):
    with NamedTemporaryFile("w", dir=path.parent, delete=False) as tmp:
        json.dump(batch, tmp, indent=2)
        tmp.write("\n")
    Path(tmp.name).replace(path)


def finish_attempt(ticket, outcome):
    ticket["attempts"][-1].update(outcome=outcome, ended=datetime.now(UTC).isoformat())


def supersede(ticket):
    attempts = ticket.get("attempts")
    if attempts and "outcome" not in attempts[-1]:
        finish_attempt(ticket, "superseded")


def private_log(name, flags):
    return os.open(name, flags, 0o600)


def verify(path, lock, batch, ticket, live):
    live.require(
        ticket["stage"] in ("review", "verifying"), "Record the review revision first"
    )
    supersede(ticket)
    attempt = uuid.uuid4().hex
    name = path.with_name(f"{path.stem}-{ticket['issue']}-{attempt}.log")
    ticket.pop("verified", None)
    ticket["verification_attempt"] = attempt
    ticket.setdefault("attempts", []).append(
        dict(
            id=attempt,
            log=str(name),
            base=ticket["base"],
            head=ticket["head"],
            started=datetime.now(UTC).isoformat(),
        )
    )
    expired = ticket["attempts"][:-5]
    ticket["attempts"] = ticket["attempts"][-5:]
    # Keep each log referenced across interruption. Remove expired files
    # before dropping their paths and checkpoint the new path before creation.
    for entry in expired:
        old = Path(entry["log"])
        if old.parent == path.parent and old.match(
            f"{path.stem}-{ticket['issue']}-*.log"
        ):
            old.unlink(missing_ok=True)
    save(path, batch)
    with open(name, "x+b", opener=private_log) as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        fcntl.flock(lock, fcntl.LOCK_UN)

        def reload_ticket():
            latest = json.loads(path.read_text())
            updated = next(
                t for t in latest["tickets"] if t["issue"] == ticket["issue"]
            )
            return latest, updated

        def current():
            latest, updated = reload_ticket()
            live.require(
                updated.get("verification_attempt") == attempt
                and all(
                    updated.get(k) == ticket[k]
                    for k in ("branch", "worktree", "base", "head", "stage")
                ),
                f"Review superseded. Check base {updated['base']} and head {updated['head']} before verifying again",
            )
            return latest, updated

        from verification import append_log

        try:
            with live.verify(ticket, current, log):
                fcntl.flock(lock, fcntl.LOCK_EX)
                latest, updated = current()
                check_order(latest, updated, "verifying")
                head = live.integrated(updated, log=log)
                updated["verified"] = head
                updated["history"].append(dict(stage=updated["stage"], verified=head))
        except BaseException as exc:
            fcntl.flock(lock, fcntl.LOCK_EX)
            latest, updated = reload_ticket()
            if updated.get("verification_attempt") == attempt:
                cancelled = isinstance(exc, (ValueError, KeyboardInterrupt, SystemExit))
                finish_attempt(updated, "cancelled" if cancelled else "failed")
                save(path, latest)
            append_log(log, f"\n{exc}\n".encode())
            if live.diagnostics:
                from verification import forward

                forward(f"Verification log: {name}\n".encode())
            raise
        finish_attempt(updated, "passed")
        return latest


def compact_result(args, batch):
    import batch_inspect

    active = [t for t in batch["tickets"] if t["stage"] != "merged"]
    if args.action in {"init", "overlap"}:
        outcome = "initialized" if args.action == "init" else f"overlap {args.mode}d"
        step = f"status for #{active[0]['issue']}" if active else "audit"
        return f"Batch #{args.parent} {outcome}. Next: {step}"
    ticket = next(t for t in batch["tickets"] if t["issue"] == args.issue)
    stage = ticket["stage"]
    result = f"#{args.issue} {args.action} succeeded ({stage})"
    if ticket.get("pr"):
        result += f" PR #{ticket['pr']}"
    if ticket.get("run"):
        result += f" CI {ticket['run']}"
    if not active:
        step = f"audit #{args.parent}"
    elif stage == "merged":
        step = f"check status for #{active[0]['issue']}"
    elif ticket != active[0]:
        step = f"check status and overlap permission for work alongside #{active[0]['issue']}"
    elif ticket.get("blockers"):
        step = "resolve recorded blockers and repeat prepare"
    elif stage == "queued":
        step = "check blockers and prepare"
    elif stage == "implementing":
        step = "record integrated head for review"
    elif not approved(ticket):
        step = "resolve review blockers and complete Standards and Spec reviews"
    elif ticket.get("verified") != ticket["head"]:
        step = "check status before running verify"
    elif ticket.get("pending_body"):
        step = "run compare and reconcile pending edits before resuming publish"
    elif batch_inspect.missing_evidence(ticket):
        step = "fill evidence gaps and repeat publish"
    elif stage == "verifying":
        step = "monitor CI and run eligible before any authorized merge"
    elif batch_inspect.awaiting_reconciliation(ticket):
        step = "reconcile PR and CI run"
    else:
        step = "publish with current evidence"
    return f"{result}. Next: {step}"


def main(*, body_guards=None):
    sys.dont_write_bytecode = True
    import batch_live as live
    import batch_context

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=int)
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("init")
    init.add_argument("order", type=int, nargs="+")
    init.add_argument("--overlap", action="store_true")
    init.add_argument("--github", action="store_true")
    overlap = commands.add_parser("overlap")
    overlap.add_argument("mode", choices=["enable", "disable"])
    overlap.add_argument("--note")
    commands.add_parser("show")
    status = commands.add_parser("status")
    handoff = commands.add_parser("handoff")
    handoff.add_argument("issue", type=int)
    handoff.add_argument(
        "--shared", default="Confirm shared files with coordinator before editing"
    )
    handoff.add_argument("--stories", nargs="+")
    for view in (status, handoff):
        view.add_argument(
            "--order",
            type=int,
            nargs="+",
            help="Compare current instructions with the pending order",
        )
    commands.add_parser("audit").add_argument(
        "--mapping",
        type=Path,
        help="JSON file linking parent criteria to child evidence",
    )
    for command in ("verify", "reconcile", "eligible", "cleanup", "compare"):
        commands.add_parser(command).add_argument("issue", type=int)
    merge = commands.add_parser("merge")
    merge.add_argument("issue", type=int)
    merge.add_argument("--authorize-merge", action="store_true", required=True)
    merge.add_argument("--head", required=True)
    publish = commands.add_parser("publish")
    publish.add_argument("issue", type=int)
    publish.add_argument("--evidence", required=True, type=Path)
    prepare = commands.add_parser("prepare")
    prepare.add_argument("issue", type=int)
    prepare.add_argument("kind")
    prepare.add_argument("path", type=Path)
    record = commands.add_parser("record")
    for command in (prepare, record):
        command.add_argument("--allow-overlap", action="store_true")
    record.add_argument("issue", type=int)
    record.add_argument("stage", choices=STAGES)
    record.add_argument("--depends", nargs="*", type=int)
    for name in ("branch", "worktree", "base", "head", "merge", "note"):
        record.add_argument("--" + name)
    for name in ("pr", "run"):
        record.add_argument("--" + name, type=int)
    for name in ("standards", "spec"):
        record.add_argument("--" + name, choices=["pass", "blocked"], action="append")
    for action, command_parser in commands.choices.items():
        if action not in {"show", "status", "handoff", "audit", "eligible", "compare"}:
            command_parser.add_argument(
                "--compact",
                action="store_true",
                help="Summarize the saved change and next step instead of printing JSON",
            )
    batch_context.commands(commands)
    args = parser.parse_args()
    if args.action == "record":
        for name in REVIEWS:
            decisions = getattr(args, name)
            if decisions:
                if len(decisions) != 1:
                    parser.error("Record one decision at a time in review")
                setattr(args, name, decisions[0])
    common = subprocess.check_output(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], text=True
    ).strip()
    folder = Path(common) / "batches"
    if getattr(args, "compact", False):
        import verification

        verification.quiet = True
        live.diagnostics = folder
    path = folder / f"{args.parent}.json"
    if args.action == "audit":
        import batch_audit

        try:
            batch_audit.audit(args.parent, args.mapping)
        except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as err:
            parser.error(str(err))
        return
    if args.action in {"reports", "summary", "diagnose", "phase"}:
        try:
            batch_context.run(args, path)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            parser.error(str(exc))
        return
    if args.action in {"status", "handoff"}:
        import batch_inspect

        def checkpoint(parent):
            batch = json.loads((folder / f"{parent}.json").read_text())
            live.require(batch["version"] == 1, "Unknown checkpoint version")
            for ticket in batch["tickets"]:
                invalidate_legacy_verification(ticket)
                if ticket["stage"] in {"review", "verifying"} and not approved(ticket):
                    ticket["reviews_stale"] = True
            return batch

        try:
            batch = checkpoint(args.parent)
            if args.action == "handoff":
                batch_inspect.handoff(args, batch, checkpoint)
            else:
                batch_inspect.status(args.parent, batch, checkpoint, order=args.order)
        except (ValueError, KeyError, OSError) as exc:
            parser.error(str(exc))
        return
    folder.mkdir(exist_ok=True)
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            if args.action == "init":
                if path.exists():
                    parser.error("Already initialized. Use show to resume")
                batch = initialize(args.order, args.overlap)
                if args.github:
                    live.discover(args.parent, batch)
            else:
                batch = json.loads(path.read_text())
                if batch["version"] != 1:
                    parser.error("Unknown checkpoint version")
                for ticket in batch["tickets"]:
                    invalidate_legacy_verification(ticket)
                if args.action == "overlap":
                    batch["overlap"] = args.mode == "enable"
                    batch.setdefault("overlap_history", []).append(
                        dict(overlap=batch["overlap"], note=args.note)
                    )
                if args.action in (
                    "merge",
                    "compare",
                    "publish",
                    "prepare",
                    "verify",
                    "reconcile",
                    "eligible",
                    "cleanup",
                ):
                    ticket = next(
                        (t for t in batch["tickets"] if t["issue"] == args.issue), None
                    )
                    live.require(ticket, "Unknown ticket")
                    if args.action in {"verify", "eligible", "publish", "merge"}:
                        check_order(batch, ticket, "verifying")
                    if args.action == "compare":
                        import batch_publish

                        batch_publish.compare(ticket, folder, approved(ticket))
                        return
                    if args.action == "merge":
                        import batch_publish

                        live.require(approved(ticket), "Missing current reviews")
                        batch_publish.merge(ticket, args.head)
                        live.reconcile(args.parent, batch, ticket, update)
                    elif args.action == "publish":
                        import batch_publish

                        live.require(approved(ticket), "Missing current reviews")
                        batch_publish.publish(
                            ticket,
                            json.loads(args.evidence.read_text()),
                            lambda: save(path, batch),
                            body_guards=body_guards,
                        )
                    elif args.action == "eligible":
                        live.require(approved(ticket), "Missing current reviews")
                        live.eligible(ticket)
                        print(
                            f"#{args.issue} eligible at {ticket['head']}. Maintainer permission required"
                        )
                        return
                    elif args.action == "cleanup":
                        live.cleanup(ticket)
                    elif args.action == "reconcile":
                        live.reconcile(args.parent, batch, ticket, update)
                    elif args.action == "verify":
                        batch = verify(path, lock, batch, ticket, live)
                    else:
                        preceding = check_order(
                            batch, ticket, "implementing", args.allow_overlap
                        )
                        live.prepare(
                            args.parent,
                            batch,
                            ticket,
                            args.kind,
                            args.path,
                            update,
                            preceding,
                        )
                if args.action == "record":
                    fields = {
                        k: v
                        for k, v in vars(args).items()
                        if v is not None
                        and k
                        not in {
                            "parent",
                            "action",
                            "issue",
                            "stage",
                            "allow_overlap",
                            "compact",
                        }
                    }
                    preceding = update(
                        batch,
                        args.issue,
                        args.stage,
                        fields,
                        allow_overlap=args.allow_overlap,
                    )
                    if preceding and (
                        "open_prs" in batch
                        or preceding.get("published_head")
                        or preceding.get("owner")
                    ):
                        live.check_preceding(preceding, live.pulls())
        except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as err:
            if args.action == "verify":
                from verification import forward

                forward(f"{parser.prog}: error: {err}\n".encode())
                raise SystemExit(2) from err
            parser.error(str(err))
        if args.action != "show":
            save(path, batch)
        print(
            compact_result(args, batch)
            if getattr(args, "compact", False)
            else json.dumps(batch, indent=2)
        )


if __name__ == "__main__":
    main()
