import pytest

from support import Installation, disposable_installation


def _assert_cleaned(sentinel, site):
    assert sentinel.docker("inspect", site.registry, check=False).returncode
    assert (
        sentinel.docker(
            "ps", "-aq", "--filter", f"label=com.docker.compose.project={site.project}"
        ).stdout
        == ""
    )
    assert (
        sentinel.docker(
            "network",
            "ls",
            "-q",
            "--filter",
            f"label=com.docker.compose.project={site.project}",
        ).stdout
        == ""
    )
    assert sentinel.docker("image", "ls", "-q", site.repo).stdout == ""
    assert not (site.root / "data").exists()
    assert not (site.root / "backups").exists()
    assert (
        sentinel.docker(
            "inspect", "-f", "{{.State.Running}}", sentinel.registry
        ).stdout.strip()
        == "true"
    )


def test_cleanup_after_interrupted_setup(tmp_path, docker_env, monkeypatch):
    unrelated = tmp_path / "unrelated"
    unrelated.mkdir()
    with disposable_installation(unrelated, docker_env) as sentinel:
        directory = tmp_path / "interrupted"
        directory.mkdir()

        interrupted = None

        def interrupt(site):
            nonlocal interrupted
            interrupted = site
            raise KeyboardInterrupt("deliberate interruption")

        with monkeypatch.context() as patch:
            patch.setattr(Installation, "wait_for_registry", interrupt)
            with pytest.raises(KeyboardInterrupt, match="deliberate interruption"):
                with disposable_installation(directory, docker_env):
                    pytest.fail("Installation setup completed despite interruption")
        assert interrupted is not None
        _assert_cleaned(sentinel, interrupted)


def test_cleanup_after_failed_assertion(installation, docker_env, base_image, tmp_path):
    directory = tmp_path / "failed"
    directory.mkdir()
    with pytest.raises(AssertionError, match="deliberate assertion failure"):
        with disposable_installation(directory, docker_env) as site:
            image = site.publish(base_image, "v1.0.0")
            site.start(image, seed=True)
            site.assert_running(image)
            raise AssertionError("deliberate assertion failure")
    _assert_cleaned(installation, site)
