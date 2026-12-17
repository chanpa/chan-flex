"""Stage an existing Chan Flex SQLite database for Docker cutover."""

import argparse
import json
import os
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def preflight(paths):
    for path in paths:
        try:
            path.lstat()
        except FileNotFoundError:
            continue
        raise SystemExit(f"{path} already exists. Keep it and use a fresh destination.")


def sidecars(*databases):
    for database in databases:
        for suffix in ("-wal", "-shm", "-journal"):
            yield database.with_name(database.name + suffix)


def verified_backup(source, snapshot):
    uri = source.absolute().as_uri() + "?mode=ro"
    with (
        closing(sqlite3.connect(uri, uri=True)) as old,
        closing(sqlite3.connect(snapshot)) as copy,
    ):
        old.backup(copy)
        if copy.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise SystemExit("SQLite recovery copy failed integrity check")
        tables = {
            row[0]
            for row in copy.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        if not {"users", "alembic_version"} <= tables:
            raise SystemExit("Missing Chan Flex schema")
        accounts = [row[0] for row in copy.execute("SELECT id FROM users ORDER BY id")]
        if not accounts:
            raise SystemExit("No existing user accounts found")
        return accounts


def transfer(source, recovery, database, marker):
    with TemporaryDirectory(dir=recovery.parent) as temp:
        snapshot = Path(temp) / "snapshot.db"
        accounts = verified_backup(source, snapshot)
        # Publish only a complete backup, without replacing an earlier one.
        preflight(sidecars(recovery))
        os.link(snapshot, recovery)
        print(f"Recovery copy verified at {recovery}", flush=True)
        preflight(sidecars(database))
        with snapshot.open("rb") as copy, database.open("xb") as target:
            shutil.copyfileobj(copy, target)
    print(f"Database staged at {database}", flush=True)
    with marker.open("x") as file:
        json.dump(accounts, file)
    print(f"Account marker installed at {marker}", flush=True)
    # SQLite could replay or delete a foreign journal that appeared while copying.
    preflight(sidecars(recovery, database))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["preflight", "transfer"])
    parser.add_argument("install", type=Path)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--recovery", type=Path)
    args = parser.parse_args()
    recovery = args.recovery or args.install / "recovery.db"
    database = args.install / "data/chanflex.db"
    marker = args.install / "backups/.expected-users"
    os.umask(0o077)
    try:
        if args.step == "preflight":
            preflight((recovery, database, marker))
            preflight(sidecars(recovery, database))
        elif args.source is None:
            parser.error("transfer requires a source database")
        else:
            transfer(args.source, recovery, database, marker)
    except (OSError, sqlite3.Error) as error:
        raise SystemExit(f"SQLite {args.step} failed. {error}") from error


if __name__ == "__main__":
    main()
