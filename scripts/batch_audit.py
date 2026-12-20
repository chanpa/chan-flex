"""Read-only parent review against merged PR descriptions and live checklists."""

import json
import re
from dataclasses import dataclass

import batch_live as live
from batch_live import acceptance_items, issue_lines, require
from batch_stories import known_stories


# Match missing execution against the check itself so a negative assertion
# about the behavior under test can still be reviewed.
MISSING_RESULT = re.compile(
    r"\b(?:unverified|unrun|todo|tbd|to be (?:done|run|verified|performed|completed|executed)"
    r"|(?:test_\w+|manual(?: (?:verification|check|test|review|validation))?)\W+"
    r"(?:(?:has|had|was|is|did|could|have)\s+)?"
    r"(?:not|never|\w+n['’]t)\s+(?:(?:yet|been|actually|even)\s+)*"
    r"(?:run|ran|executed?|perform(?:ed)?|test(?:ed)?|verified|checked|done|completed?|taken place|carried out)"
    r"|(?:still|was|is|remains|verification|check|test_\w+)\W+(?:pending|skipped|outstanding)"
    r"|(?:pending|skipped|outstanding)\W+(?:manual|test_\w+)"
    r"|(?:pending|skipped|outstanding)(?=\W*$))\b",
    re.I,
)


@dataclass
class Child:
    items: dict
    pr: dict | None
    gaps: list[str]


def inspect_child(number, prs):
    issue = live.api(f"issues/{number}")
    try:
        items = acceptance_items(issue_lines(issue["body"]))
        gaps = [
            f"unchecked: {text}" for text, (_, mark) in items.items() if mark == " "
        ]
    except ValueError as exc:
        items = {}
        gaps = [str(exc)]
    matches = live.landed(number, prs)
    pr = matches[0] if len(matches) == 1 else None
    if issue["state"] != "closed" or not pr:
        gaps.append("unresolved issue or merge on main")
    if pr and not live.main_verified(pr["merge_commit_sha"]):
        gaps.append("missing main verification")
    print(f"#{number}", ", ".join(gaps) or "verified")
    return Child(items, pr, gaps)


def observation(child, text, known):
    require(not child.gaps, ", ".join(child.gaps))
    body = child.pr["body"].replace("\r\n", "\n")
    before, _, after = body.partition("\nReviewed ")
    head = child.pr["head"]["sha"]
    review = re.match(r"([a-f0-9]{40}) against ([a-f0-9]{40})\n", after)
    require(
        review
        and review[1] == head
        and "\nReviewed " not in after
        and live.ancestor(review[2], head),
        "missing, ambiguous or superseded review",
    )
    prefix = f"- {text} — "
    results = [
        line[len(prefix) :] for line in after.splitlines() if line.startswith(prefix)
    ]
    require(len(results) == 1, "missing or ambiguous assertion")
    result = results[0]
    require(
        re.fullmatch(r"(?:test_\w+|Manual)\s+\S+\s+\S+.*", result)
        and not MISSING_RESULT.search(result),
        "missing assertion or manual observation. Start with test_NAME or Manual and record the outcome",
    )
    stories = [
        line.split(" — ", 1)[0].removeprefix("- ")
        for line in before.partition("## User story validation")[2].splitlines()
        if re.fullmatch(r"- [A-Z]+-\d+(?:, [A-Z]+-\d+)* — " + re.escape(result), line)
    ]
    require(len(stories) == 1, "missing or ambiguous story observation")
    require(set(stories[0].split(", ")) <= known, f"unknown story in {stories[0]}")
    return f"reviewed {head} {stories[0]} — {result}"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate mapping for {key}")
        result[key] = value
    return result


def describe(source, parent, families, children, prs, known):
    label = "Source"
    try:
        require(isinstance(source, dict), "Expected issue and criterion")
        owner = source.get("parent", parent)
        number = source.get("issue")
        criterion = source.get("criterion")
        require(
            type(owner) is int and type(number) is int and isinstance(criterion, str),
            "Expected numeric parent and issue and criterion text",
        )
        label = (f"cross-parent #{owner} " if owner != parent else "") + f"#{number}"
        if owner not in families:
            families[owner] = live.children(owner)
        require(number in families[owner], f"not a child of #{owner}")
        if number not in children:
            children[number] = inspect_child(number, prs)
        child = children[number]
        if child.pr:
            label += f" PR #{child.pr['number']}"
        require(criterion in child.items, "missing or changed criterion")
        return f"{label} {observation(child, criterion, known)}"
    except ValueError as exc:
        raise ValueError(f"{label}: {exc}") from exc


def audit(parent, path):
    mapping = (
        json.loads(path.read_text(), object_pairs_hook=unique_keys) if path else {}
    )
    require(isinstance(mapping, dict), "Expected parent criteria mapping")
    live.fetch()
    prs = live.pulls()
    body = live.api(f"issues/{parent}").get("body") or ""
    scope = [i["number"] for i in live.pages(f"issues/{parent}/sub_issues")]
    require(scope, "No children found")
    known = known_stories()
    families = {parent: scope}
    children = {number: inspect_child(number, prs) for number in scope}
    failed = any(child.gaps for child in children.values())
    for text in acceptance_items(issue_lines(body)):
        if text in mapping:
            sources = mapping.pop(text)
        else:
            matches = [number for number in scope if text in children[number].items]
            sources = (
                [dict(issue=matches[0], criterion=text)] if len(matches) == 1 else []
            )
        details = []
        gaps = []
        if not isinstance(sources, list) or not sources:
            gaps.append("missing or ambiguous child mapping. Supply --mapping")
            sources = []
        for source in sources:
            try:
                details.append(describe(source, parent, families, children, prs, known))
            except ValueError as exc:
                gaps.append(str(exc))
        print("OPEN:" if gaps else "REVIEW:", text)
        for detail in details:
            print("  ", detail)
        for gap in gaps:
            print("  Gap:", gap)
        failed |= bool(gaps)
    for stale in mapping:
        print("Gap: obsolete parent criterion:", stale)
    require(not failed and not mapping, "Audit gaps remain")
