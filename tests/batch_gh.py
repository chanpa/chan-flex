#!/usr/bin/env python3
import sys
import json
import pathlib

db = json.loads(pathlib.Path(__file__).with_name("responses").read_text())
key = (
    sys.argv[2].removeprefix("repos/chanpa/chan-flex/")
    if sys.argv[1] == "api"
    else sys.argv[1]
)
if "--method" in sys.argv:
    payload = json.load(sys.stdin)
    prs = db["pulls?state=all&per_page=100"][0]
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
data = db[key]
# Commit an edit after serving a snapshot, just before a possible PATCH.
edit = db.get("edit")
if edit and edit["after"] == key and len(db["pulls?state=all&per_page=100"][0]) == 2:
    data = json.loads(json.dumps(data))
    if edit.get("skip"):
        edit["skip"] -= 1
    else:
        target = (
            db["issues/2"]
            if edit["issue"]
            else db["pulls?state=all&per_page=100"][0][-1]
        )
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
