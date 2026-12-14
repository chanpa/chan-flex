import os
import re
import shutil
import signal
import socket
import subprocess
import time
from contextlib import ExitStack, contextmanager, suppress
from pathlib import Path
from uuid import uuid4

import httpx

SOURCE = Path(__file__).resolve().parents[1]
COMMIT = "abcdef0123456789abcdef0123456789abcdef01"
SQLITE = "sqlite+aiosqlite:////data/chanflex.db"


def run(*args, cwd, env, check=True, input=None, timeout=300):
    with subprocess.Popen(
        args,
        cwd=cwd,
        env=env,
        stdin=subprocess.PIPE if input is not None else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    ) as process:
        try:
            stdout, stderr = process.communicate(input, timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_group(process)
            stdout, stderr = process.communicate()
            raise AssertionError(
                f"{' '.join(map(str, args))} (timed out after {timeout}s)\n"
                f"{stdout}{stderr}"
            ) from None
        except BaseException:
            kill_group(process)
            process.communicate()
            raise
        result = subprocess.CompletedProcess(args, process.returncode, stdout, stderr)
    if check and result.returncode:
        raise AssertionError(
            f"{' '.join(map(str, args))} (exit {result.returncode})\n"
            f"{result.stdout}{result.stderr}"
        )
    return result


def kill_group(process):
    with suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)


def remove(kind, ref, *, cwd, env):
    args = ("image", "rm") if kind == "image" else ("rm", "-fv")
    result = run("docker", *args, ref, cwd=cwd, env=env, check=False)
    if result.returncode and not any(
        message in result.stderr for message in ("No such image", "No such container")
    ):
        raise AssertionError(f"Could not remove {kind} {ref}: {result.stderr}")


@contextmanager
def disposable_installation(root, env):
    with ExitStack() as cleanup:
        site = Installation(root, env, cleanup)
        site.setup()
        yield site


class Installation:
    def __init__(self, path, env, cleanup):
        self.root = path
        self.project = f"rehearsal{uuid4().hex[:16]}"
        self.registry = f"{self.project}-registry"
        self.database = f"{self.project}-db"
        self.env = {**env, "COMPOSE_PROJECT_NAME": self.project}
        self.cleanup = cleanup
        self.images = set()

    def setup(self):
        self.cleanup.callback(self.clean_images)
        for name in ("rollout.sh", "release-version.sh", "updates.sh"):
            shutil.copyfile(SOURCE / "scripts" / name, self.root / name)
        shutil.copyfile(SOURCE / "compose.yaml", self.root / "compose.yaml")
        shutil.copyfile(SOURCE / "scripts" / "rehearsal.env", self.root / "runtime.env")
        (self.root / "compose.override.yaml").write_text(
            'services:\n  app:\n    ports: !override ["127.0.0.1::8001"]\n'
        )
        self.cleanup.callback(
            remove, "container", self.registry, cwd=self.root, env=self.env
        )
        for _ in range(5):
            # A registry restart must retain its port. Docker's unspecified
            # published port is assigned again when the container starts.
            with socket.socket() as reservation:
                reservation.bind(("127.0.0.1", 0))
                port = reservation.getsockname()[1]
            result = self.docker(
                "run",
                "-d",
                "--name",
                self.registry,
                "-p",
                f"127.0.0.1:{port}:5000",
                "registry:2",
                check=False,
            )
            if result.returncode == 0:
                break
            if not any(
                message in result.stderr
                for message in ("address already in use", "port is already allocated")
            ):
                raise AssertionError(f"Could not start registry: {result.stderr}")
            remove("container", self.registry, cwd=self.root, env=self.env)
        else:
            raise AssertionError(f"Could not allocate a registry port: {result.stderr}")
        self.registry_url = f"http://127.0.0.1:{port}/v2/"
        self.repo = f"localhost:{port}/{self.project}"
        self.wait_for_registry()

    def wait_for_registry(self):
        with httpx.Client(trust_env=False, timeout=1) as client:
            for _ in range(60):
                try:
                    if client.get(self.registry_url).is_success:
                        return
                except httpx.TransportError:
                    pass
                time.sleep(0.25)
        logs = self.docker("logs", "--tail", "25", self.registry)
        raise AssertionError(
            f"Registry did not become ready at {self.registry_url}:\n"
            f"{logs.stdout}{logs.stderr}"
        )

    def docker(self, *args, **kwargs):
        return run("docker", *args, cwd=self.root, env=self.env, **kwargs)

    def compose(self, *args, **kwargs):
        return self.docker("compose", *args, **kwargs)

    def track_image(self, ref):
        self.images.add(ref)

    def clean_images(self):
        with ExitStack() as cleanup:
            for ref in self.images:
                cleanup.callback(remove, "image", ref, cwd=self.root, env=self.env)

    def track_previous(self):
        current = (self.root / ".env").read_text().strip()
        self.track_image(f"chanflex-previous:{current.rsplit(':', 1)[1]}")

    def publish(self, base, version, fault=""):
        ref = f"{self.repo}:{version}"
        self.track_image(ref)
        self.docker(
            "build",
            "--provenance=false",
            "-t",
            ref,
            "-",
            input=(
                f"FROM {base}\n"
                f"LABEL org.opencontainers.image.version={version} "
                f"org.opencontainers.image.revision={COMMIT} "
                f"chan-flex.rehearsal={self.project}\n{fault}\n"
            ),
            timeout=900,
        )
        result = self.docker("push", ref)
        match = re.search(r"digest: (sha256:[0-9a-f]{64})", result.stdout)
        assert match, result.stdout + result.stderr
        digest = f"{self.repo}@{match[1]}"
        self.track_image(digest)
        return digest

    def set_database(self, url):
        path = self.root / "runtime.env"
        lines = path.read_text().splitlines()
        assert sum(line.startswith("DATABASE_URL=") for line in lines) == 1
        path.write_text(
            "\n".join(
                f"DATABASE_URL={url}" if line.startswith("DATABASE_URL=") else line
                for line in lines
            )
            + "\n"
        )

    def start(self, image, *, backend="sqlite", seed=False):
        (self.root / ".env").write_text(f"CHANFLEX_IMAGE={image}\n")
        self.cleanup.callback(self.clean_storage, image)
        self.cleanup.callback(self.compose, "down", "--volumes", "--remove-orphans")
        for directory in ("data", "backups"):
            (self.root / directory).mkdir()
        self.mount_as_root(image, "chown", "10001:10001", "/test/data", "/test/backups")
        if backend == "postgres":
            self.compose("create", "app")
            self.cleanup.callback(
                remove, "container", self.database, cwd=self.root, env=self.env
            )
            self.docker(
                "run",
                "-d",
                "--name",
                self.database,
                "--network",
                f"{self.project}_default",
                "-e",
                "POSTGRES_PASSWORD=fixture",
                "postgres:17-alpine",
            )
            self.set_database(
                f"postgresql+psycopg://postgres:fixture@{self.database}/postgres"
            )
            for _ in range(60):
                if (
                    self.docker(
                        "exec",
                        self.database,
                        "pg_isready",
                        "-h",
                        "127.0.0.1",
                        check=False,
                    ).returncode
                    == 0
                ):
                    break
                time.sleep(1)
            else:
                raise AssertionError(self.docker("logs", self.database).stderr)
        self.compose("run", "--rm", "-T", "app", "python", "-m", "app.runtime", "init")
        if seed:
            self.seed()
        self.compose("up", "--wait", "--wait-timeout", "60")
        # Reuse Docker's allocated loopback port when an upgrade recreates the app.
        (self.root / "compose.override.yaml").write_text(
            f'services:\n  app:\n    ports: !override ["127.0.0.1:{self.port}:8001"]\n'
        )

    def mount_as_root(self, image, *args):
        return self.docker(
            "run",
            "--rm",
            "--user",
            "0",
            "-v",
            f"{self.root}:/test",
            "--entrypoint",
            "",
            image,
            *args,
        )

    def clean_storage(self, image):
        self.mount_as_root(
            image, "rm", "-rf", "/test/data", "/test/backups", "/test/saved"
        )

    @property
    def port(self):
        address = self.compose("port", "app", "8001").stdout.strip()
        return int(address.rsplit(":", 1)[1])

    @property
    def container(self):
        return self.compose("ps", "-q", "app").stdout.strip()

    def seed(self):
        self.compose(
            "run",
            "--rm",
            "-T",
            "app",
            "python",
            "-",
            input=(SOURCE / "scripts" / "seed_rehearsal.py").read_text(),
        )

    def assert_running(self, digest):
        image = self.docker("image", "inspect", "-f", "{{.Id}}", digest).stdout
        assert (
            self.docker("inspect", "-f", "{{.Image}}", self.container).stdout == image
        )
        self.compose("exec", "-T", "app", "python", "-m", "app.runtime", "health")

    def assert_records(self):
        self.compose(
            "exec",
            "-T",
            "app",
            "python",
            "-",
            "test@example.test",
            "2",
            "2",
            input=(SOURCE / "scripts" / "check_cutover.py").read_text(),
        )

    def rollout(self, version, digest, *args, check=True):
        self.track_previous()
        return run(
            "bash",
            "rollout.sh",
            version,
            COMMIT,
            digest,
            *args,
            cwd=self.root,
            env=self.env,
            check=check,
        )

    def updates(self, action, *, check=True):
        if action in {"poll", "retry"}:
            self.track_previous()
        return run(
            "bash", "updates.sh", action, cwd=self.root, env=self.env, check=check
        )

    @property
    def last_rollout(self):
        return dict(
            field.split("=", 1)
            for field in (self.root / "rollout.log")
            .read_text()
            .splitlines()[-1]
            .split()[1:]
        )
