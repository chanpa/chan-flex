"""Share completed database templates within one local pytest run."""

import fcntl


def shared_template(tmp_path_factory, worker_id, name, build):
    root = tmp_path_factory.getbasetemp()
    if worker_id != "master":
        # Local xdist workers each have a child of this run's base directory.
        root = root.parent
    template = root / name
    with (root / f"{name}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not template.exists():
            staging = tmp_path_factory.mktemp(name)
            build(staging)
            staging.rename(template)
    return template
