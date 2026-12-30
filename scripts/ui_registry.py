"""Resolve UI registrations to their implementation, callers and checks."""

import ast
import re
from pathlib import Path

import ui_index

FIELDS = "purpose scope status source inputs variants states constraints example verify alternatives consumer".split()


def location(files, key, field, reference):
    name, number = reference.split(":")
    path = "templates/" + name if name.endswith(".html") else name
    line = int(number)
    if path not in files or not 1 <= line <= len(files[path]):
        raise ValueError(f"{key}: fix {field} reference {reference}")
    return path, line, files[path][line - 1]


def verify(key, reference):
    path, _, name = reference.partition("::")
    test = Path(path)
    if (
        not (test.match("test_*.py") or test.match("*_test.py"))
        or not name.startswith("test_")
        or not test.is_file()
        or not any(
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name == name
            for node in ast.parse(test.read_text()).body
        )
    ):
        raise ValueError(f"{key}: fix verify reference {reference}")


def is_example(entry, caller, example):
    if caller.endswith(".css") or not ui_index.is_consumer(entry, example):
        return False
    if entry["source"].split(":")[0].endswith(".css") and caller.startswith(
        "templates/"
    ):
        return any(
            entry["consumer"] in classes.split()
            for _, classes in re.findall(
                r"""(?<!\S)class\s*=\s*(["'])(.*?)\1""", example
            )
        )
    return True


def registrations(registry, files, owners):
    unknown = registry.keys() - {
        "ledger",
        "component",
        "rollout",
        "dialog",
        "duplicates",
    }
    if unknown:
        raise ValueError(f"remove unsupported sections {sorted(unknown)}")
    for path in ui_index.template_references():
        if path not in files:
            raise ValueError(f"register missing template or fix reference to {path}")
    for source in registry["dialog"]["source"]:
        location(files, "dialog", "source", source)
    verify("dialog", registry["dialog"]["verify"])
    for (path, line), key in owners.items():
        if key not in registry["component"]:
            raise ValueError(f"{path}:{line}: register missing component ID {key}")
    tokens = {}
    for key, entry in registry["component"].items():
        if not re.fullmatch("[a-z][a-z0-9-]*", key):
            raise ValueError(f"give {key!r} a stable component ID")
        for field in FIELDS:
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f"{key}: supply {field}")
            for target, first, last in re.findall(
                r"\]\(\.\./app/frontend/([^#)]+)#L(\d+)(?:-L(\d+))?\)", entry[field]
            ):
                if target not in files or not 1 <= int(first) <= int(
                    last or first
                ) <= len(files[target]):
                    raise ValueError(f"{key}: fix {field} link to {target}:{first}")
        if "fragment" in entry and not any(
            path == entry["fragment"] and owner == key
            for (path, _), owner in owners.items()
        ):
            raise ValueError(f"{key}: fix fragment reference {entry['fragment']}")
        if "selector" in entry and not re.fullmatch(r"[.#][\w-]+", entry["selector"]):
            raise ValueError(f"{key}: declare one root selector")
        extras = entry.keys() - set(FIELDS) - {"definition", "fragment", "selector"}
        if extras:
            raise ValueError(f"{key}: remove unsupported fields {sorted(extras)}")
        if entry["status"] not in {"current", "deprecated", "migrating"}:
            raise ValueError(f"{key}: correct status")
        token = entry["consumer"]
        if token in tokens:
            raise ValueError(f"{key}: consumer already identifies {tokens[token]}")
        tokens[token] = key
        path, line, text = location(files, key, "source", entry["source"])
        marker = entry.get("definition", token)
        if not marker or marker not in text or owners.get((path, line)) != key:
            raise ValueError(
                f"{key}: point source to its owned definition at {entry['source']}"
            )
        caller, _, example = location(files, key, "example", entry["example"])
        if not is_example(entry, caller, example):
            raise ValueError(
                f"{key}: replace obsolete example {entry['example']} with a real caller"
            )
        verify(key, entry["verify"])
