"""Resolve story references in worker handoffs."""

import re

from story_coverage import DOCS, STORY

REFERENCE = re.compile(r"\b([A-Z][A-Z0-9_]*)-(\w+)\b(?:[ \t]*[-–][ \t]*([\w–-]*))?")


def expand(match):
    prefix, start, end = match.groups()
    if not start.isdecimal():
        return set()
    if end is None:
        return {match[0]}
    end = end.removeprefix(prefix + "-")
    if (
        not end.isdecimal()
        or len(end) != len(start)
        or len(start) > 6
        or not 0 <= int(end) - int(start) <= 1000
    ):
        return set()
    return {
        f"{prefix}-{number:0{len(start)}}" for number in range(int(start), int(end) + 1)
    }


def known_stories():
    return set(STORY.findall((DOCS / "product-spec.md").read_text()))


def scope(body, *, explicit=False):
    known = known_stories()
    prefixes = {story.split("-")[0] for story in known}
    stories, proposed = set(), set()
    invalid = False
    for match in REFERENCE.finditer(body):
        prefix, start, end = match.groups()
        # Ignore hyphenated prose unless it resembles a range in a known family.
        if (
            not explicit
            and not start.isdecimal()
            and (prefix not in prefixes or not end or not re.search(r"\d", end))
        ):
            continue
        ids = expand(match)
        if not ids:
            print("Invalid story range:", match[0])
            invalid = True
        stories.update(ids)
        if re.search(
            r"\b(new|proposed)( story)?\s+`?$", body[: match.start()], re.I
        ) or re.match(r"`?\s+\(?proposed\b", body[match.end() :], re.I):
            proposed.update(ids - known)
    if explicit and REFERENCE.sub("", body).strip(" ,"):
        print("Invalid --stories list:", body)
        invalid = True
    unknown = stories - known - proposed
    if proposed:
        print("Proposed stories requiring coverage:", ", ".join(sorted(proposed)))
    if unknown:
        print("Unknown stories:", ", ".join(sorted(unknown)))
    if invalid or unknown or not stories:
        print("Pause and confirm affected stories with --stories before delegation")
    return sorted(stories - unknown)
