"""Read GitHub observations and reconcile them with the local clone."""

import io
import json
import re
import subprocess
import uuid
from pathlib import Path
from tempfile import NamedTemporaryFile

REPO = "chanpa/chan-flex"
diagnostics = None


def output(*cmd, cwd=None):
    result = subprocess.run(
        cmd,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE if diagnostics else None,
    )
    if result.returncode and result.stderr:
        if len(result.stderr) <= 1000:
            raise ValueError(result.stderr.strip())
        diagnostics.mkdir(exist_ok=True)
        with NamedTemporaryFile(
            mode="w", dir=diagnostics, prefix="command-", suffix=".log", delete=False
        ) as log:
            log.write(result.stderr)
        raise ValueError(f"{result.stderr[-800:].strip()}\nCommand log: {log.name}")
    result.check_returncode()
    return result.stdout.strip()


def git(*args, cwd=None):
    return output("git", *args, cwd=cwd)


def api(path):
    return json.loads(output("gh", "api", f"repos/{REPO}/{path}"))


def pages(path):
    data = json.loads(
        output("gh", "api", f"repos/{REPO}/{path}", "--paginate", "--slurp")
    )
    return [row for page in data for row in page]


def fetch(log=None):
    args = ("fetch", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*")
    if log is None:
        git(*args)
    else:
        from verification import capture

        with subprocess.Popen(
            ["git", *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        ) as process:
            while chunk := process.stdout.read1(16384):
                capture(log, chunk)
            if process.wait():
                raise subprocess.CalledProcessError(process.returncode, process.args)
    return git("rev-parse", "origin/main")


def ancestor(head, base="origin/main"):
    return (
        subprocess.run(["git", "merge-base", "--is-ancestor", head, base]).returncode
        == 0
    )


def children(parent):
    api(f"issues/{parent}")
    return [i["number"] for i in pages(f"issues/{parent}/sub_issues")]


def pulls():
    return pages("pulls?state=all&per_page=100")


def open_pulls():
    return pages("pulls?state=open&per_page=100")


def linked(pr, number):
    return re.search(
        rf"^[ \t]*(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?[ \t]+"
        rf"(?:{REPO})?#{number}[ \t]*\r?$",
        pr["body"] or "",
        re.I | re.M,
    )


def landed(number, prs):
    return [
        p
        for p in prs
        if p["merged_at"]
        and p["base"]["ref"] == "main"
        and linked(p, number)
        and ancestor(p["merge_commit_sha"])
        and ancestor(p["head"]["sha"], p["merge_commit_sha"])
    ]


def referenced_merges(number):
    candidates = set()
    for event in pages(f"issues/{number}/timeline?per_page=100"):
        if event["event"] != "cross-referenced":
            continue
        source = event["source"]["issue"]
        if source["repository_url"] == f"https://api.github.com/repos/{REPO}" and (
            source.get("pull_request", {}).get("merged_at")
        ):
            candidates.add(source["number"])
    return [api(f"pulls/{pr}") for pr in sorted(candidates)]


def inspect_issue(number, prs=None, *, issue=None, history=pulls):
    if issue is None:
        issue = api(f"issues/{number}")
    deps = pages(f"issues/{number}/dependencies/blocked_by")
    if prs is None:
        needs_history = issue["state"] != "open" or any(
            d["state"] == "closed" for d in deps
        )
        prs = history() if needs_history else referenced_merges(number)
    blockers = [f"Assigned to {a['login']}" for a in issue["assignees"]]
    for label in issue.get("labels", []):
        if label["name"] in {
            "needs-info",
            "needs-triage",
            "ready-for-human",
            "wontfix",
            "blocked",
        }:
            blockers.append(label["name"])
    for dep in deps:
        if dep["state"] != "closed" or len(landed(dep["number"], prs)) != 1:
            blockers.append(f"Dependency #{dep['number']} unresolved on main")
    result = dict(
        title=issue["title"], depends=[d["number"] for d in deps], blockers=blockers
    )
    matches = landed(number, prs)
    if issue["state"] == "closed" and len(matches) == 1:
        pr = matches[0]
        result.update(
            stage="merged",
            pr=pr["number"],
            merge=pr["merge_commit_sha"],
            head=pr["head"]["sha"],
        )
    elif matches or issue["state"] != "open":
        blockers.append("Check issue closure and merge ancestry")
    return result


def discover(parent, batch):
    fetch()
    scope = children(parent)
    prs = pulls()
    batch["open_prs"] = [p["number"] for p in prs if p["state"] == "open"]
    for ticket in batch["tickets"]:
        if ticket["issue"] not in scope:
            raise ValueError(f"Not a child of #{parent}: #{ticket['issue']}")
        ticket.update(inspect_issue(ticket["issue"], prs))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checkout(ticket, *, merged=False, published=False):
    path = Path(ticket["worktree"])
    branch = ticket["branch"]
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    require(
        git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=path)
        == common
        and git("rev-parse", "--show-toplevel", cwd=path) == str(path),
        "Wrong worktree",
    )
    require(git("branch", "--show-current", cwd=path) == branch, "Wrong branch")
    require(
        not git("status", "--porcelain", "--untracked-files=normal", cwd=path),
        "Dirty worktree",
    )
    head = git("rev-parse", "HEAD", cwd=path)
    require(
        head == ticket["head"], f"Local head moved to {head}. Reconcile the checkpoint"
    )
    if merged:
        return head
    remote = git(
        "for-each-ref", "--format=%(objectname)", f"refs/remotes/origin/{branch}"
    )
    require(
        remote == head
        or not published
        and (
            not remote
            and not ticket.get("pr")
            or remote
            and remote
            in (
                ticket.get("published_head"),
                ticket.get("pending_head"),
                ticket.get("before_push"),
            )
            and ancestor(remote, head)
        ),
        "Missing or divergent remote head",
    )
    return head


def failed_checks(details):
    return [
        check
        for check in details["statusCheckRollup"] or []
        if check.get("conclusion") not in (None, "", "SUCCESS", "SKIPPED")
        or check.get("state") not in (None, "SUCCESS", "PENDING", "EXPECTED")
    ]


def check_preceding(preceding, prs):
    require_publication(preceding)
    pr, run_id, run, details = evidence(preceding, prs, allow_pending=True)
    require(
        run_id == preceding["run"]
        and details["reviewDecision"] != "CHANGES_REQUESTED"
        and not failed_checks(details)
        and (
            run["status"] in {"queued", "in_progress"} or run["conclusion"] == "success"
        ),
        "Pause later work and reconcile preceding CI and review",
    )
    return pr


def prepare(parent, batch, ticket, kind, path, update, preceding):
    main = fetch()
    number = ticket["issue"]
    require(number in children(parent), "No longer a child")
    prs = pulls()
    issue = api(f"issues/{number}")
    info = inspect_issue(number, prs, issue=issue)
    require(not info.get("stage"), "Already merged. Reconcile first")
    require(not info["blockers"], ", ".join(info["blockers"]))
    allowed = {ticket.get("pr")}
    if preceding:
        allowed.add(check_preceding(preceding, prs))
    for pr in prs:
        if pr["state"] == "open":
            require(pr["number"] in allowed, f"Reconcile existing PR #{pr['number']}")
    acceptance_items(issue_lines(issue["body"]))
    slug = re.sub("[^a-z0-9]+", "-", info["title"].lower()).strip("-")
    require(
        re.fullmatch("[a-z][a-z0-9-]*", kind) and slug, "Invalid branch kind or slug"
    )
    branch = f"{kind}/{number}-{slug}"
    require(
        path.is_absolute() and not path.is_symlink(), "Supply an absolute worktree path"
    )
    path = path.resolve()
    if ticket["stage"] != "queued":
        require(
            ticket.get("branch") == branch and ticket.get("worktree") == str(path),
            "Worktree or branch mismatch",
        )
        checkout(ticket)
        return
    local = git("for-each-ref", "--format=%(objectname)", f"refs/heads/{branch}")
    require(
        not git(
            "for-each-ref", "--format=%(objectname)", f"refs/remotes/origin/{branch}"
        ),
        "Existing remote branch. Reconcile first",
    )
    update(
        batch,
        number,
        "implementing",
        dict(**info, branch=branch, worktree=str(path), head=main, base=main),
        allow_overlap=preceding is not None,
    )
    current = next(t for t in batch["tickets"] if t["issue"] == number)
    if not local:
        require(not path.exists(), "Worktree path already exists")
        git("worktree", "add", "-b", branch, str(path), main)
        current["owner"] = uuid.uuid4().hex
        marker(path).write_text(current["owner"])
    checkout(current)


def integrated(ticket, *, published=False, observed_main=None, log=None):
    main = observed_main or fetch(log)
    head = checkout(ticket, published=published)
    require(
        main == ticket["base"] and head != main and ancestor(main, head),
        f"Review the integrated revision against latest main {main} and verify again (head {head})",
    )
    return head


def verify(ticket, current, log):
    from verification import check_revision, supervise

    head = integrated(ticket, log=log)

    path = ticket["worktree"]

    def check():
        current()
        check_revision(path, head, ticket["branch"], ticket["base"])

    return supervise(
        ["make", "verify-focused", f"BASE={ticket['base']}"],
        path,
        check,
        log=log,
    )


def view(command, number, fields):
    return json.loads(
        output("gh", command, "view", str(number), "--repo", REPO, "--json", fields)
    )


def issue_lines(body):
    # Markdown recognizes only CR, LF and CRLF. Keep their original spelling.
    return io.StringIO(body or "", newline="").readlines()


def acceptance_items(lines):
    heading = "## Acceptance criteria"
    seen = active = False
    fence = None
    items = {}
    for i, raw in enumerate(lines):
        line = raw.rstrip("\r\n")
        if fence:
            if re.fullmatch(rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*", line):
                fence = None
            continue
        # A list or quote can end a nested fence implicitly. Reject those
        # openers before their closing markers can look like new fences.
        if not active and (
            opening := re.match(
                r"([ \t]*(?:(?:>|[-+*]|[0-9]{1,9}[.)])[ \t]*)*)(`{3,}|~{3,})", line
            )
        ):
            # A backtick fence cannot have backticks in its info string.
            prefix, marker = opening.groups()
            if marker.startswith("~") or "`" not in line[opening.end() :]:
                require(
                    not prefix,
                    f"Ambiguous fence on line {i + 1}. Start fences in column one",
                )
                fence = marker
                continue
        if line.rstrip(" \t") in (heading, "#" + heading):
            require(not seen, f"Repeated {heading} on line {i + 1}")
            heading_line = i + 1
            seen = active = True
        elif re.match(r"^\s*#+\s*acceptance\s+criteria\b", line, re.I):
            raise ValueError(f"Ambiguous heading on line {i + 1}. Use '{heading}' once")
        elif re.match(r"^ {0,3}#{1,6}(?:[ \t]|$)", line):
            require(
                not active or line.startswith("#"),
                f"Ambiguous heading on line {i + 1}. Start headings in column one",
            )
            active = False
        elif active and line.strip():
            match = re.fullmatch(r"(?:-|[0-9]{1,9}[.)]) \[([ xX])\] (.+)", line)
            require(
                match and match[2].strip(),
                f"Invalid Acceptance criteria line {i + 1}. Use '- [ ] text' or '1. [x] text'",
            )
            require(
                match[2] not in items,
                f"Duplicate criterion on line {i + 1}. Use unique text",
            )
            items[match[2]] = (i, match[1])
    require(seen, f"Missing '{heading}' section")
    require(
        items,
        f"Empty Acceptance criteria section on line {heading_line}. Add '- [ ] text'",
    )
    return items


def checklist(body, criteria):
    lines = issue_lines(body)
    items = acceptance_items(lines)
    require(list(items) == list(criteria), "Acceptance criteria changed")
    marks = []
    for text, (i, mark) in items.items():
        marks.append(mark)
        if criteria[text] and mark == " ":
            lines[i] = lines[i].replace("[ ]", "[x]", 1)
    return marks, "".join(lines)


def issue_state(ticket, criteria, *, issue=None):
    if issue is None:
        issue = api(f"issues/{ticket['issue']}")
    require(issue["state"] == "open", "Issue closed")
    marks, updated = checklist(issue["body"], criteria)
    # Marks are positional. Only a report matching a revised live checklist
    # can establish a new baseline for them.
    if marks not in ticket.get("expected_marks", [marks]):
        previous = ticket.get("criteria", criteria)
        if "original_issue" in ticket:
            previous = acceptance_items(issue_lines(ticket["original_issue"]))
        require(list(previous) != list(criteria), "Criterion changed")
    return marks, updated, issue["body"]


def check_pr_identity(ticket, pr, *, before_push=False):
    valid = [ticket["head"]]
    if before_push:
        valid.extend([ticket.get("published_head"), ticket.get("pending_head")])
    require(
        pr["number"] == ticket.get("pr", pr["number"])
        and pr["state"] == "open"
        and pr["title"] == ticket["title"]
        and pr["base"]["ref"] == "main"
        and pr["head"]["ref"] == ticket["branch"]
        and pr["head"]["sha"] in valid
        and (pr["head"]["repo"] or {}).get("full_name") == REPO,
        "PR identity changed",
    )


def current_publication(ticket):
    return (
        not ticket.get("pending_body")
        and ticket.get("evidence_head") == ticket["head"]
        and ticket.get("evidence_base") == ticket["base"]
    )


def check_run_base(ticket, number, run_id):
    # History entries are changes. Older verification and CI entries omit base.
    base = None
    reused_head = False
    for event in ticket["history"]:
        base = event.get("base", base)
        if not base or base == ticket["base"]:
            continue
        require(event.get("run") != run_id, "CI run belongs to a previous base")
        if ticket["head"] in (event.get("head"), event.get("verified")):
            reused_head = True
    if reused_head:
        run = api(f"actions/runs/{run_id}")
        require(
            any(
                pr["number"] == number
                and pr["head"]["sha"] == ticket["head"]
                and pr["base"]["sha"] == ticket["base"]
                for pr in run.get("pull_requests", [])
            ),
            "Cannot confirm CI for this base. Review and publish a new head",
        )


def evidence(ticket, prs, *, allow_pending=False, observed_main=None, issue=None):
    require("pending_body" not in ticket, "Finish publication for this revision")
    head = integrated(ticket, published=True, observed_main=observed_main)
    require(ticket.get("verified") == head, "Missing local verification. Run verify")
    active = [p for p in prs if p["state"] == "open"]
    require(len(active) == 1, "Expected one open PR")
    candidate = active[0]
    number = candidate["number"]
    require(ticket.get("pr", number) == number, "Recorded PR mismatch")
    if "criteria" in ticket:
        check_pr_identity(ticket, candidate)
        require(candidate["body"] == ticket["publication_body"], "PR changed")
        issue_state(ticket, ticket["criteria"], issue=issue)
    if "criteria" in ticket and not all(ticket["criteria"].values()):
        require(allow_pending and current_publication(ticket), "Partial PR changed")
    else:
        require(linked(candidate, ticket["issue"]), "Expected PR closing this issue")
    pr = view(
        "pr",
        number,
        "number,state,headRefOid,headRefName,isCrossRepository,baseRefName,reviewDecision,mergeable,mergeStateStatus,statusCheckRollup",
    )
    require(
        pr["number"] == number
        and pr["state"] == "OPEN"
        and pr["baseRefName"] == "main"
        and not pr["isCrossRepository"]
        and pr["headRefName"] == ticket["branch"]
        and pr["headRefOid"] == head,
        "PR head or base mismatch, or unexpected PR number",
    )
    checks = pr["statusCheckRollup"] or []
    verify = [c for c in checks if c.get("name") == "verify"]
    if verify or not allow_pending:
        require(len(verify) == 1, "Missing or ambiguous verify check")
        jobs = verify
    else:
        groups = {
            "reuse",
            "image",
            "postgres",
            "source",
            "browser (journeys)",
            "browser (remaining)",
        }
        jobs = [c for c in checks if c.get("name") in groups]
    run_ids = set()
    for job in jobs:
        match = re.fullmatch(
            rf"https://github.com/{REPO}/actions/runs/(\d+)/job/\d+",
            job.get("detailsUrl") or "",
        )
        require(match, "Missing CI job URL")
        run_ids.add(int(match[1]))
    require(len(run_ids) == 1, "Missing or ambiguous CI run")
    run_id = run_ids.pop()
    run = view("run", run_id, "databaseId,event,workflowName,headSha,status,conclusion")
    require(
        run["databaseId"] == run_id
        and run["event"] == "pull_request"
        and run["workflowName"] == "CI"
        and run["headSha"] == head,
        "CI run mismatch",
    )
    check_run_base(ticket, number, run_id)
    if not verify:
        require(run["status"] in {"queued", "in_progress"}, "Missing verify check")
    return number, run_id, run, pr


def confirmed_merge(ticket, prs):
    fetch()
    matches = landed(ticket["issue"], prs)
    require(len(matches) == 1, "Confirm PR merge ancestry on main")
    pr = matches[0]
    require(
        pr["number"] == ticket.get("pr") and pr["head"]["sha"] == ticket["head"],
        "Merged PR or head mismatch",
    )
    require(
        api(f"issues/{ticket['issue']}")["state"] == "closed", "Confirm issue closure"
    )
    return pr["merge_commit_sha"]


def marker(path):
    return Path(git("rev-parse", "--absolute-git-dir", cwd=path)) / "batch-owner"


def cleanup(ticket):
    require(
        ticket["stage"] == "merged" and ticket.get("owner"), "No owned merged worktree"
    )
    require(confirmed_merge(ticket, pulls()) == ticket["merge"], "Merge SHA changed")
    path = ticket["worktree"]
    checkout(ticket, merged=True)
    require(marker(path).read_text() == ticket["owner"], "Worktree ownership changed")
    require(not Path.cwd().is_relative_to(path), "Run cleanup from another worktree")
    ignored = subprocess.check_output(
        ["git", "ls-files", "-z", "--others", "--ignored", "--exclude-standard"],
        cwd=path,
    )
    for name in ignored.split(b"\0"):
        if name and not name.startswith(
            (
                b".venv/",
                b".uv-bin/",
                b".pytest_cache/",
                b".ruff_cache/",
                b"node_modules/",
                b"build/",
                b"dist/",
                b"wheels/",
            )
        ):
            require(
                b"__pycache__" in name.split(b"/")
                and name.endswith(b".pyc")
                or name == b"docs/story-coverage.generated.md",
                f"Ignored file requires inspection: {name!r}",
            )
    git("worktree", "remove", path)
    ticket.pop("owner")


def reconcile(parent, batch, ticket, update):
    if ticket["stage"] == "queued":
        number = ticket["issue"]
        fetch()
        require(number in children(parent), "No longer a child")
        info = inspect_issue(number, pulls())
        require(info.get("stage") == "merged", "Check issue closure and merge ancestry")
        ticket.update(info)
        ticket["history"].append(info)
        return
    prs = pulls()
    if any(p["number"] == ticket.get("pr") and p["merged_at"] for p in prs):
        merge = confirmed_merge(ticket, prs)
        if ticket["stage"] != "merged":
            update(batch, ticket["issue"], "merged", dict(merge=merge))
        else:
            require(ticket["merge"] == merge, "Merge SHA changed")
        return
    number, run_id, _, _ = evidence(ticket, prs, allow_pending=True)
    update(
        batch,
        ticket["issue"],
        "verifying",
        dict(pr=number, run=run_id, published_head=ticket["head"]),
    )


def require_publication(ticket):
    if "criteria" in ticket or "pending_body" in ticket:
        require(
            current_publication(ticket) and all(ticket["criteria"].values()),
            "Finish publication for this revision",
        )


def eligible(ticket):
    require_publication(ticket)
    require(
        ticket["stage"] == "verifying",
        "Missing current reviews",
    )
    number, run_id, run, pr = evidence(ticket, pulls())
    require(
        ticket["run"] == run_id
        and run["status"] == "completed"
        and run["conclusion"] == "success",
        "CI run changed or unsuccessful",
    )
    for check in pr["statusCheckRollup"]:
        if "conclusion" in check:
            require(
                check["status"] == "COMPLETED"
                and (
                    check["conclusion"] == "SUCCESS"
                    or check["name"] != "verify"
                    and check["conclusion"] == "SKIPPED"
                ),
                "Check pending or failed",
            )
        else:
            require(check["state"] == "SUCCESS", "Status pending or failed")
    query = """query($n:Int!,$endCursor:String){
      repository(owner:"chanpa",name:"chan-flex"){pullRequest(number:$n){
        reviewThreads(first:100,after:$endCursor){pageInfo{hasNextPage endCursor} nodes{isResolved}}
      }}
    }"""
    threads = json.loads(
        output(
            "gh",
            "api",
            "graphql",
            "--paginate",
            "--slurp",
            "-F",
            f"n={number}",
            "-f",
            f"query={query}",
        )
    )
    require(
        threads
        and all(
            t["isResolved"]
            for page in threads
            for t in page["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]
        ),
        "Check unresolved review threads",
    )
    require(
        pr["reviewDecision"] in ("", "APPROVED")
        and pr["mergeable"] == "MERGEABLE"
        and pr["mergeStateStatus"] == "CLEAN",
        "PR is not clean and mergeable",
    )


def main_verified(sha):
    runs = json.loads(
        output(
            "gh",
            "run",
            "list",
            "--repo",
            REPO,
            "--workflow",
            "ci.yml",
            "--branch",
            "main",
            "--event",
            "push",
            "--commit",
            sha,
            "--limit",
            "1",
            "--json",
            "headBranch,event,headSha,status,conclusion",
        )
    )
    return runs and runs[0] == dict(
        event="push",
        headBranch="main",
        headSha=sha,
        status="completed",
        conclusion="success",
    )


def audit(parent):
    fetch()
    prs = pulls()
    scope = children(parent)
    require(scope, "No children found")
    failed = False
    for number in scope:
        issue = api(f"issues/{number}")
        try:
            items = acceptance_items(issue_lines(issue["body"]))
            gaps = [
                f"unchecked: {text}" for text, (_, mark) in items.items() if mark == " "
            ]
        except ValueError as exc:
            gaps = [str(exc)]
        matches = landed(number, prs)
        if issue["state"] != "closed" or len(matches) != 1:
            gaps.append("unresolved issue or merge on main")
        if len(matches) == 1 and not main_verified(matches[0]["merge_commit_sha"]):
            gaps.append("missing main verification")
        print(f"#{number}", ", ".join(gaps) or "verified")
        if gaps:
            failed = True
    require(not failed, "Audit gaps remain")
