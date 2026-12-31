import json
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

import pytest

from scripts.batch import initialize, update
from scripts.batch import save as save_batch
from scripts.story_coverage import render

ROOT = Path(__file__).resolve().parents[1]
START = dict(branch="test", worktree="/repo", base="a" * 40, head="a" * 40, depends=[])


@pytest.mark.parametrize("group", ["alternatives", "progress", "remaining"])
def test_browser_groups_that_rebuild_stylesheets_install_node_dependencies(group):
    workflow = (ROOT / ".github/workflows/ci.yml").read_text()
    browser = workflow.split("\n  browser:\n", 1)[1].split(
        "      - name: Run Chromium tests"
    )[0]
    matrix, setup = browser.split("      - uses: actions/setup-node@", 1)
    condition = setup.split("if: ", 1)[1].splitlines()[0]
    assert f"{condition} && 'browser-deps' || 'install-chromium'" in setup
    flag = condition.removeprefix("matrix.")
    assert f"- group: {group}\n            {flag}: true" in matrix


@pytest.mark.parametrize("overlap", [True, False])
def test_order_and_review_gates(overlap):
    batch = initialize([1, 2, 3], overlap)
    update(batch, 1, "implementing", START)
    with pytest.raises(ValueError, match="earlier"):
        update(batch, 2, "implementing", START)
    update(batch, 1, "review", {"head": "b" * 40})
    run = dict(run=55, pr=5)
    with pytest.raises(ValueError, match="both reviews"):
        update(batch, 1, "verifying", run)
    update(batch, 1, "review", dict(spec="pass"))
    update(batch, 1, "review", dict(standards="pass"))
    update(batch, 1, "verifying", run)
    if overlap:
        with pytest.raises(ValueError, match="dependency"):
            update(
                batch, 2, "implementing", {**START, "depends": [1]}, allow_overlap=True
            )
        update(batch, 2, "implementing", START, allow_overlap=True)
        with pytest.raises(ValueError, match="earlier"):
            update(batch, 3, "implementing", START, allow_overlap=True)
        with pytest.raises(ValueError, match="prior merges"):
            update(batch, 2, "review", dict(pr=6), allow_overlap=True)
        update(batch, 2, "review", {}, allow_overlap=True)
        with pytest.raises(ValueError, match="prior merges"):
            update(batch, 2, "verifying", run)
    else:
        with pytest.raises(ValueError, match="earlier"):
            update(batch, 2, "implementing", START)
    update(batch, 1, "implementing", dict(note="CI failure"))
    assert not {"run", "spec", "standards"}.intersection(batch["tickets"][0])
    update(batch, 1, "review", dict(head="c" * 40))
    update(batch, 1, "review", dict(spec="pass"))
    update(batch, 1, "review", dict(standards="pass"))
    update(batch, 1, "verifying", dict(run=56))
    update(batch, 1, "merged", dict(merge="d" * 40))
    assert batch["tickets"][0]["history"][4]["run"] == 55


@pytest.fixture
def repo(tmp_path):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.pop("CI", None)
    env.pop("FORCE_VERIFY", None)
    env["PATH"] = f"{tmp_path}:{env['PATH']}"

    def run(*cmd, check=True, cwd=tmp_path):
        return subprocess.run(
            cmd, env=env, cwd=cwd, text=True, capture_output=True, check=check
        )

    run("git", "init")
    run("git", "config", "user.email", "test@example.test")
    run("git", "config", "user.name", "Test")
    run("git", "config", "core.hooksPath", "/dev/null")
    return run


def test_checkpoint_reopens_in_another_process(repo):
    cmd = ["python3", ROOT / "scripts/batch.py", "100"]
    repo(*cmd, "init", "1", "2")
    repo(*cmd, "record", "2", "queued", "--depends", "1", "--note", "waiting")
    assert repo(*cmd, "init", "3", check=False).returncode
    assert "waiting" in repo(*cmd, "show").stdout


def test_verification_cache(tmp_path, repo):
    for tool in ["make", "uv", "node", "npm"]:
        path = tmp_path / tool
        path.write_text(
            '#!/bin/sh\necho "$@" >> .git/log\n[ ! -f .git/fail ]\n'
            if tool == "make"
            else "#!/bin/sh\ncat .git/version || echo v1\n"
        )
        path.chmod(0o755)
    repo("git", "add", ".")
    repo("git", "commit", "-m", "first")
    cmd = ["sh", ROOT / "scripts/verify-local.sh"]
    repo(*cmd)
    repo(*cmd)
    log = tmp_path / ".git/log"
    assert log.read_text().splitlines() == ["test-full"]
    (tmp_path / "uv.lock").touch()
    assert repo(*cmd, check=False).returncode
    repo("git", "add", ".")
    repo("git", "commit", "-m", "second")
    repo(*cmd)
    assert log.read_text().splitlines() == ["test-full"] * 2
    (tmp_path / ".git/version").write_text("v2")
    failure = tmp_path / ".git/fail"
    failure.touch()
    assert repo(*cmd, check=False).returncode
    failure.unlink()
    repo(*cmd)
    assert log.read_text().splitlines()[2:] == ["test-full", "test-full"]


def test_story_evidence(tmp_path):
    spec = tmp_path / "product-spec.md"
    spec.write_text("| A-01 | story |\n")
    folder = tmp_path / "coverage"
    folder.mkdir()
    with pytest.raises(ValueError, match="Missing coverage"):
        render(tmp_path)
    story = folder / "A-01.md"
    story.write_text(
        "# A-01\n## Current browser evidence\nx | y\n## Other evidence and remaining checks\npending"
    )
    assert r"| [A-01](coverage/A-01.md) | x \| y | pending |" in render(tmp_path)
    spec.write_text(spec.read_text() * 2)
    with pytest.raises(ValueError, match="duplicate"):
        render(tmp_path)


@pytest.fixture
def browser_story(tmp_path):
    docs = tmp_path / "docs"
    (docs / "coverage").mkdir(parents=True)
    (docs / "product-spec.md").write_text("| A-01 | story |\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_session.py").write_text(
        "async def test_http(): pass\n"
        "def test_shared(): pass\n"
        "class TestSession:\n    def test_unit(self): pass\n"
    )
    (tmp_path / "e2e").mkdir()
    (tmp_path / "e2e/test_session.py").write_text(
        "def test_browser(): pass\ndef test_shared(): pass\n"
    )

    def table(evidence, other="`test_http`"):
        (docs / "coverage/A-01.md").write_text(
            f"# A-01\n## Current browser evidence\n{evidence}\n"
            f"## Other evidence and remaining checks\n{other}"
        )
        return render(docs)

    return table


def test_browser_evidence_tracks_replaced_test(browser_story, tmp_path):
    module = tmp_path / "e2e/test_corrections.py"
    module.write_text("async def test_correction(): pass\n")
    evidence = "Checked `test_correction` on mobile."
    assert evidence in browser_story(evidence)

    module.write_text("async def test_edit(): pass\n")
    with pytest.raises(ValueError, match="A-01.*test_correction.*e2e/"):
        browser_story(evidence)
    history = "Retired `test_correction`."
    assert f"| Checked test_edit. | {history} |" in browser_story(
        "Checked test_edit.", other=history
    )


def test_browser_evidence_rejects_http(browser_story):
    with pytest.raises(ValueError, match="A-01.*test_http.*Other evidence"):
        browser_story("Checked `test_http`.")


def test_browser_evidence_distinguishes_test_and_module(browser_story, tmp_path):
    module = tmp_path / "e2e/test_edit.py"
    module.write_text("def test_edit(): pass\n")
    evidence = "`test_edit` in `test_edit.py`"
    assert evidence in browser_story(evidence)
    module.write_text("def test_correction(): pass\n")
    with pytest.raises(ValueError, match="A-01.*test_edit.*e2e/"):
        browser_story("`test_edit`")
    with pytest.raises(ValueError, match=r"A-01.*test_correction\.py.*e2e/"):
        browser_story("`test_correction.py`")


def test_browser_evidence_requires_qualification(browser_story):
    with pytest.raises(ValueError, match="A-01.*test_shared.*qualify"):
        browser_story("`test_shared`")


def test_browser_evidence_requires_unique_browser_name(browser_story, tmp_path):
    (tmp_path / "e2e/test_second.py").write_text("def test_browser(): pass\n")
    with pytest.raises(ValueError, match="A-01.*test_browser.*qualify"):
        browser_story("`test_browser`")
    reference = "e2e/test_second.py::test_browser"
    assert reference in browser_story(reference)


@pytest.mark.parametrize(
    "reference",
    [
        "tests/test_session.py::test_shared",
        "tests/test_session.py",
        "tests.test_session.test_shared",
        "test_http",
        "tests/test_session.py::TestSession::test_unit",
    ],
)
def test_browser_evidence_checks_explicit_references(browser_story, reference):
    with pytest.raises(ValueError, match=f"A-01.*{reference}.*Other evidence"):
        browser_story(f"Checked {reference}.")


@pytest.mark.parametrize(
    "reference",
    [
        "`test_browser`",
        "Checked test_browser.",
        "`test_session.test_browser`",
        "`test_session.py::test_browser`",
        "`e2e.test_session`",
        "`e2e.test_session.test_shared`",
        "`e2e/test_session.py`",
        "`e2e/test_session.py::test_shared`",
        "`./e2e/test_session.py::test_browser`",
        "`e2e/./test_session.py::test_browser`",
        "`e2e//test_session.py::test_browser`",
        "Manually opened the session on mobile.",
        "-",
        "—",
    ],
)
def test_browser_evidence_preserves_journeys_and_manual_checks(
    browser_story, reference
):
    assert f"| {reference} | `test_http` |" in browser_story(reference)


@pytest.mark.parametrize(
    "label,anchor",
    [
        ("Chromium", ""),
        ("Chromium\nrehearsal", ""),
        ("Chromium\nrehearsal", "#L131"),
        ("test_tag_journey.py", ""),
        ("`test_tag_journey.py`", "#L131"),
        ("test_stable_tag_deploys_and_preserves_training_records", "#L131"),
    ],
)
def test_browser_evidence_preserves_linked_rehearsal(browser_story, label, anchor):
    link = f"[{label}](../../rehearsals/test_tag_journey.py{anchor})"
    table = browser_story(f"{link} passed.")
    displayed = label.replace("\n", "<br>")
    assert f"[{displayed}](../rehearsals/test_tag_journey.py{anchor}) passed." in table
    with pytest.raises(ValueError, match="A-01.*test_stale.*e2e/"):
        browser_story(f"{link} and `test_stale` passed.")
    with pytest.raises(ValueError, match="A-01.*test_stale.*e2e/"):
        browser_story(f"`test_stale` and {link} passed.")


def test_browser_evidence_checks_web_link_labels_except_rehearsals(browser_story):
    repo = "https://github.com/chanpa/chan-flex/blob/main"
    rehearsal = f"[test_tag_journey.py]({repo}/rehearsals/test_tag_journey.py#L131)"
    assert rehearsal in browser_story(rehearsal)

    stale = f"[test_stale]({repo}/e2e/test_session.py#L1)"
    with pytest.raises(ValueError, match="A-01.*test_stale.*e2e/"):
        browser_story(f"{rehearsal} and {stale} and {rehearsal}")


def test_browser_evidence_checks_linked_test_paths(browser_story):
    table = browser_story("[source](../../e2e/test_session.py#L1)")
    assert "[source](../e2e/test_session.py#L1)" in table
    with pytest.raises(
        ValueError, match=r"A-01.*tests/test_session\.py.*Other evidence"
    ):
        browser_story("[source](../../tests/test_session.py#L1)")
    with pytest.raises(ValueError, match=r"A-01.*e2e/test_missing\.py.*Check the path"):
        browser_story("[source](../../e2e/test_missing.py#L1)")


@pytest.mark.parametrize(
    "reference",
    [
        "e2e/test_session.py::test_http",
        "tests/test_session.py::test_browser",
        "tests/./test_session.py::test_browser",
        "tests//test_session.py::test_browser",
        "e2e/../test_session.py::test_browser",
        "../test_session.py::test_browser",
        "./test_session.py::test_browser",
        "missing/../e2e/test_session.py::test_browser",
        "e2e/test_missing.py",
        "e2e/test_session.py::test_deleted",
        "e2e/test_missing.py::test_deleted",
        "e2e.test_missing.test_deleted",
        "test_missing.test_browser",
        "wrong/test_session.py::test_browser",
        "wrong.test_session.test_browser",
        "e2e/missing.py::test_browser",
        "e2e/test_session.py/test_browser",
        "test_session/test_browser",
    ],
)
def test_browser_evidence_rejects_wrong_qualification(browser_story, reference):
    with pytest.raises(ValueError, match="A-01.*Check the path") as error:
        browser_story(f"Checked {reference}.")
    assert reference in str(error.value)


BATCH = ["python3", ROOT / "scripts/batch.py", "100"]


def latest_pr(db):
    return db["pulls?state=all&per_page=100"][0][-1]


@pytest.fixture
def tracker(tmp_path, repo):
    repo("git", "checkout", "-B", "main")
    repo("git", "commit", "--allow-empty", "-m", "main")
    repo("git", "init", "--bare", "origin")
    repo("git", "remote", "add", "origin", str(tmp_path / "origin"))
    repo("git", "push", "origin", "main")
    sha = repo("git", "rev-parse", "HEAD").stdout.strip()
    gh = tmp_path / "gh"
    (tmp_path / "batch_gh.py").write_text((ROOT / "tests/batch_gh.py").read_text())
    gh.write_text((ROOT / "tests/batch_gh.sh").read_text())
    gh.chmod(0o755)
    db = {
        "issues/100": {"number": 100},
        "issues/100/sub_issues": [[{"number": 1}], [{"number": 2}]],
        "pulls?state=all&per_page=100": [
            [
                {
                    "number": 9,
                    "merged_at": "2026-03-01T10:00:00Z",
                    "state": "closed",
                    "body": "Closes #1",
                    "head": {"sha": sha, "ref": "done"},
                    "base": {"ref": "main"},
                    "merge_commit_sha": sha,
                }
            ]
        ],
    }
    for i in [1, 2]:
        db[f"issues/{i}"] = dict(
            number=i,
            title="Test a feature!",
            body="## Acceptance criteria\n- [ ] pending",
            state="closed" if i == 1 else "open",
            assignees=[],
        )
        db[f"issues/{i}/dependencies/blocked_by"] = [[]]

    def save():
        (tmp_path / "responses").write_text(json.dumps(db))

    save()
    return db, save


def test_discovery_only_links_standalone_closing_lines(repo, tracker):
    db, save = tracker
    db["pulls?state=all&per_page=100"][0][0]["body"] = (
        "This PR does not close #2.\r\nCloses #1\r\nValidation passed."
    )
    save()
    first, second = json.loads(repo(*BATCH, "init", "--github", "1", "2").stdout)[
        "tickets"
    ]
    assert first["stage"] == "merged" and first["pr"] == 9
    assert second["blockers"] == []


def test_discovery_preserves_scope_and_surfaces_blockers(repo, tracker):
    db, save = tracker
    db["issues/2"]["assignees"] = [{"login": "alice"}]
    db["issues/2/dependencies/blocked_by"] = [[{"number": 5, "state": "open"}]]
    save()
    assert "child" in repo(*BATCH, "init", "--github", "3", check=False).stderr
    second, first = json.loads(repo(*BATCH, "init", "--github", "2", "1").stdout)[
        "tickets"
    ]
    assert second["issue"] == 2 and second["depends"] == [5]
    assert "alice" in str(second["blockers"])
    assert first["stage"] == "merged" and first["pr"] == 9


@pytest.fixture
def prepared(tmp_path, repo, tracker):
    repo(*BATCH, "init", "--github", "1", "2")
    path = tmp_path / "work"
    repo(*BATCH, "prepare", "2", "feature", path)
    return path


def test_resume_preserves_dirty_original_and_refuses_moved_remote(
    tmp_path, repo, prepared
):
    original = tmp_path / "notes"
    original.write_text("unrelated")
    cmd = (*BATCH, "prepare", "2", "feature", prepared)
    ticket = json.loads(repo(*cmd, cwd=prepared).stdout)["tickets"][1]
    assert ticket["branch"] == "feature/2-test-a-feature"
    assert ticket["base"] == repo("git", "rev-parse", "origin/main").stdout.strip()
    repo("git", "commit", "--allow-empty", "-m", "other")
    repo("git", "push", "origin", "HEAD:refs/heads/" + ticket["branch"])
    assert "remote" in repo(*cmd, cwd=prepared, check=False).stderr
    assert original.read_text() == "unrelated"
    assert (
        repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip() == ticket["base"]
    )


@pytest.fixture
def reviewed(repo, prepared, tmp_path):
    (prepared / "Makefile").write_text("verify-focused:\n\t@echo ran-local $(BASE)\n")
    repo("git", "add", "Makefile", cwd=prepared)
    repo("git", "commit", "-m", "integrated", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    # Exercise the CLI in the review tests. Seed other rehearsals through
    # the same transitions without launching three more interpreters per case.
    path = tmp_path / ".git/batches/100.json"
    batch = json.loads(path.read_text())
    update(batch, 2, "review", {"head": head})
    update(batch, 2, "review", {"spec": "pass"})
    update(batch, 2, "review", {"standards": "pass"})
    save_batch(path, batch)
    return head


def test_verify_requires_integrated_head(repo, reviewed):
    base = repo("git", "rev-parse", "origin/main").stdout.strip()
    assert f"ran-local {base}" in repo(*BATCH, "verify", "2").stderr
    assert json.loads(repo(*BATCH, "show").stdout)["tickets"][1]["verified"] == reviewed
    repo("git", "commit", "--allow-empty", "-m", "advance main")
    repo("git", "push", "origin", "main")
    assert "main" in repo(*BATCH, "verify", "2", check=False).stderr


@pytest.fixture
def published(repo, tracker, reviewed, prepared):
    db, save = tracker
    branch = "feature/2-test-a-feature"
    repo(*BATCH, "verify", "2")
    repo("git", "push", "origin", branch, cwd=prepared)
    db["pulls?state=all&per_page=100"][0].append(
        dict(
            number=10,
            state="open",
            body="Closes #2",
            merged_at=None,
            head=dict(sha=reviewed, ref=branch),
            base=dict(ref="main"),
        )
    )
    green_ci(db, reviewed, branch)
    save()
    return db, save


def green_ci(db, reviewed, branch):
    db["pr"] = dict(
        number=10,
        state="OPEN",
        headRefOid=reviewed,
        headRefName=branch,
        isCrossRepository=False,
        baseRefName="main",
        reviewDecision="",
        mergeable="MERGEABLE",
        mergeStateStatus="CLEAN",
        statusCheckRollup=[
            dict(
                name="verify",
                status="COMPLETED",
                conclusion="SUCCESS",
                detailsUrl="https://github.com/chanpa/chan-flex/actions/runs/50/job/500",
            )
        ],
    )
    db["run"] = dict(
        databaseId=50,
        event="pull_request",
        workflowName="CI",
        headSha=reviewed,
        status="completed",
        conclusion="success",
    )
    db["graphql"] = [
        {"data": {"repository": {"pullRequest": {"reviewThreads": {"nodes": []}}}}}
    ]


def test_reconcile_requires_matching_ci_and_resolved_threads(repo, published, reviewed):
    db, save = published
    db["run"]["headSha"] = "0" * 40
    save()
    assert "CI" in repo(*BATCH, "reconcile", "2", check=False).stderr
    db["run"]["headSha"] = reviewed
    nodes = db["graphql"][0]["data"]["repository"]["pullRequest"]["reviewThreads"][
        "nodes"
    ]
    nodes.append(dict(isResolved=False))
    save()
    ticket = json.loads(repo(*BATCH, "reconcile", "2").stdout)["tickets"][1]
    assert (ticket["pr"], ticket["run"]) == (10, 50)
    assert "unresolved" in repo(*BATCH, "eligible", "2", check=False).stderr
    nodes[0]["isResolved"] = True
    save()
    assert "eligible" in repo(*BATCH, "eligible", "2").stdout
    db["pr"]["statusCheckRollup"] = []
    save()
    assert "verify" in repo(*BATCH, "eligible", "2", check=False).stderr


def test_cleanup_after_confirmed_merge_only(repo, prepared, published, reviewed):
    db, save = published
    repo(*BATCH, "reconcile", "2")
    pr = latest_pr(db)
    pr.update(
        merged_at="2026-03-02T10:00:00Z", state="closed", merge_commit_sha=reviewed
    )
    save()
    assert "main" in repo(*BATCH, "reconcile", "2", check=False).stderr
    repo("git", "push", "origin", reviewed + ":refs/heads/main")
    assert "closure" in repo(*BATCH, "reconcile", "2", check=False).stderr
    db["issues/2"]["state"] = "closed"
    save()
    assert (
        json.loads(repo(*BATCH, "reconcile", "2").stdout)["tickets"][1]["stage"]
        == "merged"
    )
    repo("git", "config", "status.showUntrackedFiles", "no")
    notes = prepared / "keep"
    notes.touch()
    assert "Dirty" in repo(*BATCH, "cleanup", "2", check=False).stderr
    assert notes.exists()
    notes.unlink()
    excludes = prepared.parent / "ignore"
    excludes.write_text(".env\nbackups/\n.pytest_cache/\n")
    repo("git", "config", "core.excludesFile", excludes)
    for name in (".env", "backups/db.sql"):
        data = prepared / name
        data.parent.mkdir(exist_ok=True)
        data.write_text("private")
        assert "Ignored" in repo(*BATCH, "cleanup", "2", check=False).stderr
        assert data.read_text() == "private"
        data.unlink()
    cache = prepared / ".pytest_cache"
    cache.mkdir()
    (cache / "README.md").touch()
    repo(*BATCH, "cleanup", "2")
    assert not prepared.exists()


def test_audit_includes_previous_children_outside_scope(repo, tracker):
    db, save = tracker
    repo(*BATCH, "init", "--github", "2")
    db["run"] = []
    save()
    report = repo(*BATCH, "audit", check=False)
    assert report.returncode
    assert "#1" in report.stdout and "missing main verification" in report.stdout
    assert (
        "pending" in report.stdout
        and "#2" in report.stdout
        and "unresolved" in report.stdout
    )
    sha = repo("git", "rev-parse", "HEAD").stdout.strip()
    db["run"] = [
        dict(
            event="push",
            headBranch="main",
            headSha=sha,
            status="completed",
            conclusion="success",
        )
    ]
    add_closed_pages(db)
    pages = db["pulls?state=all&per_page=100"]
    pages.reverse()
    db["issues/1"]["body"] = "## Acceptance criteria\n- [x] verified"
    save()
    assert "#1 verified" in repo(*BATCH, "audit", check=False).stdout
    db["issues/2/dependencies/blocked_by"] = [[dict(number=1, state="closed")]]
    save()
    assert "Dependency #1" not in repo(*BATCH, "status").stdout
    pages[-1].append(dict(pages[-1][0], number=501))
    save()
    assert "Dependency #1 unresolved" in repo(*BATCH, "status").stdout


@pytest.mark.parametrize(
    "extra, diagnostic",
    [
        ("### Acceptance criteria", "Repeated"),
        ("#### Acceptance criteria", "Ambiguous"),
        ("- [ ] pending", "Duplicate"),
        ("- [x] ", "line 3"),
    ],
)
def test_prepare_checks_live_criteria(repo, tracker, tmp_path, extra, diagnostic):
    repo(*BATCH, "init", "--github", "1", "2")
    db, save = tracker
    issue = db["issues/2"]
    issue["body"] += "\n" + extra
    save()
    work = tmp_path / "work"
    prepare = (*BATCH, "prepare", "2", "feature", work)
    result = repo(*prepare, check=False)
    assert result.returncode and diagnostic in result.stderr
    assert "line 3" in result.stderr and not work.exists()
    assert pending_ticket(tmp_path)["stage"] == "queued"
    issue["body"] = "### Acceptance criteria\n- [ ] fixed"
    save()
    repo(*prepare)
    assert work.is_dir()


def test_prepare_refreshes_manual_blocks_and_open_prs(tmp_path, repo, tracker):
    db, save = tracker
    repo(*BATCH, "init", "2")
    path = tmp_path / "work"
    cmd = (*BATCH, "prepare", "2", "feature", path)
    db["issues/2"]["labels"] = [{"name": "needs-info"}]
    save()
    assert "needs-info" in repo(*cmd, check=False).stderr
    db["issues/2"]["labels"] = []
    db["pulls?state=all&per_page=100"][0].append(
        dict(number=15, state="open", merged_at=None)
    )
    save()
    assert "PR #15" in repo(*cmd, check=False).stderr
    assert not path.exists()


def test_reconcile_requires_pushed_branch(repo, published):
    repo("git", "push", "origin", "--delete", "feature/2-test-a-feature")
    assert "remote" in repo(*BATCH, "reconcile", "2", check=False).stderr


def test_verify_repaired_head_before_updating_pr(repo, prepared, published):
    repo(*BATCH, "reconcile", "2")
    repo(*BATCH, "record", "2", "implementing", "--note", "repair")
    repo("git", "commit", "--allow-empty", "-m", "repair", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    repo(*BATCH, "record", "2", "review", "--head", head)
    assert "ran-local" in repo(*BATCH, "verify", "2").stderr
    assert "remote" in repo(*BATCH, "reconcile", "2", check=False).stderr


@contextmanager
def running_verification(repo, tmp_path):
    make = tmp_path / "make"
    make.write_text("""#!/bin/sh
touch ../started
while [ ! -f ../released ]; do sleep 0.05; done
""")
    make.chmod(0o755)
    with ThreadPoolExecutor() as pool:
        running = pool.submit(repo, *BATCH, "verify", "2")
        try:
            deadline = time.monotonic() + 10
            while not (tmp_path / "started").exists():
                assert not running.done() and time.monotonic() < deadline
                time.sleep(0.05)
            yield
        finally:
            (tmp_path / "released").touch()
        running.result()


def test_repeat_verification_pauses_overlap(repo, overlapping_worker, tmp_path):
    with running_verification(repo, tmp_path):
        status = repo(*BATCH, "status").stdout
        assert "Pause later worker #3" in status
        assert "Pause while verification is running" in status
        assert "Run verify" not in status


@pytest.mark.parametrize("retain_attempts", [False, True])
def test_legacy_interruption_pauses_overlap(
    repo, overlapping_worker, tmp_path, retain_attempts
):
    path = tmp_path / ".git/batches/100.json"
    data = json.loads(path.read_text())
    ticket = data["tickets"][1]
    del ticket["verified"]
    if not retain_attempts:
        del ticket["attempts"]
    ticket["verification_attempt"] = "legacy-retry"
    path.write_text(json.dumps(data))
    status = repo(*BATCH, "status").stdout
    assert "Pause later worker #3" in status
    assert "Local verification legacy-retry uncertain" in status
    assert "passed" not in status
    assert "Pause and confirm checks have stopped" in status
    assert "run verify" not in status.lower()

    ticket["verified"] = ticket["head"]
    path.write_text(json.dumps(data))
    status = repo(*BATCH, "status").stdout
    assert "Local verification legacy-retry passed" in status
    assert "superseded" not in status
    assert "Next: monitor CI" in status

    (tmp_path / "gh").write_text("#!/bin/sh\nexit 1\n")
    status = repo(*BATCH, "status").stdout
    assert "Local verification legacy-retry passed" in status
    assert "unavailable" in status and "Pause" in status

    del ticket["verification_attempt"]
    path.write_text(json.dumps(data))
    status = repo(*BATCH, "status").stdout
    assert "Local verification (unknown attempt) passed" in status
    assert "superseded" not in status


def test_failed_repeat_verification_revokes_eligibility(repo, published, tmp_path):
    repo(*BATCH, "reconcile", "2")
    assert "eligible" in repo(*BATCH, "eligible", "2").stdout
    make = tmp_path / "make"
    make.write_text(
        "#!/bin/sh\nhead -c 90000 /dev/zero\necho private-error >&2\nexit 1\n"
    )
    make.chmod(0o755)
    failed = repo(*BATCH, "verify", "2", "--compact", check=False)
    assert failed.returncode and "private-error" not in failed.stderr
    assert "Verification log:" in failed.stderr and len(failed.stderr) < 1000
    assert (
        "Missing local verification"
        in repo(*BATCH, "eligible", "2", check=False).stderr
    )

    status = repo(*BATCH, "status").stdout
    assert "failed" in status and "retry verify" in status
    assert "private-error" not in status and "eligible" not in status
    attempts = json.loads(repo(*BATCH, "show").stdout)["tickets"][1]["attempts"]
    failure = attempts[-1]
    assert failure["outcome"] == "failed" and failure["ended"]
    log = Path(failure["log"])
    assert log.stat().st_size <= 65536
    assert b"private-error" in log.read_bytes() and "exit" in log.read_text()
    make.unlink()
    assert "private-error" not in repo(*BATCH, "verify", "2").stdout
    assert "eligible" in repo(*BATCH, "eligible", "2").stdout
    assert "private-error" in log.read_text()


def test_ambiguous_closed_dependency_blocks_prepare(repo, tracker, tmp_path):
    db, save = tracker
    prs = db["pulls?state=all&per_page=100"][0]
    prs.append(dict(prs[0], number=11))
    db["issues/2/dependencies/blocked_by"] = [[dict(number=1, state="closed")]]
    save()
    repo(*BATCH, "init", "--github", "2")
    result = repo(*BATCH, "prepare", "2", "feature", tmp_path / "work", check=False)
    assert "Dependency #1" in result.stderr


def test_reconcile_queued_child_landed_after_init(repo, tracker, tmp_path):
    db, save = tracker
    prs = db["pulls?state=all&per_page=100"][0]
    landed = prs.pop()
    db["issues/1"]["state"] = "open"
    save()
    repo(*BATCH, "init", "--github", "1", "2")
    prs.append(landed)
    save()
    assert "closure" in repo(*BATCH, "reconcile", "1", check=False).stderr
    db["issues/1"]["state"] = "closed"
    prs.append(dict(landed, number=11))
    save()
    assert repo(*BATCH, "reconcile", "1", check=False).returncode
    prs.pop()
    save()
    ticket = json.loads(repo(*BATCH, "reconcile", "1").stdout)["tickets"][0]
    assert (ticket["stage"], ticket["pr"]) == ("merged", 9)
    assert ticket["merge"] == landed["merge_commit_sha"]
    repo(*BATCH, "prepare", "2", "feature", tmp_path / "work")


def test_only_separate_review_records_can_approve(repo, prepared):
    record = (*BATCH, "record", "2")
    repo(*record, "review")
    run = ("--run", "55", "--pr", "5")
    both = ("--spec", "pass", "--standards", "pass")
    before = repo(*BATCH, "show").stdout
    assert repo(*record, "verifying", *run, *both, check=False).returncode
    assert repo(*record, "review", *both, check=False).returncode
    assert repo(*BATCH, "show").stdout == before
    repo(*record, "review", "--spec", "pass", "--note", "optional style")
    repo(*record, "review", "--standards", "pass")
    repo(*record, "verifying", *run)
    assert repo(*record, "merged", "--merge", "d" * 40, *both, check=False).returncode
    assert "optional style" in repo(*BATCH, "show").stdout


def test_repeated_review_decisions_leave_checkpoint_unchanged(
    repo, published, tmp_path
):
    path = tmp_path / ".git/batches/100.json"
    before = path.read_bytes()
    for flag in ("--spec", "--standards"):
        for first, last in (("blocked", "pass"), ("pass", "blocked")):
            result = repo(
                *BATCH, "record", "2", "review", flag, first, flag, last, check=False
            )
            assert result.returncode
            assert path.read_bytes() == before


@pytest.mark.parametrize("change", ["base", "head", "blocked", "repair"])
def test_review_reset_retains_history(repo, reviewed, change):
    record = (*BATCH, "record", "2")
    run = ("verifying", "--run", "55", "--pr", "5")
    repo(*BATCH, "verify", "2")
    if change == "repair":
        repo(*record, *run)
        repo(*record, "implementing", "--note", "CI failed")
        repo(*record, "review")
    elif change == "blocked":
        repo(*record, "review", "--spec", "blocked", "--note", "missing tests")
        assert repo(*record, *run, "--spec", "pass", check=False).returncode
    else:
        repo(*record, "review", "--" + change, "d" * 40)
    ticket = json.loads(repo(*BATCH, "show").stdout)["tickets"][1]
    assert "verified" not in ticket and "run" not in ticket
    assert any(event.get("verified") == reviewed for event in ticket["history"])
    repo(*record, "review", "--spec", "pass")
    assert repo(*record, *run, check=False).returncode


def test_legacy_combined_approvals_need_new_reviews(repo, published, tmp_path):
    repo(*BATCH, "reconcile", "2")
    path = tmp_path / ".git/batches/100.json"
    data = json.loads(path.read_text())
    ticket = data["tickets"][1]
    ticket["history"] = [dict(stage="verifying", standards="pass", spec="pass")]
    path.write_text(json.dumps(data))
    before = path.read_bytes()
    assert "verifying" in repo(*BATCH, "show").stdout
    assert repo(*BATCH, "eligible", "2", check=False).returncode
    assert repo(*BATCH, "reconcile", "2", check=False).returncode
    assert path.read_bytes() == before


@pytest.mark.parametrize("legacy_passes", [False, True])
def test_legacy_blocker_requires_fresh_verification(
    repo, published, tmp_path, legacy_passes
):
    path = tmp_path / ".git/batches/100.json"
    data = json.loads(path.read_text())
    ticket = data["tickets"][1]
    ticket["spec"] = "blocked"
    ticket["history"].append(dict(stage="review", spec="blocked"))
    if legacy_passes:
        db, save = published
        db["issues/100/sub_issues"].append([dict(number=3)])
        db["issues/3"] = dict(db["issues/2"], number=3)
        db["issues/3/dependencies/blocked_by"] = [[]]
        save()
        revision = dict(stage="review", base=ticket["base"], head=ticket["head"])
        ticket.update(spec="pass", stage="verifying", pr=10, run=50)
        ticket["history"].extend(
            [
                dict(revision, spec="pass"),
                dict(revision, standards="pass"),
                dict(stage="verifying", pr=10, run=50),
            ]
        )
        data["overlap"] = True
        data["tickets"].append(dict(stage="queued", issue=3, history=[]))
    path.write_text(json.dumps(data))
    if not legacy_passes:
        for decision in ("--standards", "--spec"):
            repo(*BATCH, "record", "2", "review", decision, "pass")
    before = path.read_bytes()
    commands = [("reconcile", "2")]
    if legacy_passes:
        commands.extend(
            [
                ("eligible", "2"),
                ("prepare", "3", "feature", tmp_path / "later", "--allow-overlap"),
            ]
        )
    for command in commands:
        result = repo(*BATCH, *command, check=False)
        assert "Missing local verification" in result.stderr
        assert path.read_bytes() == before
    repo(*BATCH, "verify", "2")
    current = json.loads(repo(*BATCH, "reconcile", "2").stdout)["tickets"][1]
    assert current["history"][: len(ticket["history"])] == ticket["history"]


def test_overlap_changes_and_repairs_pause_later_work(repo, tmp_path):
    repo(*BATCH, "init", "1", "2", "3")
    start = (
        "implementing",
        "--depends",
        "--branch",
        "feature",
        "--worktree",
        tmp_path,
        "--base",
        "a" * 40,
        "--head",
        "b" * 40,
    )
    first = (*BATCH, "record", "1")
    second = (*BATCH, "record", "2")
    repo(*first, *start)
    repo(*first, "review", "--spec", "pass")
    repo(*first, "review", "--standards", "pass")
    repo(*first, "verifying", "--pr", "5", "--run", "55")
    allow = "--allow-overlap"
    assert repo(*second, *start, allow, check=False).returncode
    repo(*BATCH, "overlap", "enable", "--note", "independent")
    assert repo(*second, *start, check=False).returncode
    repo(*second, *start, allow)
    edit = tmp_path / "edit"
    edit.write_text("pending")
    repo(*BATCH, "overlap", "disable")
    assert repo(*second, "review", allow, check=False).returncode
    repo(*BATCH, "overlap", "enable")
    repo(*second, "review", allow)
    repo(*first, "implementing", "--note", "failed CI")
    assert repo(*second, "review", "--spec", "pass", allow, check=False).returncode
    batch = json.loads(repo(*BATCH, "show").stdout)
    assert [t["issue"] for t in batch["tickets"]] == [1, 2, 3]
    assert [e["overlap"] for e in batch["overlap_history"]] == [True, False, True]
    assert batch["overlap_history"][0]["note"] == "independent"
    assert edit.read_text() == "pending"


def test_overlap_prepare_checks_preceding_ci(repo, published, tmp_path):
    db, save = published
    db["issues/100/sub_issues"].append([dict(number=3)])
    db["issues/3"] = dict(db["issues/2"], number=3)
    db["issues/3/dependencies/blocked_by"] = [[]]
    db["run"]["conclusion"] = "failure"
    save()
    path = tmp_path / ".git/batches/100.json"
    data = json.loads(path.read_text())
    data["tickets"].append(dict(stage="queued", issue=3, history=[]))
    path.write_text(json.dumps(data))
    repo(*BATCH, "reconcile", "2")
    repo(*BATCH, "overlap", "enable")
    work = tmp_path / "later"
    prepare = (*BATCH, "prepare", "3", "feature", work, "--allow-overlap")
    assert repo(*prepare, check=False).returncode
    assert not work.exists()
    record = (*BATCH, "record", "3", "implementing", "--allow-overlap")
    before = path.read_bytes()
    assert (
        "Pause"
        in repo(
            *record,
            "--branch",
            "feature",
            "--worktree",
            work,
            "--base",
            "a" * 40,
            "--head",
            "b" * 40,
            "--depends",
            check=False,
        ).stderr
    )
    assert path.read_bytes() == before
    db["run"].update(status="in_progress", conclusion="")
    checks = db["pr"]["statusCheckRollup"]
    checks[0].update(name="source", status="IN_PROGRESS", conclusion="")
    checks.append(
        dict(
            checks[0],
            name="browser (journeys)",
            detailsUrl=checks[0]["detailsUrl"].replace("/50/", "/51/"),
        )
    )
    save()
    assert repo(*BATCH, "reconcile", "2", check=False).returncode
    for group in ("tooling", "browser (navigation)"):
        checks[-1]["name"] = group
        save()
        assert repo(*BATCH, "reconcile", "2", check=False).returncode
    checks.pop()
    checks[0]["name"] = "browser (remaining)"
    save()
    assert json.loads(repo(*BATCH, "reconcile", "2").stdout)["tickets"][1]["run"] == 50
    assert "verify" in repo(*BATCH, "eligible", "2", check=False).stderr
    assert "prepare #3 with --allow-overlap" in repo(*BATCH, "status").stdout
    db["pr"]["reviewDecision"] = "CHANGES_REQUESTED"
    save()
    assert repo(*prepare, check=False).returncode
    assert not work.exists()
    db["pr"]["reviewDecision"] = "APPROVED"
    save()
    repo(*prepare)
    edit = work / "notes"
    edit.write_text("pending")
    before = path.read_bytes()
    checks.append(
        dict(
            checks[0],
            name="browser (journeys)",
            status="COMPLETED",
            conclusion="FAILURE",
            detailsUrl=checks[0]["detailsUrl"].replace("/500", "/501"),
        )
    )
    save()
    assert "Pause" in repo(*prepare, check=False).stderr
    assert "Pause" in repo(*record, check=False).stderr
    assert path.read_bytes() == before
    assert edit.read_text() == "pending"
    checks.pop()
    checks[0].update(name="verify", status="COMPLETED", conclusion="SUCCESS")
    db["run"].update(status="completed", conclusion="success")
    db["pr"]["reviewDecision"] = "CHANGES_REQUESTED"
    save()
    assert "Pause" in repo(*prepare, check=False).stderr
    assert "Pause" in repo(*record, check=False).stderr
    assert edit.read_text() == "pending"
    edit.unlink()
    db["pr"]["reviewDecision"] = "APPROVED"
    save()
    repo(*record)
    repo(*BATCH, "overlap", "disable", cwd=work)
    assert repo(*prepare, check=False).returncode


def test_queued_notes_and_dependencies_cannot_publish(repo):
    repo(*BATCH, "init", "1", "2")
    record = (*BATCH, "record", "2", "queued")
    before = repo(*record, "--depends", "1", "--note", "waiting").stdout
    for flag, value in (("--pr", "15"), ("--run", "18"), ("--merge", "d" * 40)):
        assert repo(*record, flag, value, check=False).returncode
        assert repo(*BATCH, "show").stdout == before


def test_record_cannot_drop_pending_dependency(repo):
    repo(*BATCH, "init", "1", "2")
    record = (*BATCH, "record", "1", "queued")
    repo(*record, "--depends", "2")
    assert repo(*record, "--depends", check=False).returncode


def test_record_respects_external_blocker_until_prepare_refreshes(
    repo, tracker, tmp_path
):
    db, save = tracker
    key = "issues/2/dependencies/blocked_by"
    db[key] = [[dict(number=99, state="open")]]
    save()
    before = repo(*BATCH, "init", "--github", "2").stdout
    record = (*BATCH, "record", "2")
    work = tmp_path / "work"
    start = (
        *record,
        "implementing",
        "--branch",
        "feature",
        "--worktree",
        work,
        "--base",
        "a" * 40,
        "--head",
        "b" * 40,
    )
    assert repo(*start, check=False).returncode
    assert repo(*start, "--depends", check=False).returncode
    assert repo(*record, "queued", "--depends", check=False).returncode
    assert repo(*BATCH, "show").stdout == before
    db[key] = [[]]
    save()
    repo(*BATCH, "prepare", "2", "feature", work)
    repo(*record, "review", "--spec", "pass")


@pytest.fixture
def publication(tmp_path, repo, reviewed, tracker):
    db, save = tracker
    db["issues/2"]["body"] = (
        "## Acceptance criteria\r\n- [ ] Ready\r\n- [ ] Tested\r\n"
        "## Follow-up\r\n- [ ] Later"
    )
    save()
    repo(*BATCH, "verify", "2")
    path = tmp_path / "evidence.json"
    path.write_text(
        json.dumps(
            dict(
                base=repo("git", "rev-parse", "origin/main").stdout.strip(),
                head=reviewed,
                summary="Feature",
                stories="OPS-08 verified",
                criteria={"Ready": "test_ready reports active", "Tested": None},
            )
        )
    )
    return (*BATCH, "publish", "2", "--evidence", path)


@pytest.fixture
def audit_closed(repo, tmp_path):
    def audit(body):
        path = tmp_path / "responses"
        db = json.loads(path.read_text())
        db["issues/100/sub_issues"] = [[{"number": 1}]]
        db["issues/100"]["body"] = HEADING + "- [ ] Ready"
        merged = db["pulls?state=all&per_page=100"][0][0]
        sha = merged["head"]["sha"]
        merged["body"] = (
            "## User story validation\n\n- OPS-08 — test_ready reports active\n\n"
            f"Reviewed {sha} against {sha}\n\n- Ready — test_ready reports active\n\nCloses #1"
        )
        db["issues/1"]["body"] = body
        db["run"] = [
            dict(
                event="push",
                headBranch="main",
                headSha=repo("git", "rev-parse", "origin/main").stdout.strip(),
                status="completed",
                conclusion="success",
            )
        ]
        path.write_text(json.dumps(db))
        return repo(*BATCH, "audit", check=False)

    return audit


@pytest.mark.parametrize("first, second", [("1.", "2."), ("-", "-")])
def test_ordered_criteria(
    repo, publication, tracker, audit_closed, tmp_path, first, second
):
    db, save = tracker
    heading = "###" if first == "1." else "##"
    prefix = (
        f"- [ ] Planning\n~~~\n{HEADING}{DONE}~~~\n{heading} Acceptance criteria\r\n"
    )
    suffix = f"\r\n{second} [X] Tested\r\n## Follow-up\n- [ ] Later"
    body = prefix + f"{first} [ ] Ready" + suffix
    db["issues/2"]["body"] = body
    save()
    pending = audit_closed(body)
    assert pending.returncode and "Ready" in pending.stdout
    assert "Planning" not in pending.stdout and "Later" not in pending.stdout
    resolve_publication(repo, publication, tmp_path)
    result = json.loads((tmp_path / "responses").read_text())["issues/2"]["body"]
    assert result == prefix + f"{first} [x] Ready" + suffix
    complete = audit_closed(result)
    assert complete.returncode == 0 and "#1 verified" in complete.stdout


HEADING = "## Acceptance criteria\n"
DONE = "- [x] Ready\n- [x] Tested\n"


def test_inline_code_cannot_hide_unchecked_criterion(
    repo, publication, tracker, audit_closed, tmp_path
):
    db, save = tracker
    body = (
        "```inline```\n\n## Acceptance criteria\n1. [ ] Real\n\n"
        "## Example\n```\n" + HEADING + DONE + "## Notes\n```\n"
    )
    db["issues/2"]["body"] = body
    save()
    publish = repo(*publication, check=False)
    audit = audit_closed(body)
    assert audit.returncode and "Real" in audit.stdout
    assert publish.returncode and "Acceptance criteria changed" in publish.stderr
    result = json.loads((tmp_path / "responses").read_text())
    assert result["issues/2"]["body"] == body and "writes" not in result


@pytest.mark.parametrize(
    "cases",
    [
        [
            ("missing-section", DONE, "Missing"),
            (
                "unicode-heading",
                "## Acceptance criteria\u2028\n" + DONE,
                "heading on line 1",
            ),
            ("indented-fence", "    ~~~\n" + HEADING + DONE + "~~~", "fence on line 1"),
            (
                "list-fence",
                "- ```\n  short example\n  ```\n\n" + HEADING + "1. [ ] Real\n\n"
                "## Example\n```\n" + HEADING + DONE + "## Notes\n```",
                "fence on line 1",
            ),
        ],
        [
            (
                "unicode-close",
                "```markdown\nexample\u2028```\n" + HEADING + DONE + "## Notes\n```",
                "Missing",
            ),
            ("backticks", "```markdown\n" + HEADING + DONE + "```", "Missing"),
            ("short-close", "~~~~\n~~~\n" + HEADING + DONE + "~~~~", "Missing"),
            ("fenced-item", HEADING + "~~~\n" + DONE + "~~~", "line 2"),
        ],
        [
            ("empty", HEADING + "\n## Notes\n" + DONE, "Empty"),
            ("repeated", HEADING + DONE + HEADING, "Repeated"),
            (
                "ambiguous",
                HEADING + DONE + "### Acceptance Criteria\n- [ ] More",
                "heading",
            ),
            ("duplicate", HEADING + DONE + "- [ ] Ready", "Duplicate"),
        ],
        [
            ("blank", HEADING + DONE + "- [x]  ", "line 4"),
            ("invalid-heading", HEADING + DONE + "#invalid\n- [ ] Hidden", "line 4"),
            (
                "nested-heading",
                HEADING + DONE + "  ## Nested\n- [ ] Hidden",
                "heading on line 4",
            ),
            ("continuation", HEADING + DONE + "continued text", "line 4"),
        ],
    ],
    ids=["opening", "fences", "sections", "items"],
)
def test_invalid_criteria(repo, publication, audit_closed, tmp_path, cases, subtests):
    batch = tmp_path / ".git/batches/100.json"
    verified = batch.read_bytes()
    responses = tmp_path / "responses"
    original = responses.read_text()
    for name, body, diagnostic in cases:
        with subtests.test(case=name):
            batch.write_bytes(verified)
            db = json.loads(original)
            db["issues/2"]["body"] = body
            responses.write_text(json.dumps(db))
            publish = repo(*publication, check=False)
            after_publish = batch.read_bytes()
            audit = audit_closed(body)
            assert audit.returncode and diagnostic in audit.stdout
            assert publish.returncode and diagnostic in publish.stderr
            result = json.loads(responses.read_text())
            assert result["issues/2"]["body"] == result["issues/1"]["body"] == body
            assert "writes" not in result
            assert after_publish == batch.read_bytes() == verified


def test_complete_criteria_still_require_order_and_verified_merge(
    repo, publication, tracker, audit_closed, tmp_path
):
    db, save = tracker
    body = HEADING + DONE
    db["issues/2"]["body"] = body
    save()
    evidence = publication[-1]
    report = json.loads(evidence.read_text())
    report["criteria"] = {"Tested": "test run", "Ready": "ready check"}
    evidence.write_text(json.dumps(report))
    publish = repo(*publication, check=False)
    assert publish.returncode and "Acceptance criteria changed" in publish.stderr
    path = tmp_path / "responses"
    result = json.loads(path.read_text())
    assert result["issues/2"]["body"] == body and "writes" not in result

    assert audit_closed(body).returncode == 0
    db = json.loads(path.read_text())
    issue = db["issues/1"]
    prs = db["pulls?state=all&per_page=100"][0]

    def expect_gap(reason):
        path.write_text(json.dumps(db))
        audit = repo(*BATCH, "audit", check=False)
        assert audit.returncode and reason in audit.stdout

    issue["state"] = "open"
    expect_gap("unresolved")
    issue["state"] = "closed"
    prs.append(dict(prs[0], number=11))
    expect_gap("unresolved")
    prs.pop()
    db["run"][0]["headSha"] = "b" * 40
    expect_gap("missing main verification")
    db["run"] = []
    expect_gap("missing main verification")


def test_partial_publication(repo, publication, tmp_path, reviewed):
    resolve_publication(repo, publication, tmp_path)
    repo(*publication)
    db = json.loads((tmp_path / "responses").read_text())
    assert db["writes"] == ["pulls"]
    body = latest_pr(db)["body"]
    assert "Closes" not in body
    assert "User story validation" in body and "OPS-08 verified" in body
    assert reviewed in body and "test_ready reports active" in body and "Gap" in body
    assert db["issues/2"]["body"].endswith(
        "- [x] Ready\r\n- [ ] Tested\r\n## Follow-up\r\n- [ ] Later"
    )


def assert_publish_recovery(repo):
    status = repo(*BATCH, "status").stdout
    assert "reconcile PR" not in status
    action = status.split("Next: ")[-1]
    assert (
        "drift" in action and "resume publish" in action and "same evidence" in action
    )


@pytest.fixture
def interrupted_publication(repo, publication, tmp_path):
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    db["drop"] = "pulls"
    path.write_text(json.dumps(db))
    assert repo(*publication, check=False).returncode
    assert_publish_recovery(repo)


@pytest.mark.parametrize("field", ["pending_base", "verified", "spec"])
def test_pending_publication_missing_proof(
    repo, interrupted_publication, tmp_path, field
):
    checkpoint = tmp_path / ".git/batches/100.json"
    batch = json.loads(checkpoint.read_text())
    del batch["tickets"][1][field]
    checkpoint.write_text(json.dumps(batch))
    assert "fresh evidence" in repo(*BATCH, "status").stdout.split("Next: ")[-1]
    assert "stale" in repo(*BATCH, "compare", "2").stdout


def test_pending_publication_after_revision_change(
    repo, interrupted_publication, prepared
):
    repo("git", "commit", "--allow-empty", "-m", "repair", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    repo(*BATCH, "record", "2", "implementing", "--head", head)
    action = repo(*BATCH, "status").stdout.split("Next: ")[-1]
    assert "same evidence" not in action
    assert "stale" in repo(*BATCH, "compare", "2").stdout
    assert (
        "reviews" in action and "verification" in action and "fresh evidence" in action
    )


def guarded_target(repo, publication, tmp_path, resource):
    path = tmp_path / "responses"
    if resource == "pulls":
        resolve_publication(repo, publication, tmp_path)
        report = json.loads(publication[-1].read_text())
        report["summary"] = "Updated feature"
        publication[-1].write_text(json.dumps(report))
    db = json.loads(path.read_text())
    target = "issues/2" if resource == "issues" else "pulls/10"
    return path, db, target


def guarded_publication(publication, resource):
    # The substitute provides a real compare-and-swap in its write operation.
    # No production GitHub endpoint is configured for body replacement.
    adapter = f"""
import sys
sys.path.insert(0, {str(ROOT / "scripts")!r})
import batch
import batch_publish

def replace(path, original, proposed):
    batch_publish.write("PATCH", path, expected=original, body=proposed)

batch.main(body_guards={{{resource!r}: replace}})
"""
    return ("python3", "-c", adapter, *publication[2:])


@pytest.mark.parametrize("resource", ["issues", "pulls"])
def test_guarded_update_lost_response(repo, publication, tmp_path, resource):
    path, db, target = guarded_target(repo, publication, tmp_path, resource)
    db["drop"] = target
    path.write_text(json.dumps(db))
    command = guarded_publication(publication, resource)
    assert repo(*command, check=False).returncode
    applied = json.loads(path.read_text())
    assert applied["writes"] == ["pulls", target]
    assert pending_ticket(tmp_path)["pending_body"]
    repo(*command)
    assert "pending_body" not in pending_ticket(tmp_path)
    assert json.loads(path.read_text()) == applied


@pytest.mark.parametrize("resource", ["issues", "pulls"])
def test_guarded_update_preserves_edit(repo, publication, tmp_path, resource):
    path, db, target = guarded_target(repo, publication, tmp_path, resource)
    db["edit_at_write"] = target
    path.write_text(json.dumps(db))
    command = guarded_publication(publication, resource)
    result = repo(*command, check=False)
    assert result.returncode and "Body changed" in result.stderr
    remote = json.loads(path.read_text())
    assert remote["writes"] == ["pulls"]
    edited = remote["issues/2"] if resource == "issues" else latest_pr(remote)
    assert edited["body"].endswith("Contributor edit")
    assert pending_ticket(tmp_path)["pending_body"]
    assert "publication" in repo(*BATCH, "eligible", "2", check=False).stderr
    assert repo(*command, check=False).returncode
    assert json.loads(path.read_text()) == remote


def test_only_guarded_resource_is_written(repo, publication, tmp_path):
    resolve_publication(repo, publication, tmp_path)
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    path = tmp_path / "responses"
    issue = json.loads(path.read_text())["issues/2"]
    command = guarded_publication(publication, "pulls")
    assert "manual" in repo(*command, check=False).stderr
    remote = json.loads(path.read_text())
    assert remote["issues/2"] == issue
    assert remote["writes"] == ["pulls", "pulls/10"]
    output = repo(*BATCH, "compare", "2").stdout
    assert "Issue #2: unchanged" in output and "PR #10: already applied" in output
    assert "Manual run returned 200" in output
    repo(*guarded_publication(publication, "issues"))
    assert json.loads(path.read_text())["writes"] == ["pulls", "pulls/10", "issues/2"]


def test_compare_after_lost_create(repo, interrupted_publication, tmp_path):
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    issue = db["issues/2"]
    original = issue["body"]
    issue["body"] += "\r\nContributor note"
    path.write_text(json.dumps(db))
    before = pending_ticket(tmp_path)
    output = repo(*BATCH, "compare", "2").stdout
    assert "Issue #2: changed" in output and "PR #10: already applied" in output
    assert "+- [x] Ready" in output and "+Contributor note" in output
    folder = Path(output.split("Files: ")[1].splitlines()[0])
    assert (folder / "issue.original.md").read_bytes() == original.encode()
    assert (folder / "issue.proposed.md").read_bytes() == original.replace(
        "[ ] Ready", "[x] Ready"
    ).encode()
    assert (folder / "issue.live.md").read_bytes() == issue["body"].encode()
    assert (folder / "pr.proposed.md").read_text() == latest_pr(db)["body"]
    assert not (folder / "pr.original.md").exists()
    assert pending_ticket(tmp_path) == before
    assert json.loads(path.read_text()) == db


def test_resume_writes_with_human_edits(
    repo, publication, tmp_path, interrupted_publication
):
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    assert "[ ] Ready" in db["issues/2"]["body"]
    db["issues/2"]["body"] += "\r\nA human note"
    path.write_text(json.dumps(db))
    assert repo(*publication, check=False).returncode
    assert_publish_recovery(repo)
    assert json.loads(path.read_text()) == db
    db["issues/2"]["body"] = db["issues/2"]["body"].replace("[ ] Ready", "[x] Ready")
    path.write_text(json.dumps(db))
    repo(*publication)
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    db = json.loads(path.read_text())
    assert db["issues/2"]["body"].endswith("A human note")
    assert repo(*publication, check=False).returncode
    assert_publish_recovery(repo)
    db = json.loads(path.read_text())
    pending = pending_ticket(tmp_path)
    assert "Closes #2" in pending["pending_body"]
    latest_pr(db)["body"] = pending["pending_body"]
    db["issues/2"]["body"] = pending["pending_issue"]
    db["drop"] = None
    path.write_text(json.dumps(db))
    repo(*publication)
    db = json.loads(path.read_text())
    assert db["writes"] == ["pulls"]
    assert "[x] Tested" in db["issues/2"]["body"]
    latest_pr(db)["body"] += "Human edit"
    path.write_text(json.dumps(db))
    assert "PR" in repo(*publication, check=False).stderr
    assert json.loads(path.read_text()) == db


def test_conflicting_publication(repo, publication, tmp_path):
    resolve_publication(repo, publication, tmp_path)
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    pr = latest_pr(db)
    issue = db["issues/2"]
    report = json.loads(publication[-1].read_text())
    for obj, key, value in [
        (pr, "number", 19),
        (pr, "title", "Renamed"),
        (pr, "state", "closed"),
        (pr["head"], "sha", "a" * 40),
        (pr["head"]["repo"], "full_name", "fork/chan-flex"),
        (pr["base"], "ref", "other"),
        (issue, "body", issue["body"].replace("Ready", "Changed")),
        (issue, "body", issue["body"].replace("[x]", "[ ]")),
        (report, "summary", "Fixes #2"),
        (report, "stories", ""),
        (report, "head", "b" * 40),
        (report, "base", "c" * 40),
    ]:
        old = obj[key]
        obj[key] = value
        publication[-1].write_text(json.dumps(report))
        path.write_text(json.dumps(db))
        assert repo(*publication, check=False).returncode, key
        assert json.loads(path.read_text()) == db
        obj[key] = old


def test_delayed_ci_and_lost_merge(repo, publication, tmp_path, reviewed):
    path = tmp_path / "responses"
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    resolve_publication(repo, publication, tmp_path)
    db = json.loads(path.read_text())
    db["pr"] = dict(
        number=10,
        state="OPEN",
        headRefOid=reviewed,
        headRefName="feature/2-test-a-feature",
        isCrossRepository=False,
        baseRefName="main",
        reviewDecision="",
        mergeable="MERGEABLE",
        mergeStateStatus="CLEAN",
        statusCheckRollup=[],
    )
    path.write_text(json.dumps(db))
    reconcile = (*BATCH, "reconcile", "2")
    assert "CI" in repo(*reconcile, check=False).stderr
    repo(*publication)
    db["pr"]["statusCheckRollup"].append(
        dict(
            name="verify",
            status="COMPLETED",
            conclusion="SUCCESS",
            detailsUrl="https://github.com/chanpa/chan-flex/actions/runs/50/job/500",
        )
    )
    db["run"] = dict(
        databaseId=50,
        event="pull_request",
        workflowName="CI",
        headSha="0" * 40,
        status="completed",
        conclusion="success",
    )
    path.write_text(json.dumps(db))
    assert "CI run mismatch" in repo(*reconcile, check=False).stderr
    db["run"]["headSha"] = reviewed
    nodes = [dict(isResolved=False)]
    db["graphql"] = [
        {"data": {"repository": {"pullRequest": {"reviewThreads": {"nodes": nodes}}}}}
    ]
    db["drop"] = "pulls/10/merge"
    path.write_text(json.dumps(db))
    repo(*reconcile)
    repo(*reconcile)
    merge = (*BATCH, "merge", "2", "--head", reviewed)
    assert repo(*merge, check=False).returncode
    merge += ("--authorize-merge",)
    assert "unresolved" in repo(*merge, check=False).stderr
    nodes.clear()
    db["edit"] = dict(after="graphql", issue=False, body="Human edit")
    path.write_text(json.dumps(db))
    assert "PR changed" in repo(*merge, check=False).stderr
    assert json.loads(path.read_text())["writes"] == ["pulls"]
    del db["edit"]
    path.write_text(json.dumps(db))
    assert repo(*merge, "--head", "0" * 40, check=False).returncode
    assert json.loads(path.read_text()) == db
    assert repo(*merge, check=False).returncode
    assert json.loads(repo(*merge).stdout)["tickets"][1]["stage"] == "merged"
    assert json.loads(path.read_text())["writes"] == [
        "pulls",
        "pulls/10/merge",
    ]


def test_repair_after_lost_push(repo, publication, tmp_path, prepared):
    import shutil

    wrapper = tmp_path / "git"
    wrapper.write_text(f"""#!/bin/sh
{shutil.which("git")} "$@" || exit $?
if [ "$1" = push ]; then exit 1; fi
""")
    wrapper.chmod(0o755)
    assert repo(*publication, check=False).returncode
    wrapper.unlink()
    repo("git", "commit", "--allow-empty", "-m", "repair", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    repo(*BATCH, "record", "2", "review", "--head", head)
    assert "reviews" in repo(*publication, check=False).stderr
    repo(*BATCH, "record", "2", "review", "--spec", "pass")
    repo(*BATCH, "record", "2", "review", "--standards", "pass")
    assert "revision" in repo(*publication, check=False).stderr
    repo(*BATCH, "verify", "2")
    report = json.loads(publication[-1].read_text())
    report["head"] = head
    publication[-1].write_text(json.dumps(report))
    wrapper.write_text(f"""#!/bin/sh
if [ "$1" = push ]; then exit 1; fi
exec {shutil.which("git")} "$@"
""")
    wrapper.chmod(0o755)
    assert repo(*publication, check=False).returncode
    wrapper.unlink()
    resolve_publication(repo, publication, tmp_path)
    db = json.loads((tmp_path / "responses").read_text())
    assert db["writes"] == ["pulls"]
    assert latest_pr(db)["head"]["sha"] == head


def test_unknown_remote_branch(repo, publication, reviewed, tmp_path):
    repo("git", "push", "origin", reviewed + ":refs/heads/feature/2-test-a-feature")
    assert "remote branch" in repo(*publication, check=False).stderr
    assert "writes" not in json.loads((tmp_path / "responses").read_text())


def test_repaired_head_requires_fresh_publication(
    repo, publication, tmp_path, prepared
):
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    resolve_publication(repo, publication, tmp_path)
    repo("git", "commit", "--allow-empty", "-m", "repair", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    repo(*BATCH, "record", "2", "review", "--head", head)
    repo(*BATCH, "record", "2", "review", "--spec", "pass")
    repo(*BATCH, "record", "2", "review", "--standards", "pass")
    repo(*BATCH, "verify", "2")
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    pr = latest_pr(db)
    repo("git", "push", "origin", pr["head"]["ref"], cwd=prepared)
    pr["head"]["sha"] = head
    green_ci(db, head, pr["head"]["ref"])
    path.write_text(json.dumps(db))
    repo(*BATCH, "reconcile", "2")
    assert "publication" in repo(*BATCH, "eligible", "2", check=False).stderr
    merge = (*BATCH, "merge", "2", "--head", head, "--authorize-merge")
    assert "publication" in repo(*merge, check=False).stderr
    assert json.loads(path.read_text()) == db
    report["head"] = head
    publication[-1].write_text(json.dumps(report))
    resolve_publication(repo, publication, tmp_path)
    repo(*BATCH, "eligible", "2")

    # Advancing main to the previous commit keeps this PR head integrated.
    base = repo("git", "rev-parse", head + "^").stdout.strip()
    repo("git", "push", "origin", base + ":refs/heads/main")
    repo(*BATCH, "record", "2", "implementing", "--base", base)
    repo(*BATCH, "record", "2", "review", "--spec", "pass")
    assert "Standards" in repo(*BATCH, "status").stdout.split("Next: ")[-1]
    repo(*BATCH, "record", "2", "review", "--standards", "pass")
    assert "verify" in repo(*BATCH, "status").stdout.split("Next: ")[-1]
    repo(*BATCH, "verify", "2")
    assert "publish" in repo(*BATCH, "status").stdout.split("Next: ")[-1]
    reconcile = (*BATCH, "reconcile", "2")
    assert "CI" in repo(*reconcile, check=False).stderr
    assert "publication" in repo(*BATCH, "eligible", "2", check=False).stderr
    assert "publication" in repo(*merge, check=False).stderr
    old_base = report["base"]
    report["base"] = base
    publication[-1].write_text(json.dumps(report))
    resolve_publication(repo, publication, tmp_path)
    assert "CI" in repo(*reconcile, check=False).stderr
    assert repo(*BATCH, "eligible", "2", check=False).returncode
    assert repo(*merge, check=False).returncode

    db = json.loads(path.read_text())
    db["run"]["databaseId"] = 51
    job = db["pr"]["statusCheckRollup"][0]
    job["detailsUrl"] = "https://github.com/chanpa/chan-flex/actions/runs/51/job/510"
    db["actions/runs/51"] = dict(pull_requests=[])
    path.write_text(json.dumps(db))
    assert "CI" in repo(*reconcile, check=False).stderr
    association = dict(number=10, head=dict(sha=head), base=dict(sha=old_base))
    db["actions/runs/51"]["pull_requests"].append(association)
    path.write_text(json.dumps(db))
    assert "CI" in repo(*reconcile, check=False).stderr
    db["run"]["databaseId"] = 52
    job["detailsUrl"] = "https://github.com/chanpa/chan-flex/actions/runs/52/job/520"
    db["actions/runs/52"] = dict(pull_requests=[dict(association, base=dict(sha=base))])
    path.write_text(json.dumps(db))
    repo(*reconcile)
    repo(*BATCH, "eligible", "2")


def test_partial_publication_discovers_ci_only(repo, publication, tmp_path, reviewed):
    resolve_publication(repo, publication, tmp_path)
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    pr = latest_pr(db)
    green_ci(db, reviewed, pr["head"]["ref"])
    path.write_text(json.dumps(db))
    reconcile = (*BATCH, "reconcile", "2")
    ticket = json.loads(repo(*reconcile).stdout)["tickets"][1]
    assert (ticket["pr"], ticket["run"]) == (10, 50)
    report, action = repo(*BATCH, "status").stdout.split("Next: ")
    assert "CI 50 success" in report and "missing evidence" in report
    assert "fill" in action and "publish" in action
    assert "publication" in repo(*BATCH, "eligible", "2", check=False).stderr
    merge = (*BATCH, "merge", "2", "--head", reviewed, "--authorize-merge")
    assert "publication" in repo(*merge, check=False).stderr
    assert json.loads(path.read_text()) == db
    db["issues/100/sub_issues"].append([dict(number=3)])
    db["issues/3"] = dict(db["issues/2"], number=3)
    db["issues/3/dependencies/blocked_by"] = [[]]
    path.write_text(json.dumps(db))
    checkpoint = tmp_path / ".git/batches/100.json"
    batch = json.loads(checkpoint.read_text())
    batch["tickets"].append(dict(stage="queued", issue=3, history=[]))
    checkpoint.write_text(json.dumps(batch))
    repo(*BATCH, "overlap", "enable")
    prepare = (*BATCH, "prepare", "3", "feature", tmp_path / "later", "--allow-overlap")
    assert "publication" in repo(*prepare, check=False).stderr
    issue = db["issues/2"]
    body = issue["body"]
    issue["body"] = body.replace("[x]", "[ ]")
    path.write_text(json.dumps(db))
    assert "Criterion" in repo(*reconcile, check=False).stderr
    issue["body"] = body
    pr["body"] += "Human edit"
    path.write_text(json.dumps(db))
    assert repo(*reconcile, check=False).returncode


def test_publication_drift_blocks_ci_eligibility_and_overlap(
    repo, publication, tmp_path, reviewed
):
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    resolve_publication(repo, publication, tmp_path)
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    pr = latest_pr(db)
    green_ci(db, reviewed, pr["head"]["ref"])
    issue = db["issues/2"]
    issue["body"] += "\r\nA human note"
    db["issues/100/sub_issues"].append([dict(number=3)])
    db["issues/3"] = dict(issue, number=3)
    db["issues/3/dependencies/blocked_by"] = [[]]
    path.write_text(json.dumps(db))
    repo(*BATCH, "reconcile", "2")
    repo(*BATCH, "eligible", "2")
    checkpoint = tmp_path / ".git/batches/100.json"
    batch = json.loads(checkpoint.read_text())
    batch["tickets"].append(dict(stage="queued", issue=3, history=[]))
    checkpoint.write_text(json.dumps(batch))
    repo(*BATCH, "overlap", "enable")
    for obj, key, value, error in [
        (pr, "body", "Closes #2", "PR"),
        (pr, "title", "Renamed", "PR"),
        (db["pr"], "number", 19, "PR"),
        (pr["head"]["repo"], "full_name", "fork/chan-flex", "PR"),
        (issue, "body", issue["body"].replace("Ready", "Changed"), "criteria"),
        (issue, "body", issue["body"].replace("[x]", "[ ]"), "Criterion"),
        (issue, "state", "closed", "Issue closed"),
    ]:
        old = obj[key]
        obj[key] = value
        path.write_text(json.dumps(db))
        for command in [
            ("reconcile", "2"),
            ("eligible", "2"),
            ("prepare", "3", "feature", tmp_path / "later", "--allow-overlap"),
        ]:
            result = repo(*BATCH, *command, check=False)
            assert result.returncode and error in result.stderr, (key, command, result)
        assert json.loads(path.read_text()) == db
        obj[key] = old


def test_pending_publication_blocks_reconciliation(
    repo, publication, tmp_path, reviewed
):
    path = tmp_path / "responses"
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    assert repo(*publication, check=False).returncode
    assert_publish_recovery(repo)
    db = json.loads(path.read_text())
    pr = latest_pr(db)
    green_ci(db, reviewed, pr["head"]["ref"])
    path.write_text(json.dumps(db))
    assert "publication" in repo(*BATCH, "reconcile", "2", check=False).stderr
    db["issues/2"]["body"] = pending_ticket(tmp_path)["pending_issue"]
    path.write_text(json.dumps(db))
    repo(*publication)
    repo(*BATCH, "reconcile", "2")
    assert json.loads(path.read_text()) == db


def test_inspection_serial_and_stale(repo, tracker, prepared, tmp_path):
    db, save = tracker
    db["issues/2"]["assignees"] = [{"login": "alex"}]
    save()
    checkpoint = tmp_path / ".git/batches/100.json"
    before = checkpoint.read_bytes()
    lock = checkpoint.with_suffix(".lock")
    lock.unlink()
    status = repo(*BATCH, "status", cwd=prepared).stdout
    assert "Worker #2" in status and "alex" in status and "Pause" in status
    assert "pending" not in status and "history" not in status
    repo("git", "commit", "--allow-empty", "-m", "move")
    repo("git", "push", "origin", "main")
    status = repo(*BATCH, "status").stdout
    assert "stale" in status and "main" in status
    del db["issues/2"]
    save()
    status = repo(*BATCH, "status").stdout
    assert "unavailable" in status and "Pause" in status
    assert checkpoint.read_bytes() == before and not lock.exists()


def test_inspection_scoped_handoff(repo, tracker, tmp_path):
    db, save = tracker
    db["issues/1"]["body"] = "unrelated"
    db["issues/2"]["body"] = "Preserve OPS-03 and OPS-08\n" + HEADING + DONE
    db["issues/2/dependencies/blocked_by"] = [[dict(number=1, state="closed")]]
    save()
    repo(*BATCH, "init", "--github", "1", "2")
    work = tmp_path / "work"
    repo(*BATCH, "prepare", "2", "feature", work)
    repo(*BATCH, "record", "2", "implementing", "--note", "recover edits")
    main = repo("git", "rev-parse", "origin/main").stdout.strip()
    cmd = (*BATCH, "handoff", "2", "--shared", "hold docs")
    prompt = repo(*cmd).stdout
    for value in (
        str(work),
        "feature/2-test-a-feature",
        main,
        "issues/2",
        "issues/100",
        "OPS-03",
        "OPS-08",
        "issues/1\n",
        "hold docs",
        "recover edits",
        "implement-spec",
        "#2 only",
        "fresh",
        ":tdd",
        "merger",
        "code-review",
        "repair diff",
        "follow-ups",
        "focused tests",
        "reports 2",
        "summary 2",
        "standards.md",
        "spec.md",
        "evidence.json",
        "Standards",
        "Spec",
        "coordinator",
        "pushes",
        "closure",
        "merging",
    ):
        assert value in prompt
    assert "unrelated" not in prompt
    assert repo(*cmd, cwd=work).stdout == prompt
    assert repo(*BATCH, "handoff", "1", check=False).returncode


def test_inspection_overlap_and_failed_checks(repo, published, tmp_path):
    db, save = published
    db["issues/100/sub_issues"].append([dict(number=3), dict(number=4)])
    for number in (3, 4):
        db[f"issues/{number}"] = dict(db["issues/2"], number=number)
        db[f"issues/{number}/dependencies/blocked_by"] = [[]]
    save()
    path = tmp_path / ".git/batches/100.json"
    data = json.loads(path.read_text())
    for number in (3, 4):
        data["tickets"].append(dict(stage="queued", issue=number, history=[]))
    path.write_text(json.dumps(data))
    repo(*BATCH, "reconcile", "2")
    repo(*BATCH, "overlap", "enable")
    repo(*BATCH, "prepare", "3", "feature", tmp_path / "later", "--allow-overlap")
    before = path.read_bytes()
    fetch = tmp_path / ".git/FETCH_HEAD"
    fetch.unlink(missing_ok=True)
    status = repo(*BATCH, "status").stdout
    for value in (
        "Worker #3",
        "PR #10",
        "Queued #4",
        "standards=pass",
        "spec=pass",
        "CI 50 success",
    ):
        assert value in status
    (tmp_path / "later" / "draft").write_text("editing")
    status = repo(*BATCH, "status").stdout
    assert "Dirty worktree" in status and "eligible" in status.split("Next: ")[-1]
    later = repo(*BATCH, "handoff", "3", "--stories", "OPS-08").stdout
    assert "Pause later worker #3" in later and "Dirty worktree" in later
    assert "Resume #3" not in later
    db["pr"]["statusCheckRollup"][0]["conclusion"] = "FAILURE"
    save()
    status = repo(*BATCH, "status").stdout
    assert "Pause" in status and "verify" in status and "FAILURE" in status
    assert "CI 50 success" not in status
    assert not fetch.exists() and path.read_bytes() == before

    repo(*BATCH, "record", "2", "implementing")
    status = repo(*BATCH, "status").stdout
    assert "Paused #3" in status and "Worker #3" not in status
    assert "Next: repair #2" in status
    repair = repo(*BATCH, "handoff", "2", "--stories", "OPS-08").stdout
    assert "Next: repair #2" in repair and "Pause and reconcile" not in repair
    later = repo(*BATCH, "handoff", "3", "--stories", "OPS-08").stdout
    assert "Pause later worker #3" in later and "Next: repair #2" in later
    before = workflow_state(repo, tmp_path)
    result = repo(
        *BATCH,
        "prepare",
        "3",
        "feature",
        tmp_path / "later",
        "--allow-overlap",
        check=False,
    )
    assert result.returncode and "Wait for earlier tickets" in result.stderr
    assert workflow_state(repo, tmp_path) == before
    assert (tmp_path / "later" / "draft").read_text() == "editing"
    repo(*BATCH, "prepare", "2", "feature", tmp_path / "work")
    assert workflow_state(repo, tmp_path) == before


def test_inspection_pauses_handoff_on_moved_main(repo, prepared):
    repo("git", "commit", "--allow-empty", "-m", "advance")
    repo("git", "push", "origin", "main")
    handoff = repo(*BATCH, "handoff", "2", "--stories", "OPS-08").stdout
    assert "stale" in handoff and "Pause" in handoff
    assert "OPS-08" in handoff and "origin/main" in handoff


def test_inspection_reports_changed_dependencies(repo, prepared, tracker):
    db, save = tracker
    db["issues/2/dependencies/blocked_by"] = [[dict(number=1, state="closed")]]
    save()
    output = repo(*BATCH, "handoff", "2").stdout
    assert "issues/1" in output and "stale" in output and "Pause" in output


def test_inspection_next_action_tracks_review_gates(repo, prepared):
    def action():
        return repo(*BATCH, "status").stdout.split("Next: ")[-1]

    assert "implement" in action()
    repo(*BATCH, "record", "2", "review")
    assert "review" in action()


def test_inspection_during_verification(repo, reviewed, tmp_path):
    make = tmp_path / "make"
    make.write_text(f'#!/bin/sh\npython3 "{ROOT}/scripts/batch.py" 100 status\n')
    make.chmod(0o755)
    output = repo(*BATCH, "verify", "2").stderr
    action = output.split("Next: ")[-1]
    assert "Pause" in action and "stopped" in action and "verify" in action


def test_inspection_next_action_after_reviews(repo, reviewed):
    assert "verify" in repo(*BATCH, "status").stdout.split("Next: ")[-1]
    repo(*BATCH, "verify", "2")
    assert "publish" in repo(*BATCH, "status").stdout.split("Next: ")[-1]


def test_inspection_before_reconciliation(repo, publication, tmp_path, reviewed):
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    resolve_publication(repo, publication, tmp_path)
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    pr = latest_pr(db)
    green_ci(db, reviewed, pr["head"]["ref"])
    path.write_text(json.dumps(db))
    status = repo(*BATCH, "status").stdout
    assert "CI 50 success" in status and "Next: reconcile" in status
    db["pr"]["statusCheckRollup"][0]["conclusion"] = "FAILURE"
    path.write_text(json.dumps(db))
    status = repo(*BATCH, "status").stdout
    assert "FAILURE" in status and "Pause" in status
    pr["body"] = "Closes #2"
    path.write_text(json.dumps(db))
    status = repo(*BATCH, "status").stdout
    assert "PR changed" in status and "Pause" in status


def resolve_publication(repo, publication, tmp_path):
    result = repo(*publication, check=False)
    assert result.returncode and "manual" in result.stderr
    pending = pending_ticket(tmp_path)
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    assert db["issues/2"]["body"] == pending["original_issue"]
    db["issues/2"]["body"] = pending["pending_issue"]
    if pending["original_pr"]:
        pr = latest_pr(db)
        assert pr["body"] == pending["original_pr"]
        pr["body"] = pending["pending_body"]
    path.write_text(json.dumps(db))
    repo(*publication)
    assert json.loads(path.read_text()) == db


def pending_ticket(tmp_path):
    return json.loads((tmp_path / ".git/batches/100.json").read_text())["tickets"][1]


@pytest.mark.parametrize("change", ["note", "criterion", "add", "remove"])
def test_issue_edit_during_publication(repo, publication, tracker, tmp_path, change):
    db, save = tracker
    original = db["issues/2"]["body"]
    edited = {
        "note": original + " Note",
        "criterion": original.replace("Ready", "Changed"),
        "add": original.replace("## Follow-up", "- [ ] New\r\n## Follow-up"),
        "remove": original.replace("- [ ] Tested\r\n", ""),
    }[change]
    db["edit"] = dict(after="issues/2", issue=True, body=edited)
    save()
    result = repo(*publication, check=False)
    remote = json.loads((tmp_path / "responses").read_text())
    assert remote["issues/2"]["body"] == edited
    assert remote["writes"] == ["pulls"]
    assert result.returncode and "manual" in result.stderr
    assert "Issue changed." in result.stderr
    pending = pending_ticket(tmp_path)
    assert pending["original_issue"] == original
    assert pending["pending_issue"] == original.replace("[ ] Ready", "[x] Ready")
    assert "evidence_head" not in pending
    assert "publication" in repo(*BATCH, "eligible", "2", check=False).stderr
    retry = repo(*publication, check=False)
    assert retry.returncode and "changed" in retry.stderr
    assert pending_ticket(tmp_path)["original_issue"] == original
    path = tmp_path / "responses"
    assert json.loads(path.read_text()) == remote
    if change == "note":
        remote["issues/2"]["body"] = edited.replace("[ ] Ready", "[x] Ready")
        path.write_text(json.dumps(remote))
        repo(*publication)
        assert "pending_body" not in pending_ticket(tmp_path)
        assert json.loads(path.read_text()) == remote
        return

    report = json.loads(publication[-1].read_text())
    criteria = report["criteria"]
    if change == "add":
        criteria["New"] = "New check passed"
    elif change == "remove":
        del criteria["Tested"]
    else:
        report["criteria"] = {"Changed": "Rechecked", "Tested": None}
    publication[-1].write_text(json.dumps(report))
    remote["issues/2"]["body"] = edited.replace("[ ] Ready", "[x] Ready").replace(
        "[ ] New", "[x] New"
    )
    path.write_text(json.dumps(remote))
    resolve_publication(repo, publication, tmp_path)
    completed = pending_ticket(tmp_path)
    assert completed["criteria"] == report["criteria"]
    assert "pending_body" not in completed
    assert json.loads(path.read_text())["writes"] == ["pulls"]


@pytest.mark.parametrize("timing", ["during", "before", "lost"])
def test_pr_edit_during_publication(
    repo, publication, tracker, tmp_path, reviewed, timing
):
    db, save = tracker
    db["issues/2"]["body"] = HEADING + DONE
    if timing == "lost":
        db["drop"] = "pulls"
    save()
    if timing == "lost":
        assert repo(*publication, check=False).returncode
    else:
        repo(*publication)
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    pulls = "pulls?state=open&per_page=100"
    original = latest_pr(db)["body"]
    edited = "Contributor note " + original
    if timing == "during":
        db["edit"] = dict(after=pulls, issue=False, body=edited, skip=1)
    else:
        latest_pr(db)["body"] = edited
    report = json.loads(publication[-1].read_text())
    report["criteria"]["Tested"] = "Manual run returned 200"
    publication[-1].write_text(json.dumps(report))
    path.write_text(json.dumps(db))
    result = repo(*publication, check=False)
    remote = json.loads(path.read_text())
    assert latest_pr(remote)["body"] == edited
    assert remote["writes"] == ["pulls"]
    assert result.returncode and "manual" in result.stderr
    pending = json.loads(repo(*BATCH, "show").stdout)["tickets"][1]
    assert "PR changed" in result.stderr and "show" in result.stderr
    assert pending["original_pr"] == original
    assert "Manual run returned 200" in pending["pending_body"]
    assert "Closes #2" in pending["pending_body"]
    assert "publication" in repo(*BATCH, "eligible", "2", check=False).stderr
    assert "PR changed" in repo(*publication, check=False).stderr
    assert pending_ticket(tmp_path) == pending
    report["summary"] = "Contributor note Feature"
    publication[-1].write_text(json.dumps(report))
    latest_pr(remote)["body"] = "Contributor note " + pending["pending_body"]
    path.write_text(json.dumps(remote))
    repo(*publication)
    assert pending_ticket(tmp_path)["evidence_head"] == reviewed
    assert "pending_body" not in pending_ticket(tmp_path)
    assert json.loads(path.read_text()) == remote


def test_pr_changed_at_checklist_confirmation(repo, publication, tracker, tmp_path):
    db, save = tracker
    db["issues/2"]["body"] = HEADING + DONE
    db["edit"] = dict(after="issues/2", issue=False, body="Human revision")
    save()
    result = repo(*publication, check=False)
    assert result.returncode and "PR changed" in result.stderr
    pending = pending_ticket(tmp_path)
    assert pending["pending_body"] and "evidence_head" not in pending
    assert "publication" in repo(*BATCH, "eligible", "2", check=False).stderr
    assert json.loads((tmp_path / "responses").read_text())["writes"] == ["pulls"]


def workflow_state(repo, root):
    return (
        (root / ".git/batches/100.json").read_bytes(),
        (root / "responses").read_bytes(),
        repo("git", "show-ref").stdout,
        repo("git", "ls-remote", "origin").stdout,
    )


def inspect_worker(repo, root, worker, *expected):
    fetch = root / ".git/FETCH_HEAD"
    fetch.unlink(missing_ok=True)
    before = workflow_state(repo, root)
    for args in [("status",), ("handoff", str(worker), "--stories", "OPS-08")]:
        output = repo(*BATCH, *args).stdout
        assert workflow_state(repo, root) == before and not fetch.exists()
        for message in expected:
            assert message in output, output
        if args[0] == "handoff":
            assert (
                f"Ticket https://github.com/chanpa/chan-flex/issues/{worker}\n"
                in output
            )
    return before


@pytest.fixture
def overlapping_worker(repo, published, tmp_path):
    db, save = published
    db["issues/100/sub_issues"].append([dict(number=3)])
    db["issues/3"] = dict(db["issues/2"], number=3)
    db["issues/3/dependencies/blocked_by"] = [[]]
    save()
    path = tmp_path / ".git/batches/100.json"
    data = json.loads(path.read_text())
    data["tickets"].append(dict(stage="queued", issue=3, history=[]))
    path.write_text(json.dumps(data))
    repo(*BATCH, "reconcile", "2")
    repo(*BATCH, "overlap", "enable")
    prepare = ("prepare", "3", "feature", tmp_path / "later", "--allow-overlap")
    repo(*BATCH, *prepare)
    return prepare


@pytest.mark.parametrize("command", ["prepare", "reconcile", "eligible"])
@pytest.mark.parametrize(
    "ci, observation, instruction, prepare_error, eligible_error",
    [
        (
            "failed",
            "browser (journeys) FAILURE",
            "Next: Pause and reconcile",
            "Pause",
            "Missing or ambiguous verify",
        ),
        (
            "delayed",
            "CI 50 in_progress",
            "Wait for verify",
            None,
            "Missing or ambiguous verify",
        ),
        (
            "changes",
            "changes requested",
            "Next: Pause and reconcile",
            "Pause",
            "not clean and mergeable",
        ),
        ("green", "CI 50 success", "run eligible", None, None),
    ],
)
def test_workflow_overlap(
    repo,
    published,
    overlapping_worker,
    tmp_path,
    command,
    ci,
    observation,
    instruction,
    prepare_error,
    eligible_error,
):
    db, save = published
    checks = db["pr"]["statusCheckRollup"]
    for job, name in enumerate(
        (
            "reuse",
            "image",
            "postgres",
            "source",
            "tooling",
            "migrations",
            "publication",
            "browser (progress)",
            "browser (workouts)",
            "browser (catalog)",
            "browser (navigation)",
            "browser (alternatives)",
            "browser (training)",
            "browser (journeys)",
            "browser (remaining)",
        ),
        501,
    ):
        checks.append(
            dict(
                checks[0],
                name=name,
                detailsUrl=f"https://github.com/chanpa/chan-flex/actions/runs/50/job/{job}",
            )
        )
    if ci in ("failed", "delayed"):
        checks.pop(0)
        db["run"].update(status="in_progress", conclusion="")
        checks[-1].update(status="IN_PROGRESS", conclusion="")
    if ci == "failed":
        checks[-2]["conclusion"] = "FAILURE"
    if ci == "changes":
        db["pr"]["reviewDecision"] = "CHANGES_REQUESTED"
    save()
    scope = (
        "Pause later worker #3"
        if prepare_error
        else "Resume #3 only after confirming overlap permission again"
    )
    before = inspect_worker(
        repo, tmp_path, 3, "Verifying #2", observation, instruction, scope
    )
    args = overlapping_worker if command == "prepare" else (command, "2")
    result = repo(*BATCH, *args, check=False)
    error = {"prepare": prepare_error, "reconcile": None, "eligible": eligible_error}[
        command
    ]
    if error:
        assert result.returncode and error in result.stderr
    else:
        assert result.returncode == 0, result.stderr
    after = workflow_state(repo, tmp_path)
    if command == "reconcile":
        tickets = json.loads(after[0])["tickets"]
        assert tickets[1]["run"] == 50 and tickets[1]["stage"] == "verifying"
        assert tickets[2] == json.loads(before[0])["tickets"][2]
        assert after[1:] == before[1:]
    else:
        assert after == before


def test_workflow_approvals_during_repair(
    repo, interrupted_publication, prepared, publication, tmp_path
):
    repo("git", "commit", "--allow-empty", "-m", "repair", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    repo(*BATCH, "record", "2", "review", "--head", head)
    with running_verification(repo, tmp_path):
        for gate in ("--standards", "--spec"):
            repo(*BATCH, "record", "2", "review", gate, "pass")
        before = inspect_worker(
            repo,
            tmp_path,
            2,
            "standards=pass",
            "spec=pass",
            "confirm checks have stopped",
        )
        report = json.loads(publication[-1].read_text())
        report["head"] = head
        publication[-1].write_text(json.dumps(report))
        result = repo(*publication, check=False)
        assert result.returncode and "Run verify first" in result.stderr
        assert workflow_state(repo, tmp_path) == before
    ticket = pending_ticket(tmp_path)
    assert ticket["verified"] == head
    assert ticket["standards"] == ticket["spec"] == "pass"
    inspect_worker(repo, tmp_path, 2, "publish with fresh evidence")


@pytest.mark.parametrize("command", ["publish", "eligible", "reconcile"])
def test_workflow_interrupted(
    repo, interrupted_publication, publication, tmp_path, command
):
    before = inspect_worker(repo, tmp_path, 2, "resume publish with the same evidence")
    if command == "publish":
        resolve_publication(repo, publication, tmp_path)
        ticket = pending_ticket(tmp_path)
        assert ticket["evidence_head"] == ticket["head"]
        assert "pending_body" not in ticket
        after = workflow_state(repo, tmp_path)
        assert after[2:] == before[2:]
        assert json.loads(after[1])["writes"] == ["pulls"]
    else:
        result = repo(*BATCH, command, "2", check=False)
        assert result.returncode and "Finish publication" in result.stderr
        assert workflow_state(repo, tmp_path) == before


@pytest.mark.parametrize("gate", ["--standards", "--spec"])
def test_workflow_stale_evidence(
    repo, interrupted_publication, publication, prepared, tmp_path, gate
):
    repo("git", "commit", "--allow-empty", "-m", "repair", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    review = (*BATCH, "record", "2", "review")
    repo(*review, "--head", head)
    repo(*review, gate, "pass")
    other = "--standards" if gate == "--spec" else "--spec"
    before = inspect_worker(repo, tmp_path, 2, "fresh evidence", "current reviews")
    result = repo(*publication, check=False)
    assert result.returncode and "Missing current reviews" in result.stderr
    assert workflow_state(repo, tmp_path) == before
    repo(*review, other, "pass")
    original = publication[-1].read_text()
    report = json.loads(original)
    report["head"] = head
    publication[-1].write_text(json.dumps(report))
    before = inspect_worker(repo, tmp_path, 2, "verification", "fresh evidence")
    result = repo(*publication, check=False)
    assert result.returncode and "Run verify first" in result.stderr
    assert workflow_state(repo, tmp_path) == before
    repo(*BATCH, "verify", "2")
    publication[-1].write_text(original)
    before = inspect_worker(repo, tmp_path, 2, "publish with fresh evidence")
    result = repo(*publication, check=False)
    assert result.returncode and "Evidence revision mismatch" in result.stderr
    assert workflow_state(repo, tmp_path) == before


def add_closed_pages(db):
    pages = db["pulls?state=all&per_page=100"]
    for i in range(10):
        pages.append([dict(pages[0][0], number=200 + i, body="Historical notes")])


def test_reopened_issue_blocks_inspection_and_prepare(repo, tracker, prepared):
    db, save = tracker
    pr = latest_pr(db)
    db["issues/2"]["body"] = "Preserve OPS-08\n" + HEADING + DONE
    db["issues/2/timeline?per_page=100"] = [
        [dict(event="reopened")],
        [
            dict(
                event="cross-referenced",
                source=dict(
                    issue=dict(
                        number=9,
                        repository_url="https://api.github.com/repos/chanpa/chan-flex",
                        pull_request=dict(merged_at=pr["merged_at"]),
                    )
                ),
            )
        ],
    ]
    db["pulls/9"] = pr
    reason = "Check issue closure and merge ancestry"
    for body, blocked in [("Mentions #2", False), ("Closes #2", True)]:
        pr["body"] = body
        save()
        result = repo(*BATCH, "prepare", "2", "feature", prepared, check=False)
        assert bool(result.returncode) == blocked
        assert (reason in result.stderr) == blocked
        for args in [("status",), ("handoff", "2")]:
            output = repo(*BATCH, *args).stdout
            assert (reason in output) == blocked
            assert ("Pause" in output) == blocked


def history_traces(repo, tmp_path, db, *command):
    trace = tmp_path / "requests"
    for large in (False, True):
        if large:
            add_closed_pages(db)
        (tmp_path / "responses").write_text(json.dumps(db))
        trace.write_text("")
        result = repo(*command).stdout
        reads = trace.read_text().splitlines()
        assert "pulls?state=all&per_page=100" not in reads
        yield result, reads


@pytest.mark.parametrize("args", [("status",), ("handoff", "2")])
def test_bounded_inspection(repo, publication, tmp_path, reviewed, args):
    resolve_publication(repo, publication, tmp_path)
    db = json.loads((tmp_path / "responses").read_text())
    green_ci(db, reviewed, latest_pr(db)["head"]["ref"])
    for result, reads in history_traces(repo, tmp_path, db, *BATCH, *args):
        assert "CI 50 success" in result
        assert len(reads) == 9
        assert reads.count("issues/2") == 1


def test_bounded_publication(repo, publication, tmp_path):
    resolve_publication(repo, publication, tmp_path)
    path = tmp_path / "responses"
    db = json.loads(path.read_text())
    results = []
    for result, reads in history_traces(repo, tmp_path, db, *publication, "--compact"):
        assert "#2" in result and "PR #10" in result and "evidence gaps" in result
        assert "Historical notes" not in result
        assert len(reads) == 6
        results.append(result)
    assert results[0] == results[1]
    db["pulls?state=all&per_page=100"][-1].append(
        dict(latest_pr(db), number=500, state="closed")
    )
    path.write_text(json.dumps(db))
    assert "ambiguous" in repo(*publication, check=False).stderr


def test_compact_mutations(repo, reviewed):
    record = (*BATCH, "record", "2", "review")
    old = "history-only" * 3000
    full = json.loads(repo(*record, "--note", old).stdout)
    short = repo(*record, "--note", "ready", "--compact").stdout
    assert "#2" in short and "review" in short and "verify" in short
    assert len(short) < 200
    shown = json.loads(repo(*BATCH, "show").stdout)
    assert shown["tickets"][1]["history"][:-1] == full["tickets"][1]["history"]
    assert old in str(shown) and "compact" not in shown["tickets"][1]["history"][-1]
    bad = (*BATCH, "record", "2", "queued")
    default = repo(*bad, check=False)
    compact = repo(*bad, "--compact", check=False)
    assert compact.returncode == default.returncode != 0
    assert "Invalid stage" in compact.stderr and not compact.stdout


def test_private_revision_reports_and_short_summary(repo, reviewed, prepared, tmp_path):
    before = repo(*BATCH, "show").stdout
    folder = Path(repo(*BATCH, "reports", "2", cwd=prepared).stdout.strip())
    assert folder.is_relative_to(tmp_path / ".git/batches")
    assert folder.stat().st_mode & 0o077 == 0
    folder.chmod(0o755)
    assert repo(*BATCH, "reports", "2", check=False).returncode
    folder.chmod(0o700)
    assert folder == Path(repo(*BATCH, "reports", "2").stdout.strip())
    base = repo("git", "rev-parse", "origin/main").stdout.strip()
    evidence = folder / "evidence.json"
    evidence.write_text(
        json.dumps(
            dict(
                base=base,
                head=reviewed,
                summary="Feature",
                stories="long body" * 1000,
                criteria={"Ready": "ready"},
            )
        )
    )
    for axis in ("standards", "spec"):
        (folder / f"{axis}.md").write_text(
            f"pass\n{base} {reviewed}\n" + "detail " * 10000
        )
    result = repo(*BATCH, "summary", "2").stdout
    assert reviewed in result and base in result and str(folder) in result
    assert "standards=pass" in result and "spec=pass" in result
    assert "detail" not in result and "long body" not in result
    assert repo(*BATCH, "show").stdout == before
    (folder / "spec.md").write_text(f"pass            {base} {reviewed}\n")
    assert repo(*BATCH, "summary", "2", check=False).returncode
    (folder / "spec.md").write_text(f"pass\n{base} {reviewed}   {base}\n")
    assert "spec revision mismatch" in repo(*BATCH, "summary", "2", check=False).stderr
    (folder / "spec.md").write_text(f"pass\n{base} {base}\n")
    assert "spec revision mismatch" in repo(*BATCH, "summary", "2", check=False).stderr
    evidence.write_text(json.dumps(dict(base=base, head=base)))
    assert "revision mismatch" in repo(*BATCH, "summary", "2", check=False).stderr
    repo(*BATCH, "record", "2", "implementing")
    repo("git", "commit", "--allow-empty", "-m", "repair", cwd=prepared)
    head = repo("git", "rev-parse", "HEAD", cwd=prepared).stdout.strip()
    repo(*BATCH, "record", "2", "review", "--head", head)
    assert folder != Path(repo(*BATCH, "reports", "2").stdout.strip())
    assert folder.exists()


def test_phase_handoff_checks_order_and_preserves_checkpoints(repo, tracker, tmp_path):
    repo(*BATCH, "init", "--github", "1", "2")
    other = [*BATCH[:-1], "101"]
    repo(*other, "init", "3", "4")
    before = [repo(*cmd, "show").stdout for cmd in (BATCH, other)]
    cmd = (*BATCH, "phase", "1", "--next-parent", "101", "--next-issue")
    assert repo(*cmd, "4", check=False).returncode
    assert repo(*BATCH, "phase", "2", "--next-issue", "2", check=False).returncode
    path = Path(repo(*cmd, "3", "--note", "Hold shared files").stdout.strip())
    snapshot = json.loads(path.read_text())
    assert snapshot["completed"]["issue"] == 1
    assert snapshot["next"]["issue"] == 3 and snapshot["next"]["parent"] == 101
    assert snapshot["note"] == "Hold shared files"
    assert "history" not in path.read_text() and path.stat().st_mode & 0o077 == 0
    assert [repo(*cmd, "show").stdout for cmd in (BATCH, other)] == before
    same = repo(*BATCH, "phase", "1", "--next-issue", "2")
    assert json.loads(Path(same.stdout.strip()).read_text())["next"]["parent"] == 100


def test_compact_verification_keeps_diagnostics(repo, reviewed):
    result = repo(*BATCH, "verify", "2", "--compact")
    assert not result.stderr and "ran-local" not in result.stdout
    ticket = json.loads(repo(*BATCH, "show").stdout)["tickets"][1]
    assert "ran-local" in Path(ticket["attempts"][-1]["log"]).read_text()


def test_diagnosis_is_scoped_and_read_only(repo, published):
    assert repo(*BATCH, "diagnose", "2", check=False).returncode
    repo(*BATCH, "reconcile", "2")
    before = repo(*BATCH, "show").stdout
    prompt = repo(*BATCH, "diagnose", "2").stdout
    assert "gh run view 50" in prompt and "PR #10" in prompt
    assert "read-only" in prompt and "ci-50.md" in prompt
    assert json.loads(before)["tickets"][1]["head"] in prompt
    assert repo(*BATCH, "show").stdout == before


def test_quiet_ci_watch_omits_progress_and_leaves_logs_for_diagnosis(repo, tmp_path):
    gh = tmp_path / "gh"
    gh.write_text("""#!/bin/sh
[ "$1 $2 $3" = "run view 500" ] && [ "$4" = "--json" ] || exit 2
if [ -e unavailable ]; then echo "lookup failed" >&2; exit 1; fi
echo "hint: watch checks" >&2
if [ -e failed ]; then echo failed; else echo success; fi
""")
    gh.chmod(0o755)
    cmd = ["sh", ROOT / "scripts/watch-ci.sh", "500", "--quiet"]
    passed = repo(*cmd)
    assert passed.stdout == "CI 500 passed\n" and not passed.stderr
    (tmp_path / "failed").touch()
    failure = repo(*cmd, check=False)
    assert failure.returncode and "Pause overlap" in failure.stderr
    (tmp_path / "unavailable").touch()
    missing = repo(*cmd, check=False)
    assert missing.returncode and "lookup failed" in missing.stderr
    assert not failure.stdout


def test_compact_command_retains_long_errors(tmp_path, monkeypatch):
    from scripts import batch_live

    monkeypatch.setattr(batch_live, "diagnostics", tmp_path, raising=False)
    with pytest.raises(ValueError) as failure:
        batch_live.output(
            "sh", "-c", "echo first-error >&2; printf '%02000d' 1 >&2; exit 1"
        )
    (log,) = tmp_path.glob("command-*.log")
    assert str(log) in str(failure.value) and len(str(failure.value)) < 1200
    assert log.read_text().startswith("first-error") and log.stat().st_mode & 0o077 == 0
