"""Read shared Implementation order tables without advancing either checkpoint."""

import re

import batch_live as live
from batch_live import require


def plan(body):
    sections = re.split(
        r"(?im)^#{2,3} Implementation order[ \t]*$", (body or "").replace("\r", "")
    )
    header = "| Phase | Issues in order | Focus |"
    if len(sections) == 1:
        require(header not in sections[0], "Check Implementation order heading")
        return None
    require(len(sections) == 2, "Duplicate Implementation order sections")
    section = re.split(r"(?m)^##? ", sections[1])[0]
    intro, _, table = section.partition(header)
    if not table:
        require(
            header not in body and "Phase" not in section,
            "Unsupported Implementation order table",
        )
        return None
    start = re.search(r"Start with #(\d+)\.", intro)
    parents = tuple(map(int, re.findall(r"#(\d+)", intro.split("across", 1)[-1])))
    require(
        len(set(parents)) == len(parents) == 2,
        "Check linked parents in Implementation order",
    )
    phases = {}
    for index, row in enumerate(table.strip().splitlines()[1:], 1):
        if not row.startswith("|"):
            break
        fields = row.split("|")
        require(
            len(fields) == 5 and fields[1].strip() == str(index), f"Check phase {index}"
        )
        for token in fields[2].split("→"):
            require(re.fullmatch(r"\s*#\d+\s*", token), f"Check phase {index}: {token}")
            number = int(token.strip()[1:])
            require(number not in phases, f"Repeated #{number} in phase {index}")
            phases[number] = index
    require(
        phases and start and int(start[1]) == next(iter(phases)),
        "Check first phase against starting instructions",
    )
    return parents, list(phases.items())


def check_order(order, pending):
    if order:
        require(
            order == pending[: len(order)],
            f"Check current instructions {order} against pending order {pending}",
        )
        print("Current instructions agree with the pending order")


def select(parent, batch, read, order, worker, history, load):
    source = plan(read(f"issues/{parent}").get("body"))
    if source is None:
        print(f"Using explicit checkpoint order for #{parent}")
        check_order(
            order, [t["issue"] for t in batch["tickets"] if t["stage"] != "merged"]
        )
        return parent, batch, None
    parents, phases = source
    require(parent in parents, f"Implementation order omits parent #{parent}")
    print("Implementation order from", " and ".join(f"#{p}" for p in parents))
    owners, children, checkpoints, tickets = {}, {}, {}, {}
    for owner in parents:
        if owner != parent:
            require(
                plan(read(f"issues/{owner}").get("body")) == source,
                f"Conflicting Implementation order in #{parent} and #{owner}",
            )
        for child in live.pages(f"issues/{owner}/sub_issues"):
            number = child["number"]
            require(number not in owners, f"Conflicting parents for #{number}")
            owners[number] = owner
            children[number] = child
        checkpoint = batch["tickets"] if owner == parent else load(owner)["tickets"]
        expected = [n for n, _ in phases if owners.get(n) == owner]
        recorded = [t["issue"] for t in checkpoint]
        require(
            recorded == expected,
            f"Check #{owner} checkpoint order {recorded} against plan {expected}",
        )
        checkpoints[owner] = dict(tickets=checkpoint, overlap=False)
        tickets.update({t["issue"]: t for t in checkpoint})
    difference = set(owners) ^ set(dict(phases))
    require(
        not difference,
        f"Check native children against Implementation order: {sorted(difference)}",
    )
    history = history()
    pending = []
    for number, _ in phases:
        ticket = tickets[number]
        child = children[number]
        if "state" not in child:
            child = read(f"issues/{number}")
        matches = live.landed(number, history)
        if ticket["stage"] == "merged":
            if pending:
                raise ValueError(f"#{number} merged before #{pending[0]}")
            require(
                child["state"] == "closed"
                and len(matches) == 1
                and matches[0]["merge_commit_sha"] == ticket["merge"],
                f"Check stale checkpoint for #{number} against issue and merge on main",
            )
        else:
            require(
                child["state"] == "open" and not matches,
                f"Reconcile stale checkpoint for #{number} with live closure and merges",
            )
            require(
                not pending or ticket["stage"] == "queued",
                f"Pause later worker #{number} and reconcile phase order",
            )
            pending.append(number)
    check_order(order, pending)
    if not pending:
        return parent, batch, set(owners)
    number = pending[0]
    owner = owners[number]
    print(f"Phase {dict(phases)[number]}, parent #{owner}, ticket #{number}")
    require(
        not worker or worker["issue"] == number,
        f"Hold handoff until #{number} finishes",
    )
    return owner, checkpoints[owner], set(owners)
