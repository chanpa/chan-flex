import os
import subprocess
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]


def executable(path: Path, contents: str) -> None:
    path.write_text(contents)
    path.chmod(0o755)


def test_enable_updates_sets_up_private_install_and_cron(tmp_path: Path) -> None:
    fakebin = tmp_path / "bin"
    fakebin.mkdir()
    cron_file = tmp_path / "crontab"
    executable(
        fakebin / "docker",
        "#!/bin/sh\n[ \"$1 $2 $3\" = 'compose ps --status' ] && { echo chanflex-app-1; exit 0; }\nexit 0\n",
    )
    executable(fakebin / "sudo", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "systemctl", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "flock", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "curl", "#!/bin/sh\nexit 0\n")
    executable(fakebin / "jq", "#!/bin/sh\nexit 0\n")
    executable(
        fakebin / "crontab",
        "#!/bin/sh\n"
        'if [ "$1" = -l ]; then test -f "$CRON_FILE" || exit 1; cat "$CRON_FILE"; '
        'else cat > "$CRON_FILE"; fi\n',
    )
    install = tmp_path / "install"
    (install / "data").mkdir(parents=True)
    (install / "backups").mkdir()
    (install / "compose.yaml").write_text("services: {}\n")
    (install / ".env").write_text(
        "CHANFLEX_IMAGE=ghcr.io/example/app@sha256:" + "a" * 64 + "\n"
    )
    (install / "runtime.env").write_text("SECRET_KEY=private\n")
    environment = os.environ | {
        "PATH": f"{fakebin}:{os.environ['PATH']}",
        "CHANFLEX_INSTALL_DIR": str(install),
        "CRON_FILE": str(cron_file),
    }

    result = subprocess.run(
        ["bash", str(REPO / "scripts/server-setup.sh")],
        input="3\n",
        text=True,
        capture_output=True,
        env=environment,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert (install / ".updates-enabled").is_file()
    assert "*/10 * * * *" in cron_file.read_text()
    assert all(
        (install / name).is_file()
        for name in ("updates.sh", "release-version.sh", "rollout.sh")
    )


def test_setup_refuses_root_before_touching_install_dir(tmp_path: Path) -> None:
    if os.geteuid() != 0:
        return
    install = tmp_path / "install"
    result = subprocess.run(
        ["bash", str(REPO / "scripts/server-setup.sh")],
        text=True,
        capture_output=True,
        env=os.environ | {"CHANFLEX_INSTALL_DIR": str(install)},
        check=False,
    )
    assert result.returncode == 2
    assert "Run make server-setup as the account" in result.stderr
    assert not install.exists()
