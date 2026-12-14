def test_pause_offline_restart_and_catch_up(installation, base_image):
    old = installation.publish(base_image, "v1.0.0")
    new = installation.publish(base_image, "v1.10.0")
    for version in ("v1.9.0", "v2.0.0-rc", "v02.0.0"):
        installation.publish(base_image, version)
    installation.start(old, seed=True)
    installation.updates("pause")
    assert installation.updates("poll").stdout.strip() == "paused"
    installation.docker("stop", installation.registry)
    installation.compose("restart", "app")
    installation.compose("up", "--wait", "--wait-timeout", "60")
    assert installation.updates("poll").stdout.strip() == "paused"
    installation.assert_running(old)
    installation.assert_records()
    installation.updates("resume")
    assert installation.updates("poll", check=False).returncode
    installation.assert_running(old)
    installation.docker("start", installation.registry)
    installation.wait_for_registry()
    installation.updates("poll")
    installation.assert_running(new)
    installation.assert_records()

    installation.publish(base_image, "v1.8.0")
    before = installation.container
    installation.updates("poll")
    assert installation.container == before

    installation.publish(base_image, "v1.10.0", "LABEL rebuilt=yes")
    changed = installation.updates("poll", check=False)
    assert changed.returncode and "tag=v1.10.0" in changed.stderr
    assert "outcome=changed" in changed.stderr
    installation.assert_running(new)


def test_manually_installed_digest_and_explicit_retry(installation, base_image):
    old = installation.publish(base_image, "v1.0.0")
    first = installation.publish(base_image, "v1.1.0")
    installation.start(old, seed=True)
    installation.docker("pull", first)
    installation.docker("stop", installation.registry)
    installation.rollout("v1.1.0", first)
    installation.assert_running(first)
    installation.assert_records()
    installation.docker("start", installation.registry)
    installation.wait_for_registry()
    installation.rollout("v1.0.0", old)
    changed = installation.publish(base_image, "v1.1.0", "LABEL rebuilt=yes")
    installation.updates("resume")
    poll = installation.updates("poll", check=False)
    assert poll.returncode and "outcome=changed" in poll.stderr
    rollout = installation.rollout("v1.1.0", changed, check=False)
    assert rollout.returncode and "outcome=changed" in rollout.stderr
    installation.assert_running(old)

    new = installation.publish(base_image, "v2.0.0")
    backups = installation.root / "backups"
    saved = installation.root / "saved"
    backups.rename(saved)
    try:
        assert installation.updates("poll", check=False).returncode
    finally:
        saved.rename(backups)
    installation.compose("restart", "app")
    installation.compose("up", "--wait", "--wait-timeout", "60")
    assert "outcome=suppressed" in installation.updates("poll").stdout
    installation.assert_running(old)
    installation.updates("retry")
    installation.assert_running(new)
    installation.assert_records()
