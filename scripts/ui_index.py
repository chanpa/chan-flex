"""Generate the contributor index from docs/ui.toml on stdout."""

import ast
import re
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

import ui_registry

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "app/frontend"


def link(location):
    path, line = location.split(":")
    if path.endswith(".html"):
        path = f"templates/{path}"
    return f"[{location}](../app/frontend/{path}#L{line})"


def caller_sources():
    for pattern in ("templates/**/*.html", "static/**/*.js", "static/**/*.mjs"):
        for path in sorted(FRONTEND.glob(pattern)):
            caller = path.relative_to(FRONTEND).as_posix()
            if caller.startswith("static/vendor/"):
                continue
            lines = path.read_text().splitlines()
            calls = ui_registry.example_source(caller, lines, False).split("\n")
            yield caller, lines, calls


def consumers(entry, sources):
    is_style = entry["source"].split(":")[0].endswith(".css")
    for caller, lines, calls in sources:
        name = caller.removeprefix("templates/")
        for line, text in enumerate(lines if is_style else calls, 1):
            if entry["consumer"] not in text:
                continue
            if is_style:
                if not ui_registry.is_example(
                    entry, caller, lines, line, allow_conditional=True
                ):
                    continue
            elif not ui_registry.is_consumer(entry, text):
                continue
            yield link(f"{name}:{line}")


def inventory_summary(registry):
    print("\n## Choosing between related components\n")
    for purpose, note in registry["duplicates"].items():
        print(f"- **{purpose}** {note}")

    ledger = registry["ledger"]
    print("\n## Production inventory\n")
    print(
        f"{len(registry['component'])} registrations · {sum(map(len, ledger.values()))} owned ranges."
    )
    files = Counter(Path(path).suffix for path in ledger)
    print(
        f"\n{files['.html']} templates · {files['.css']} stylesheets · {files['.js']} scripts. "
        "Inline script and SVG stay in template ranges. "
        "Tailwind builds static/styles.css from input_styles.css and frontend utilities. "
        "Vendor HTMX and Sortable are covered at their Progress and Exercise order integrations. "
        "Fonts, covers, gym and recovery photos, favicon and anatomy assets belong to their consuming rules or templates."
    )


def template_references():
    """Trace literal template references from response handlers and Jinja composition."""
    refs = defaultdict(list)
    app = FRONTEND.parent
    for path in [app / "application.py", *sorted((app / "routes").rglob("*.py"))]:
        for node in ast.walk(ast.parse(path.read_text())):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and node.value.endswith(".html")
            ):
                name = path.relative_to(app)
                refs["templates/" + node.value].append(
                    f"[{name}:{node.lineno}](../app/{name}#L{node.lineno})"
                )
    for path in sorted((FRONTEND / "templates").rglob("*.html")):
        name = path.relative_to(FRONTEND / "templates")
        for line, text in enumerate(path.read_text().splitlines(), 1):
            for target in re.findall(
                r"""\b(?:extends|include|from|import)\s+["']([^"']+\.html)["']""", text
            ):
                refs["templates/" + target].append(link(f"{name}:{line}"))
    return refs


def ledger(registry):
    print("\n## Source ledger\n")
    refs = template_references()
    for path, regions in sorted(registry["ledger"].items()):
        print(f"\n### `{path}`\n")
        if path in refs:
            print("Referenced by " + ", ".join(refs[path]) + "\n")
        for span, label in regions.items():
            first, last = span.split("-")
            if label.startswith("@"):
                key = label[1:]
                label = f"[{key}](#{key})"
            print(f"- [{span}](../app/frontend/{path}#L{first}-L{last}) {label}")


def main():
    registry = tomllib.loads((ROOT / "docs/ui.toml").read_text())
    print("# Chan Flex UI components")
    print(
        "\nGenerated from [ui.toml](ui.toml) with `python3 scripts/ui_index.py > docs/ui.md`. "
        "Search by purpose, filename or control. See the [contributor guide](ui-guide.md) for the audit method. Start the local gallery with `make gallery`.\n"
    )
    for key, entry in sorted(registry["component"].items()):
        print(f"- [{key}](#{key}) · {entry['purpose']}")
    dialog = registry["dialog"]
    print(f"\n## One-line input dialog · {dialog['purpose']}\n")
    for field in ("journey", "behavior", "destination"):
        print(dialog[field] + "\n")
    print(", ".join(map(link, dialog["source"])))
    print(f"\nVerify with `{dialog['verify']}`. Compare these alternatives.\n")
    for label, description in dialog["alternatives"].items():
        print(f"- **{label}** {description}")
    sources = list(caller_sources())
    print("\n## Registered components")
    for key, entry in sorted(registry["component"].items()):
        print(f"\n### {key}\n")
        print(entry["purpose"])
        print(f"\n- {entry['scope']} · {entry['status']} · {link(entry['source'])}")
        for field in ("inputs", "variants", "states", "constraints", "alternatives"):
            print(f"- **{field.title()}** {entry[field]}")
        print(f"- **Example** {link(entry['example'])}")
        if states := entry.get("gallery"):
            print(
                f"- [Local gallery](http://127.0.0.1:8023/#{key}) · "
                f"[Scenario](gallery/{key}.html) · {', '.join(states)}"
            )
        else:
            print("- No live example")
        print("- **Consumers** " + ", ".join(consumers(entry, sources)))
        print(f"- **Verify** `{entry['verify']}`")

    inventory_summary(registry)
    ledger(registry)


if __name__ == "__main__":
    main()
