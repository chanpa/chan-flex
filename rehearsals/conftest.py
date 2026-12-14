import json
import os
from contextlib import ExitStack
from uuid import uuid4

import pytest

from support import SOURCE, disposable_installation, remove, run


def pytest_addoption(parser):
    parser.addoption(
        "--docker-rehearsal", action="store_true", help="use a disposable Docker daemon"
    )


@pytest.fixture(scope="session")
def docker_env(pytestconfig):
    if not pytestconfig.getoption("--docker-rehearsal"):
        pytest.skip("pass --docker-rehearsal to use a disposable Docker daemon")
    host = os.environ.get("DOCKER_HOST", "")
    if not host.startswith("unix:///") or host in {
        "unix:///var/run/docker.sock",
        "unix:///run/docker.sock",
    }:
        pytest.fail("set DOCKER_HOST to the disposable daemon's local Unix socket")
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("COMPOSE_")
        and key not in {"CHANFLEX_IMAGE", "DOCKER_CONTEXT", "BUILDX_BUILDER"}
    }
    labels = run(
        "docker", "info", "--format", "{{json .Labels}}", cwd=SOURCE, env=env
    ).stdout
    if "chan-flex-rehearsal=true" not in (json.loads(labels) or []):
        pytest.fail("Docker daemon must have the label chan-flex-rehearsal=true")
    env["BUILDX_BUILDER"] = "default"
    return env


@pytest.fixture(scope="session")
def base_image(docker_env):
    ref = f"chan-flex-rehearsal:{uuid4().hex}"
    with ExitStack() as cleanup:
        cleanup.callback(remove, "image", ref, cwd=SOURCE, env=docker_env)
        run(
            "docker",
            "build",
            "--provenance=false",
            "-t",
            ref,
            ".",
            cwd=SOURCE,
            env=docker_env,
            timeout=900,
        )
        yield ref


@pytest.fixture
def installation(tmp_path, docker_env):
    with disposable_installation(tmp_path, docker_env) as site:
        yield site
