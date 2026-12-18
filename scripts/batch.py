"""Keep a local checkpoint for one ordered GitHub issue batch."""

import argparse
import fcntl
import json
import re
import subprocess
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


def update(batch, issue, stage, fields):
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
    prior = [t for t in tickets[:index] if t["stage"] != "merged"]
    if old["stage"] == "queued" and stage == "implementing" and prior:
        if not batch["overlap"] or [t["stage"] for t in prior] != ["verifying"]:
            raise ValueError("Wait for earlier tickets")
    if prior and stage in {"verifying", "merged"}:
        raise ValueError("Wait for prior merges before publishing")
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
    changed = any(old.get(k) != ticket.get(k) for k in ("base", "head"))
    if changed and stage in {"verifying", "merged"}:
        raise ValueError("Review the updated tree first")
    if changed or stage == "implementing":
        for key in ("standards", "spec", "run", "verified"):
            ticket.pop(key, None)
    if stage in {"verifying", "merged"} and not (
        ticket.get("pr")
        and ticket.get("run")
        and ticket.get("standards") == ticket.get("spec") == "pass"
    ):
        raise ValueError("Require both reviews, PR and CI run")
    if stage == "merged" and not re.fullmatch("[a-f0-9]{40}", ticket.get("merge", "")):
        raise ValueError("Record merge SHA verified on main")
    ticket["history"] = [*old["history"], {**fields, "stage": stage}]
    tickets[index] = ticket


def save(path, batch):
    with NamedTemporaryFile("w", dir=path.parent, delete=False) as tmp:
        json.dump(batch, tmp, indent=2)
        tmp.write("\n")
    Path(tmp.name).replace(path)


def main():
    import batch_live as live

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=int)
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("init")
    init.add_argument("order", type=int, nargs="+")
    init.add_argument("--overlap", action="store_true")
    init.add_argument("--github", action="store_true")
    commands.add_parser("show")
    commands.add_parser("audit")
    for command in ("verify", "reconcile", "eligible", "cleanup"):
        commands.add_parser(command).add_argument("issue", type=int)
    prepare = commands.add_parser("prepare")
    prepare.add_argument("issue", type=int)
    prepare.add_argument("kind")
    prepare.add_argument("path", type=Path)
    record = commands.add_parser("record")
    record.add_argument("issue", type=int)
    record.add_argument("stage", choices=STAGES)
    record.add_argument("--depends", nargs="*", type=int)
    for name in ("branch", "worktree", "base", "head", "merge", "note"):
        record.add_argument("--" + name)
    for name in ("pr", "run"):
        record.add_argument("--" + name, type=int)
    for name in ("standards", "spec"):
        record.add_argument("--" + name, choices=["pass", "blocked"])
    args = parser.parse_args()
    common = subprocess.check_output(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], text=True
    ).strip()
    folder = Path(common) / "batches"
    folder.mkdir(exist_ok=True)
    path = folder / f"{args.parent}.json"
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            if args.action == "audit":
                live.audit(args.parent)
                return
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
                if args.action in (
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
                    if args.action == "eligible":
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
                        if ticket.pop("verified", None):
                            save(path, batch)
                        live.verify(ticket)
                    else:
                        live.prepare(
                            args.parent, batch, ticket, args.kind, args.path, update
                        )
                if args.action == "record":
                    fields = {
                        k: v
                        for k, v in vars(args).items()
                        if v is not None
                        and k not in {"parent", "action", "issue", "stage"}
                    }
                    update(batch, args.issue, args.stage, fields)
        except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as err:
            parser.error(str(err))
        if args.action != "show":
            save(path, batch)
        print(json.dumps(batch, indent=2))


if __name__ == "__main__":
    main()
