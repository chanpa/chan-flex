#!/usr/bin/env python3
import sys
import json
import pathlib
from urllib.parse import parse_qs

db = json.loads(pathlib.Path(__file__).with_name("responses").read_text())
key = (
    sys.argv[2].removeprefix("repos/chanpa/chan-flex/")
    if sys.argv[1] == "api"
    else sys.argv[1]
)
prs = db["pulls?state=all&per_page=100"][0]
if "--method" in sys.argv:
    payload = json.load(sys.stdin)
    if "expected" in payload:
        target = db["issues/2"] if key == "issues/2" else prs[-1]
        if db.get("edit_at_write") == key:
            target["body"] += "\nContributor edit"
            del db["edit_at_write"]
            pathlib.Path(__file__).with_name("responses").write_text(json.dumps(db))
        if target["body"] != payload.pop("expected"):
            sys.exit("Body changed")
    if key == "pulls":
        import subprocess

        sha = subprocess.check_output(
            ["git", "rev-parse", "origin/" + payload["head"]], text=True
        ).strip()
        prs.append(
            dict(
                number=10,
                state="open",
                merged_at=None,
                head=dict(
                    sha=sha,
                    ref=payload["head"],
                    repo=dict(full_name="chanpa/chan-flex"),
                ),
                base=dict(ref=payload["base"]),
                title=payload["title"],
                body=payload["body"],
            )
        )
    elif key == "pulls/10":
        prs[-1].update(payload)
    elif key == "pulls/10/merge":
        import subprocess

        assert payload == dict(sha=prs[-1]["head"]["sha"], merge_method="merge")
        subprocess.run(
            ["git", "push", "origin", payload["sha"] + ":refs/heads/main"], check=True
        )
        prs[-1].update(
            state="closed", merged_at="today", merge_commit_sha=payload["sha"]
        )
        db["issues/2"]["state"] = "closed"
    elif key == "issues/2":
        assert len(prs) == 2
        db[key].update(payload)
    else:
        raise AssertionError(key)
    db.setdefault("writes", []).append(key)
    pathlib.Path(__file__).with_name("responses").write_text(json.dumps(db))
    sys.exit(int(db.get("drop") == key))
if key.startswith("pulls?") and key != "pulls?state=all&per_page=100":
    query = parse_qs(key.split("?")[1])
    head = query.get("head")
    data = [
        [
            pr
            for page in db["pulls?state=all&per_page=100"]
            for pr in page
            if pr["state"] == query["state"][0]
            and (not head or head == ["chanpa:" + pr["head"]["ref"]])
        ]
    ]
elif key.endswith("/timeline?per_page=100"):
    data = db.get(key, [[]])
else:
    data = db[key]
with pathlib.Path(__file__).with_name("requests").open("a") as trace:
    count = len(data) if "--paginate" in sys.argv else 1
    trace.write((key + "\n") * max(1, count))
# Commit an edit after serving a snapshot, just before a possible PATCH.
edit = db.get("edit")
if edit and edit["after"] == key and len(prs) == 2:
    data = json.loads(json.dumps(data))
    if edit.get("skip"):
        edit["skip"] -= 1
    else:
        target = db["issues/2"] if edit["issue"] else prs[-1]
        target["body"] = edit["body"]
        del db["edit"]
    pathlib.Path(__file__).with_name("responses").write_text(json.dumps(db))
print(
    json.dumps(
        data
        if "--paginate" in sys.argv or "list" in sys.argv
        else data[0]
        if isinstance(data, list)
        else data
    )
)
