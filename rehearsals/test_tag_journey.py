"""Exercise the release commands through a tag push and check the training UI."""

import subprocess
import time
from base64 import b64encode
from contextlib import contextmanager
from urllib.parse import parse_qs, urlparse

import httpx
from itsdangerous import TimestampSigner
from playwright.sync_api import expect, sync_playwright

from support import SOURCE, kill_group, run


RELEASE_HOOK = """\
#!/usr/bin/env bash
set -euo pipefail
read -r _ GITHUB_SHA GITHUB_REF
export GITHUB_SHA GITHUB_REF
unset $(git rev-parse --local-env-vars)
cd "$JOURNEY_ROOT/source"
git fetch ../remote.git "$GITHUB_REF"
git checkout -q --detach "$GITHUB_SHA"
if ! scripts/release-eligible.sh; then
    echo "Rejected $GITHUB_REF"
    exit 0
fi
make test
git diff --exit-code -- app/frontend/static/styles.css
scripts/build-release.sh
scripts/publish-release.sh > ../published
"""

POLL_UPDATES = """\
set -eu
while [[ $(cat .env) == "CHANFLEX_IMAGE=$1" ]]; do
    bash updates.sh poll
    touch first-poll
    sleep 1
done
"""


@contextmanager
def poll_until_upgraded(installation, old):
    log = installation.root / "poll.log"
    ready = installation.root / "first-poll"
    installation.track_previous()
    with (
        log.open("w") as output,
        subprocess.Popen(
            ("bash", "-c", POLL_UPDATES, "poll-updates", old),
            cwd=installation.root,
            env=installation.env,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        ) as worker,
    ):
        try:
            deadline = time.monotonic() + 30
            while not ready.exists() and worker.poll() is None:
                assert time.monotonic() < deadline, log.read_text()
                time.sleep(0.1)
            assert ready.exists() and worker.poll() is None, log.read_text()
            yield
            try:
                assert worker.wait(timeout=120) == 0, log.read_text()
            except subprocess.TimeoutExpired:
                raise AssertionError(
                    f"Periodic updates did not install a new release:\n{log.read_text()}"
                ) from None
        finally:
            kill_group(worker)
            worker.wait()


def check_training_ui(port):
    host = "flex.chanpalizer.com"
    origin = f"http://{host}:{port}"
    with httpx.Client(
        base_url=f"http://127.0.0.1:{port}", headers={"Host": host}, trust_env=False
    ) as client:
        client.get("/healthz").raise_for_status()
        login = urlparse(client.get("/auth/login").headers["location"])
        assert login.hostname == "accounts.google.com"
        assert parse_qs(login.query)["redirect_uri"] == [
            f"https://{host}/auth/callback/google"
        ]

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            args=[
                "--no-proxy-server",
                f"--host-resolver-rules=MAP {host} 127.0.0.1, MAP * ~NOTFOUND",
            ]
        )
        page = browser.new_page()
        cookie = TimestampSigner("smoke-test-only").sign(
            b64encode(b'{"user_id":"person"}')
        )
        page.context.add_cookies(
            [{"name": "session", "value": cookie.decode(), "url": origin}]
        )
        with page.expect_response(f"{origin}/static/styles.css*") as css:
            assert page.goto(origin).ok
        assert css.value.ok and "tailwindcss" in css.value.text()
        expect(page.get_by_role("heading", name="Playwright")).to_be_visible()
        expect(page.locator("main > div.grid-cols-3")).to_have_css("display", "grid")
        page.get_by_role("link", name="Sessions", exact=True).click()
        expect(page.get_by_text("2 recorded sessions")).to_be_visible()
        active = page.locator('a[href="/sessions/active"]')
        expect(active).to_contain_text("In Progress")
        active.click()
        expect(page).to_have_url(f"{origin}/sessions/active")
        expect(page.locator('input[name="weight_kg"]').first).to_have_value("42.5")
        expect(page.locator('input[name="reps_completed"]').first).to_have_value("7")
        page.goto(f"{origin}/sessions")
        finished = page.locator('a[href="/sessions/finished"]')
        expect(finished).to_contain_text("Done")
        finished.click()
        expect(page.get_by_role("heading", name="Test day")).to_be_visible()
        expect(page.get_by_text("50.0 kg × 8")).to_be_visible()
        expect(page.get_by_text("8 reps", exact=True)).to_be_visible()
        expect(page.get_by_text("400", exact=True)).to_be_visible()
        expect(page.get_by_text("Total kg lifted")).to_be_visible()
        browser.close()


def test_stable_tag_deploys_and_preserves_training_records(installation):
    root = installation.root
    source = root / "source"
    remote = root / "remote.git"
    published = root / "published"
    env = {
        **installation.env,
        "GITHUB_ACTOR": "test",
        "RELEASE_ACTORS": "test",
        "GITHUB_REF_PROTECTED": "true",
        "GITHUB_REPOSITORY": f"test/{installation.project}",
        "IMAGE": installation.repo,
        "JOURNEY_ROOT": str(root),
    }
    sha = run("git", "rev-parse", "HEAD", cwd=SOURCE, env=env).stdout.strip()
    run("git", "init", "--quiet", "--bare", remote, cwd=root, env=env)
    run("git", "clone", "--quiet", "--no-tags", SOURCE, source, cwd=root, env=env)
    run("git", "checkout", "--quiet", "--detach", f"{sha}^", cwd=source, env=env)
    previous_sha = run("git", "rev-parse", "HEAD", cwd=source, env=env).stdout.strip()
    previous_tag = f"{installation.repo}:v1.0.0"
    installation.track_image(previous_tag)
    run(
        "bash",
        "scripts/build-release.sh",
        cwd=source,
        env={**env, "GITHUB_REF": "refs/tags/v1.0.0", "GITHUB_SHA": previous_sha},
    )
    installation.docker("push", previous_tag)
    old = installation.docker(
        "image", "inspect", "-f", "{{index .RepoDigests 0}}", previous_tag
    ).stdout.strip()
    assert old.startswith(f"{installation.repo}@sha256:")
    installation.track_image(old)
    installation.start(old, seed=True)
    port = installation.port
    check_training_ui(port)
    original = installation.container
    assert original

    hook = remote / "hooks/post-receive"
    hook.write_text(RELEASE_HOOK)
    hook.chmod(0o755)
    installation.updates("resume")

    with poll_until_upgraded(installation, old):
        for ref in ("refs/heads/test", "refs/tags/demo"):
            result = run("git", "push", remote, f"{sha}:{ref}", cwd=SOURCE, env=env)
            assert f"Rejected {ref}" in result.stderr
            assert not published.exists()
            assert installation.container == original

        installation.track_image(f"{installation.repo}:v1.0.1")
        result = run(
            "git", "push", remote, f"{sha}:refs/tags/v1.0.1", cwd=SOURCE, env=env
        )
        assert published.is_file(), result.stderr
        new = published.read_text().strip()
        installation.track_image(new)
        assert new.startswith(f"{installation.repo}@sha256:") and new != old, (
            result.stderr
        )
    rollout = installation.last_rollout
    assert rollout["tag"] == "v1.0.1", rollout
    assert rollout["commit"] == sha, rollout
    assert rollout["image"] == new, rollout
    assert rollout["outcome"] == "success", rollout
    installation.assert_running(new)
    deployed = installation.container
    commit = installation.docker(
        "inspect",
        "-f",
        '{{index .Config.Labels "org.opencontainers.image.revision"}}',
        deployed,
    ).stdout.strip()
    assert commit == sha
    assert installation.port == port
    check_training_ui(port)
