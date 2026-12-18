import os
import subprocess
from pathlib import Path

import pytest

from scripts.batch import initialize, update
from scripts.story_coverage import render

ROOT = Path(__file__).resolve().parents[1]
START = dict(branch="test", worktree="/repo", base="a" * 40, head="a" * 40, depends=[])


@pytest.mark.parametrize("overlap", [True, False])
def test_order_and_review_gates(overlap):
    batch = initialize([1, 2, 3], overlap)
    update(batch, 1, "implementing", START)
    with pytest.raises(ValueError, match="earlier"):
        update(batch, 2, "implementing", START)
    update(batch, 1, "review", {"head": "b" * 40, "spec": "pass"})
    run = dict(run=55, pr=5)
    with pytest.raises(ValueError, match="both reviews"):
        update(batch, 1, "verifying", run)
    update(batch, 1, "review", dict(spec="pass", standards="pass"))
    update(batch, 1, "verifying", run)
    if overlap:
        with pytest.raises(ValueError, match="dependency"):
            update(batch, 2, "implementing", {**START, "depends": [1]})
        update(batch, 2, "implementing", START)
        with pytest.raises(ValueError, match="earlier"):
            update(batch, 3, "implementing", START)
        update(batch, 2, "review", {})
        with pytest.raises(ValueError, match="prior merges"):
            update(batch, 2, "verifying", run)
    else:
        with pytest.raises(ValueError, match="earlier"):
            update(batch, 2, "implementing", START)
    update(batch, 1, "implementing", dict(note="CI failure"))
    assert not {"run", "spec", "standards"}.intersection(batch["tickets"][0])
    update(batch, 1, "review", dict(head="c" * 40))
    update(batch, 1, "review", dict(spec="pass", standards="pass"))
    update(batch, 1, "verifying", dict(run=56))
    update(batch, 1, "merged", dict(merge="d" * 40))
    assert batch["tickets"][0]["history"][3]["run"] == 55


@pytest.fixture
def repo(tmp_path):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.pop("CI", None)
    env.pop("FORCE_VERIFY", None)
    env["PATH"] = f"{tmp_path}:{env['PATH']}"

    def run(*cmd, check=True):
        return subprocess.run(
            cmd, env=env, cwd=tmp_path, text=True, capture_output=True, check=check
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
    assert log.read_text().splitlines() == ["test", "test-e2e"]
    (tmp_path / "uv.lock").touch()
    assert repo(*cmd, check=False).returncode
    repo("git", "add", ".")
    repo("git", "commit", "-m", "second")
    repo(*cmd)
    assert len(log.read_text().splitlines()) == 4
    (tmp_path / ".git/version").write_text("v2")
    failure = tmp_path / ".git/fail"
    failure.touch()
    assert repo(*cmd, check=False).returncode
    failure.unlink()
    repo(*cmd)
    assert log.read_text().splitlines()[4:] == ["test", "test", "test-e2e"]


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
