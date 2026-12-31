"""Rehearse contributor checks with a real, disposable registry and Git history."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGE = Path("app/frontend/templates/page.html")
REGISTRY = Path("docs/ui.toml")
INDEX = Path("docs/ui.md")


def git(*args):
    subprocess.run(["git", *args], check=True)


def generate():
    INDEX.write_bytes(subprocess.check_output([sys.executable, "scripts/ui_index.py"]))


@pytest.fixture(autouse=True)
def repository(tmp_path, monkeypatch):
    for key in list(os.environ):
        if key.startswith("GIT_"):
            monkeypatch.delenv(key)
    monkeypatch.chdir(tmp_path)
    git("init", "-q")
    git("config", "core.hooksPath", "/dev/null")
    git("config", "commit.gpgSign", "false")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.test")
    shutil.copytree(ROOT / "scripts", "scripts")
    for path in ("Makefile", ".tool-versions", ".nvmrc"):
        shutil.copy(ROOT / path, path)
    PAGE.parent.mkdir(parents=True)
    PAGE.write_text('<p>Old</p>\n{{ badge("Draft") }}\n')
    Path("app/application.py").write_text('render("page.html")')
    Path("test_badge.py").write_text("def test_label(): pass")
    Path("app/frontend/templates/badge.html").write_text(
        '{% macro badge(label) %}\n<b class="badge">{{ label }}</b>\n{% endmacro %}\n'
    )
    REGISTRY.parent.mkdir()
    REGISTRY.write_text("""[component.badge]
purpose = "Identify a state"
scope = "Shared"
status = "current"
source = "badge.html:1"
example = "page.html:2"
consumer = "badge("
verify = "test_badge.py::test_label"
inputs = "label"
variants = "plain"
states = "visible"
constraints = "short"
alternatives = "title"
[dialog]
purpose = "Prompt"
journey = "Entry"
behavior = "Enter"
destination = "Save"
source = ["page.html:1"]
verify = "test_badge.py::test_label"
[dialog.alternatives]
[duplicates]
[rollout]
428 = "Shell"
[ledger."templates/page.html"]
"1-1" = "#428 Heading"
"2-2" = "@badge"
[ledger."templates/badge.html"]
"1-3" = "@badge"
""")
    generate()
    git("add", ".")
    git("commit", "-qm", "base")


def check(*args):
    return subprocess.run(
        [sys.executable, "scripts/check_ui.py", *args], capture_output=True, text=True
    )


def test_same_count_replacement():
    PAGE.write_text(PAGE.read_text().replace("<p>Old</p>", "<button>New</button>"))
    result = check()
    assert result.returncode
    assert "page.html:1" in result.stderr and "register" in result.stderr


@pytest.mark.parametrize(
    ("path", "source"),
    [
        ("templates/page.html", "<script>document.createElement('a')</script>"),
        ("styles.css", ".local { color: red }"),
        ("templates/components/new.html", "{% macro new() %}<b>Hi</b>{% endmacro %}"),
        ("static/nested/create.js", "document.createElement('button')"),
        ("templates/_response.html", "<li>New</li>"),
        ("../routes/new.py", "return HTMLResponse('<li>New</li>')"),
    ],
)
def test_unregistered_source(path, source):
    file = Path("app/frontend") / path
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open("a") as out:
        print(source, file=out)
    result = check()
    assert result.returncode
    assert file.name in result.stderr and "register" in result.stderr


@pytest.mark.parametrize(
    ("old", "new", "diagnostic"),
    [
        ("@badge", "@absent", "absent"),
        ("[component.badge]", '[component.""]', "ID"),
        ("[component.badge]", "[component.badge]\n[component.badge]", "badge"),
        ('purpose = "Identify a state"', "", "purpose"),
        ("badge.html:1", "badge.html:2", "source"),
        ("page.html:2", "page.html:1", "example"),
        ("test_label", "retired", "verify"),
        ("test_badge.py::test_label", "scripts/ui_index.py::main", "verify"),
        ("#428 Heading", "#428 New", "register"),
        ("[dialog]", "[exclude]\npages = true\n[dialog]", "exclude"),
    ],
)
def test_registry_diagnostic(old, new, diagnostic):
    REGISTRY.write_text(REGISTRY.read_text().replace(old, new))
    result = check()
    assert result.returncode
    assert diagnostic in result.stderr and "ui.toml" in result.stderr


def test_stale_index():
    INDEX.write_text("obsolete")
    result = check()
    assert result.returncode
    assert "ui_index.py" in result.stderr


def replace(path, old, new):
    assert old in path.read_text()
    path.write_text(path.read_text().replace(old, new))


BADGE = Path("app/frontend/templates/badge.html")


@pytest.mark.parametrize(
    "extra",
    [
        "<button>New</button>",
        "<script>document.createElement('a')</script>",
        "{{ badge('Draft', extra_class='red') }}",
        "{{ badge('Draft', html=custom|safe) }}",
        "{{ unregistered() }}",
    ],
)
def test_caller_cannot_hide_behind_owner(extra):
    replace(PAGE, '{{ badge("Draft") }}', '{{ badge("Draft") }}' + extra)
    result = check()
    assert result.returncode
    assert "page.html:2" in result.stderr


@pytest.mark.parametrize(
    "markup",
    [
        '<b class="{{ extra_class }}">',
        """<b class="{{ 'warn' if label else 'plain' }} {{ label }}">""",
        """<b style="width: {{ [size|int, 20]|min }}px; color: {{ label }}">""",
        "{{ label|safe }}",
        "{{ caller() }}",
        '<b style="{{ style }}">',
    ],
)
def test_no_escape_hatches(markup):
    replace(BADGE, '<b class="badge">', markup)
    result = check()
    assert result.returncode
    assert "badge.html" in result.stderr


def test_private_markup_and_named_variants():
    replace(BADGE, "badge(label)", 'badge(label, tone="plain", size=1)')
    replace(
        BADGE,
        '<b class="badge">',
        """<b class="badge {{ 'warn' if tone == 'warn' else 'plain' }}"><i style="width: {{ [size|int, 20]|min }}px"></i>""",
    )
    replace(REGISTRY, 'variants = "plain"', 'variants = "plain, warn"')
    replace(PAGE, '"Draft"', '"Draft", tone="warn", size=4')
    generate()
    result = check()
    assert result.returncode == 0, result.stderr


def test_page_sized_owner():
    replace(PAGE, "<p>Old</p>", "{% extends 'badge.html' %}<nav></nav>")
    replace(REGISTRY, '"1-1" = "#428 Heading"\n"2-2"', '"1-2"')
    generate()
    result = check()
    assert result.returncode
    assert "page.html" in result.stderr


def add_source(path, text):
    (Path("app/frontend") / path).write_text(text)
    with REGISTRY.open("a") as out:
        print(f'[ledger."{path}"]\n"1-1" = "@badge"', file=out)
    generate()


@pytest.mark.parametrize(
    ("path", "text"),
    [
        ("caller.css", ".page .badge { color: red }"),
        ("caller.css", ".badge + button { color: red }"),
        ("caller.css", ".badge:hover ~ a { color: red }"),
        ("caller.css", ".badge:nth-child(2n+1) + button { color: red }"),
        ("caller.css", '.badge[aria-describedby~="help"] ~ a { color: red }'),
        ("caller.css", ".badge .btn-primary { color: red }"),
        ("caller.css", ".unrelated { color: red }"),
        ("caller.js", "document.createElement('button')"),
    ],
)
def test_claiming_another_implementation(path, text):
    add_source(path, text)
    result = check()
    assert result.returncode
    assert path in result.stderr


@pytest.mark.parametrize(
    "selector",
    [".badge > b", ".badge:nth-child(2n+1)", '.badge[aria-describedby~="help"]'],
)
def test_private_styles(selector):
    add_source("badge.css", selector + " { color: red }")
    result = check()
    assert result.returncode == 0, result.stderr


def test_retired_component():
    replace(REGISTRY, '"current"', '"deprecated"')
    generate()
    assert check().returncode == 0
    replace(PAGE, '{{ badge("Draft") }}', '{{ badge("Draft") }}{{ badge("New") }}')
    result = check()
    assert result.returncode and "deprecated" in result.stderr


def scope(*args):
    return subprocess.run(
        [sys.executable, "scripts/change_scope.py", *args],
        capture_output=True,
        text=True,
    )


def test_commit_snapshot():
    replace(PAGE, "Draft", "Published")
    git("add", PAGE)
    clean = PAGE.read_text()
    PAGE.write_text("unstaged")
    result = scope("--cached")
    assert result.returncode == 0 and result.stdout == "full\n", result.stderr
    PAGE.write_text(clean.replace("Old", "New"))
    git("add", PAGE)
    PAGE.write_text(clean)
    result = scope("--cached")
    assert result.returncode and "page.html:1" in result.stderr


def test_ci_scope_and_rules():
    Path("docs/guide.md").touch()
    git("add", "docs")
    git("commit", "-qm", "guide")
    assert scope("--base", "HEAD^").stdout == "docs\n"
    INDEX.write_text("stale")
    git("add", INDEX)
    git("commit", "-qm", "index")
    assert scope("--base", "HEAD^").stdout == "full\n"
    command = ["make", "check-ui", "BASE=HEAD^"]
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode and "ui_index.py" in result.stderr
    generate()
    subprocess.run(command, check=True)
    replace(PAGE, "Old", "New")
    git("add", ".")
    git("commit", "-qm", "replace")
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode and "page.html:1" in result.stderr


def test_no_selector_exclusions():
    replace(
        REGISTRY, 'scope = "Shared"', 'scope = "Shared"\nselectors = [".page .badge"]'
    )
    add_source("caller.css", ".page .badge { color: red }")
    result = check()
    assert result.returncode and "selector" in result.stderr


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("variants", "[missing](../app/frontend/absent.css#L3)"),
        ("fragment", "templates/absent.html"),
        ("selector", ".page .badge"),
    ],
)
def test_bad_metadata(field, value):
    if field == "variants":
        replace(REGISTRY, '"plain"', f'"{value}"')
    else:
        replace(REGISTRY, 'scope = "Shared"', f'scope = "Shared"\n{field} = "{value}"')
    generate()
    result = check()
    assert result.returncode and field in result.stderr


def test_obsolete_example_in_comment():
    replace(PAGE, '{{ badge("Draft") }}', '{# {{ badge("Draft") }} #}')
    generate()
    result = check()
    assert result.returncode and "example" in result.stderr


@pytest.mark.parametrize(("start", "end"), [("{#", "#}"), ("<!--", "-->")])
def test_obsolete_example_in_multiline_comment(start, end):
    replace(PAGE, '{{ badge("Draft") }}', start + '\n{{ badge("Draft") }}\n' + end)
    replace(REGISTRY, "page.html:2", "page.html:3")
    replace(REGISTRY, '"2-2" = "@badge"', '"2-4" = "@badge"')
    generate()
    result = check()
    assert result.returncode and "obsolete example page.html:3" in result.stderr


def test_composition():
    Path("app/frontend/templates/state.html").write_text(
        '{% macro state() %}{{ badge("New") }}{% endmacro %}\n'
    )
    replace(PAGE, '{{ badge("Draft") }}', '{{ badge("Draft") }}{{ state() }}')
    with REGISTRY.open("a") as out:
        print('[ledger."templates/state.html"]\n"1-1" = "@state"', file=out)
        print(
            REGISTRY.read_text()
            .split("[dialog]")[0]
            .replace("badge", "state")
            .replace("test_state", "test_badge"),
            file=out,
        )
    generate()
    result = check()
    assert result.returncode == 0, result.stderr


def register(key, source, example, consumer):
    entry = REGISTRY.read_text().split("[dialog]")[0]
    entry = entry.replace("component.badge", f"component.{key}")
    entry = entry.replace("badge.html:1", source).replace("page.html:2", example)
    with REGISTRY.open("a") as out:
        print(entry.replace("badge(", consumer), file=out)


@pytest.mark.parametrize(
    ("path", "implementation", "caller", "token"),
    [
        ("chip.css", ".chip { color: red }", '<span class="chip">New</span>', "chip"),
        (
            "render.js",
            "function chip() { return document.createElement('span') }",
            "chip()",
            "chip(",
        ),
    ],
)
def test_first_caller(path, implementation, caller, token):
    register(
        "chip",
        path + ":1",
        "caller.js:1" if path.endswith("js") else "page.html:1",
        token,
    )
    add_source(path, implementation)
    if path.endswith("js"):
        add_source("caller.js", caller)
    else:
        replace(REGISTRY, "#428 Heading", "@chip")
        replace(PAGE, "<p>Old</p>", caller)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@chip"')
    generate()
    result = check()
    assert result.returncode == 0, result.stderr


def register_chip(example):
    register("chip", "chip.css:1", example, "chip")
    add_source("chip.css", ".chip { color: red }")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@chip"')


@pytest.mark.parametrize("override", ['style="color:red"', 'class="chip red"'])
def test_nested_caller_override(override):
    register_chip("badge.html:2")
    replace(BADGE, 'class="badge"', 'class="chip"')
    generate()
    assert check().returncode == 0
    attribute = override if override.startswith("class") else f'class="chip" {override}'
    replace(BADGE, 'class="chip"', attribute)
    result = check()
    assert result.returncode and "badge.html:1" in result.stderr


def test_data_class_does_not_identify_a_component():
    register_chip("page.html:1")
    replace(REGISTRY, "#428 Heading", "@chip")
    replace(PAGE, "<p>Old</p>", '<span data-class="chip" class="new">New</span>')
    generate()
    result = check()
    assert result.returncode and "page.html:1" in result.stderr


def test_css_example_must_apply_the_class():
    register_chip("badge.html:2")
    replace(BADGE, 'class="badge"', 'data-class="chip" class="badge"')
    generate()
    result = check()
    assert result.returncode and "example" in result.stderr


@pytest.mark.parametrize(
    "attributes",
    [
        'title=\'Use class="chip" here\' class="new"',
        'class="new" class="chip"',
    ],
)
def test_registered_range_requires_actual_class(attributes):
    register_chip("badge.html:2")
    replace(BADGE, 'class="badge"', 'class="chip"')
    replace(REGISTRY, "#428 Heading", "@chip")
    replace(PAGE, "<p>Old</p>", f"<span {attributes}>New</span>")
    generate()
    result = check()
    assert result.returncode and "page.html:1 (chip)" in result.stderr


def test_class_in_title_is_not_an_example():
    register_chip("page.html:1")
    replace(REGISTRY, "#428 Heading", "@chip")
    replace(
        PAGE,
        "<p>Old</p>",
        """<span title='Use class="chip" here' class="new">New</span>""",
    )
    generate()
    result = check()
    assert result.returncode and "obsolete example page.html:1" in result.stderr


@pytest.mark.parametrize(
    "application",
    [
        'done.className = "chip";',
        "done.classList.add('chip');",
        'done.setAttribute("class", "chip");',
    ],
)
def test_selector_lookup_is_not_a_class_application(application):
    lookup = 'const button = dialog.querySelector(".chip[data-dismiss]");'
    register_renderer(lookup, 2)
    result = check()
    assert result.returncode and "obsolete example render.js:2" in result.stderr
    replace(Path("app/frontend/render.js"), lookup, application)
    generate()
    result = check()
    assert result.returncode == 0, result.stderr


def register_renderer(body, line):
    register_chip(f"render.js:{line}")
    register("render", "render.js:1", "caller.js:1", "render(")
    script = "function render(done, dialog) {\n" + body + "\n}"
    add_source("render.js", script)
    add_source("caller.js", "render(done, dialog)")
    replace(
        REGISTRY,
        '"render.js"]\n"1-1" = "@badge"',
        f'"render.js"]\n"1-{len(script.splitlines())}" = "@render"',
    )
    replace(
        REGISTRY, '"caller.js"]\n"1-1" = "@badge"', '"caller.js"]\n"1-1" = "@render"'
    )
    generate()


@pytest.mark.parametrize(
    "body",
    [
        '/*\ndone.className = "chip";\n*/',
        'const example = `\ndone.className = "chip";\n`;',
    ],
)
def test_inactive_class_application(body):
    register_renderer(body, 3)
    result = check()
    assert result.returncode and "obsolete example render.js:3" in result.stderr


def test_live_application_after_quoted_comment_markers():
    register_renderer(
        """const markers = ["/*", '/*', `/*`];
done.className = "chip"; // action button
const end = "*/";""",
        3,
    )
    result = check()
    assert result.returncode == 0, result.stderr


def test_css_definition_is_not_a_caller():
    register_chip("chip.css:1")
    generate()
    result = check()
    assert result.returncode and "example" in result.stderr


def test_migrate_part_of_range():
    replace(PAGE, "<p>Old</p>", "<p>Old</p>\n<p>Next</p>")
    replace(REGISTRY, '"1-1" = "#428 Heading"\n"2-2"', '"1-2" = "#428 Heading"\n"3-3"')
    replace(REGISTRY, "page.html:2", "page.html:3")
    generate()
    git("add", ".")
    git("commit", "-qm", "two old lines")
    replace(PAGE, "<p>Next</p>", '{{ badge("New") }}')
    replace(REGISTRY, '"1-2" = "#428 Heading"\n"3-3"', '"1-1" = "#428 Heading"\n"2-3"')
    generate()
    result = check()
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "extra",
    [
        "function other() { document.body.append(document.createElement('dialog')) }",
        "document.body.append(document.createElement('dialog'))",
    ],
)
def test_renderer_ends_at_its_function(extra):
    register("chip", "render.js:1", "caller.js:1", "chip(")
    add_source("render.js", "function chip() { return document.createElement('span') }")
    add_source("caller.js", "chip()")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@chip"')
    generate()
    renderer = Path("app/frontend/render.js")
    replace(renderer, " }", " } " + extra)
    result = check()
    assert result.returncode and "render.js:1" in result.stderr


def test_fragment_ends_at_its_registered_root():
    register("preview", "preview.js:1", "page.html:1", "preview")
    add_source("preview.js", "function preview() {}")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@preview"')
    replace(REGISTRY, "#428 Heading", "@preview")
    replace(
        REGISTRY,
        "[component.preview]",
        '[component.preview]\nfragment = "templates/page.html"',
    )
    replace(PAGE, "<p>Old</p>", '<div id="preview"></div>')
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    replace(PAGE, "</div>", "</div><button>Other</button>")
    result = check()
    assert result.returncode and "page.html:1" in result.stderr


def test_new_renderer_inside_existing_source():
    replace(BADGE, "{{ label }}", '<script>document.createElement("a")</script>')
    result = check()
    assert result.returncode and "badge.html" in result.stderr


def prepare_gallery():
    for path in ("pyproject.toml", ".python-version", "uv.lock", "docs/gallery.html"):
        shutil.copy(ROOT / path, path)


@pytest.mark.parametrize("target", ["check-ui", "check-commit"])
def test_gallery_check_installs_pinned_uv(target, monkeypatch, tmp_path):
    prepare_gallery()
    replace(REGISTRY, "[component.badge]", '[component.badge]\ngallery = ["Visible"]')
    generate()
    Path("docs/gallery").mkdir()
    Path("docs/gallery/badge.html").write_text("<b>Trial</b>")
    git("add", ".")

    # Isolate PATH even on machines where uv ships in /usr/bin.
    tools = tmp_path / "bin"
    tools.mkdir()
    commands = "awk bash cat chmod cut dirname git grep make mkdir mktemp python3 rm sed sh sort tail"
    for name in commands.split():
        (tools / name).symlink_to(shutil.which(name))
    monkeypatch.setenv("PATH", str(tools))
    monkeypatch.setenv("UV_CALLS", str(tmp_path / "calls"))
    version = Path(".tool-versions").read_text().split()[1]
    monkeypatch.setenv("PIN", version)
    curl = tools / "curl"
    curl.write_text("""#!/bin/sh
set -eu
test "$2" = "https://astral.sh/uv/$PIN/install.sh"
cat > "$4" <<'INSTALL'
mkdir -p "$UV_UNMANAGED_INSTALL"
cat > "$UV_UNMANAGED_INSTALL/uv" <<'UV'
#!/bin/sh
if [ "$1" = --version ]; then echo "uv $PIN"; exit; fi
echo "$*" >> "$UV_CALLS"
UV
chmod +x "$UV_UNMANAGED_INSTALL/uv"
INSTALL
""")
    curl.chmod(0o755)
    subprocess.run(["make", target], check=True)
    assert "run --locked python scripts/gallery.py --check" in Path("calls").read_text()


def test_registered_gallery_example():
    prepare_gallery()
    REGISTRY.write_text(
        REGISTRY.read_text().replace(
            "[component.badge]", '[component.badge]\ngallery = ["Visible"]'
        )
    )
    generate()
    result = check()
    assert result.returncode and "gallery/badge.html" in result.stderr
    example = Path("docs/gallery/badge.html")
    example.parent.mkdir()
    example.write_text('{% from "badge.html" import badge %}{{ badge("Trial") }}')
    assert check().returncode == 0
    assert "127.0.0.1:8023/#badge" in INDEX.read_text()
    example.write_text("   ")
    result = check()
    assert result.returncode and "gallery/badge.html" in result.stderr


def test_broken_gallery_state_identifies_component():
    prepare_gallery()
    REGISTRY.write_text(
        REGISTRY.read_text().replace(
            "[component.badge]", '[component.badge]\ngallery = ["Visible", "Pending"]'
        )
    )
    generate()
    example = Path("docs/gallery/badge.html")
    example.parent.mkdir()
    example.write_text("""{% from "badge.html" import badge %}
    {% if state == 'Visible' %}{{ badge("Trial") }}{% else %}{{ missing() }}{% endif %}""")
    result = check()
    assert result.returncode
    assert "gallery/badge.html" in result.stderr
    assert "Pending" in result.stderr and "missing" in result.stderr


def test_orphan_gallery_example():
    example = Path("docs/gallery/unlisted.html")
    example.parent.mkdir()
    example.write_text("<button>Unknown</button>")
    result = check()
    assert result.returncode and "gallery/unlisted.html" in result.stderr


def test_foundation_migration_preserves_selector_boundaries():
    register("theme", "base.css:1", "page.html:1", "text-theme")
    replace(PAGE, "<p>Old</p>", '<p class="text-theme">Old</p>')
    add_source("base.css", ":root { --ink: blue } .text-theme { color: var(--ink) }")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#424 Palette"')
    git("add", ".")
    git("commit", "-qm", "existing theme")
    replace(REGISTRY, "#424 Palette", "@theme")
    css = Path("app/frontend/base.css")
    replace(css, "blue", "green")
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    replace(css, ".text-theme", ".page .text-theme")
    result = check()
    assert result.returncode and "override" in result.stderr


def test_theme_cannot_expand_startup_markup():
    register("theme", "base.css:1", "page.html:1", "text-theme")
    replace(PAGE, "<p>Old</p>", '<p class="text-theme">Old</p>')
    add_source("base.css", ".text-theme { color: blue }")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@theme"')
    add_source("templates/base.html", "<html><head><script>restore()</script></head>")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#424 Startup"')
    git("add", ".")
    git("commit", "-qm", "existing startup")
    replace(REGISTRY, "#424 Startup", "@theme")
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    replace(Path("app/frontend/templates/base.html"), "<head>", "<head><button>")
    result = check()
    assert result.returncode and "base.html:1" in result.stderr


def test_icon_paths_are_data_only():
    register("icon", "components/icon.html:2", "page.html:1", "icon(")
    replace(PAGE, "<p>Old</p>", '{{ icon("sun") }}')
    replace(REGISTRY, "#428 Heading", "@icon")
    icons = Path("app/frontend/templates/components/icon.html")
    icons.parent.mkdir()
    icons.write_text(
        "{% set paths = {'sun': 'M0 0h3'} %}\n"
        '{% macro icon(name) %}<svg aria-hidden="true"><path d="{{ paths[name] }}"/></svg>{% endmacro %}'
    )
    with REGISTRY.open("a") as out:
        print(
            '[ledger."templates/components/icon.html"]\n"1-1" = "@icon"\n"2-2" = "@icon"',
            file=out,
        )
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    replace(icons, "M0 0h3", "<button>")
    result = check()
    assert result.returncode and "icon.html:1" in result.stderr


def test_renderer_can_initialize_itself_only():
    register("bind", "render.js:1", "render.js:2", "bind(")
    add_source("render.js", "function bind() {}\nbind();")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-2" = "@bind"')
    generate()
    assert check().returncode == 0
    renderer = Path("app/frontend/render.js")
    replace(renderer, "bind();", "bind(document.createElement('button'));")
    assert "render.js:1" in check().stderr


def test_migrated_controls_cannot_add_parent_overrides():
    register("secondary-action", "base.css:1", "page.html:1", "btn-ghost")
    replace(PAGE, "<p>Old</p>", '<button class="btn-ghost">Cancel</button>')
    add_source("base.css", ".btn-ghost, .btn-ghost-accent { color: red }")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#425 Ghost and accent actions"')
    git("add", ".")
    git("commit", "-qm", "existing controls")
    replace(REGISTRY, "#425 Ghost and accent actions", "@secondary-action")
    generate()
    assert check().returncode == 0
    replace(
        Path("app/frontend/base.css"), ".btn-ghost-accent", ".page .btn-ghost-accent"
    )
    assert "override" in check().stderr


def test_interleaved_migration_preserves_whole_lines_in_one_range():
    css = Path("app/frontend/cards.css")
    before = ".before { color:red }"
    after = ".after { color:blue }"
    last = ".last { color:green }"
    add_source("cards.css", f"{before}\n.old {{ padding:1px }}\n{after}\n{last}")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-3" = "#428 Cards"\n"4-4" = "#428 Cards"')
    git("add", ".")
    git("commit", "-qm", "legacy cards")
    replace(
        REGISTRY, '"1-3" = "#428 Cards"\n"4-4" = "#428 Cards"', '"1-2" = "#428 Cards"'
    )
    css.write_text(f"{before}\n{after}")
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    for changed in (
        [before, after[:-1]],
        [before, ".after { color:red }"],
        [".extra {}", after],
        [before, before],
        [after, before],
        [before, last],
    ):
        css.write_text("\n".join(changed))
        result = check()
        assert result.returncode and "changed migration exception" in result.stderr

    replace(REGISTRY, '"1-2" = "#428 Cards"', '"1-3" = "#428 Cards"')
    css.write_text(f"{before}\n.extra {{}}\n{after}")
    assert "changed migration exception" in check().stderr


@pytest.mark.parametrize(
    "selector", ["body:has(.badge)", "html:has(.badge[open])", "html:has(#badge[open])"]
)
def test_only_retired_layout_selectors_transfer_once_to_their_owner(selector):
    if "#" in selector:
        replace(REGISTRY, 'scope = "Shared"', 'scope = "Shared"\nselector = "#badge"')
    add_source("cards.css", selector + " { margin:0 }")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#428 Layout"')
    git("add", ".")
    git("commit", "-qm", "legacy layout")
    replace(REGISTRY, "#428 Layout", "@badge")
    css = Path("app/frontend/cards.css")
    shared = selector + " { margin:1px }"
    css.write_text(shared)
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    for extra in (shared, ".local .badge { padding:0 }"):
        css.write_text(shared + extra)
        assert "override" in check().stderr
    css.write_text(selector + " { margin:0 }\n" + shared)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#428 Layout"\n"2-2" = "@badge"')
    assert "override" in check().stderr


def test_shared_layout_can_consolidate_existing_control_states():
    old = ".row .badge {} #private .badge {} #private .badge:focus {}"
    add_source("cards.css", old)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#428 Layout"')
    git("add", ".")
    git("commit", "-qm", "legacy field")
    replace(REGISTRY, "#428 Layout", "@badge")
    css = Path("app/frontend/cards.css")
    shared = ".row .badge {} .row .badge:focus {}"
    css.write_text(shared)
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    for extra in (
        shared,
        "#private .badge:focus {}",
        ".page .badge {}",
        ".row .badge:hover {}",
    ):
        css.write_text(shared + extra)
        assert "override" in check().stderr


def test_reassign_only_residual_work_of_a_retired_issue():
    replace(REGISTRY, '428 = "Shell"', '428 = "Shell"\n429 = "Library"')
    git("add", ".")
    git("commit", "-qm", "two rollout issues")
    replace(REGISTRY, "#428 Heading", "#429 Library heading")
    with REGISTRY.open("a") as out:
        print('[provenance]\n"#429 Library heading" = "#428 Heading"', file=out)
    generate()
    assert check().returncode
    replace(REGISTRY, '428 = "Shell"', "")
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    replace(PAGE, "<p>Old</p>", "<p>Replacement</p>")
    assert "changed migration exception" in check().stderr
    replace(PAGE, "<p>Replacement</p>", "<p>Old</p>")
    git("add", ".")
    git("commit", "-qm", "retired shell")
    replace(REGISTRY, "#429 Library heading", "#429 Unrelated")
    generate()
    assert check().returncode


@pytest.mark.parametrize(
    ("selector", "declared"),
    [
        ("body:has(.other)", ".other"),
        ("html:has(#other[open])", "#other"),
        ("html:has(#badge[open])", ".badge"),
    ],
)
def test_retired_viewport_selector_cannot_be_claimed_through_metadata(
    selector, declared
):
    add_source("cards.css", selector + " { margin:0 }")
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#428 Layout"')
    git("add", ".")
    git("commit", "-qm", "legacy layout")
    replace(REGISTRY, "#428 Layout", "@badge")
    replace(REGISTRY, 'scope = "Shared"', f'scope = "Shared"\nselector = "{declared}"')
    generate()
    assert "override" in check().stderr


@pytest.mark.parametrize(
    "override",
    [
        ".program .input-dialog { border-radius: 0 }",
        ".input-dialog { border-radius: 0 }",
        ".input-dialog input { color: red }",
        "{{ input_dialog('Draft', extra_class='local') }}",
        "{{ input_dialog('Draft')|replace('input-dialog', 'panel') }}",
        "{% filter replace('input-dialog', 'panel') %}{{ input_dialog('Draft') }}{% endfilter %}",
        '<dialog class="input-dialog"><input></dialog>',
    ],
)
def test_input_dialog_rejects_caller_overrides(override):
    replace(
        REGISTRY,
        'consumer = "badge("',
        'consumer = "input_dialog("\nselector = ".input-dialog"',
    )
    replace(BADGE, "badge(", "input_dialog(")
    replace(BADGE, '<b class="badge">', '<b class="input-dialog">')
    caller = "{{ input_dialog('Draft'|replace('Draft', 'Plan')) }}"
    replace(PAGE, '{{ badge("Draft") }}', caller)
    add_source("create.css", ".input-dialog { border-radius: 20px }")
    assert check().returncode == 0
    if override.startswith("."):
        add_source("plans.css", override)
        target = "plans.css"
    else:
        replace(PAGE, caller, caller + override)
        generate()
        target = "page.html"
    result = check()
    assert result.returncode and target in result.stderr


def test_page_composition_keeps_markup_inside_registered_calls():
    add_source("templates/base.html", '{{ badge("Header") }}')
    caller = '{% extends "base.html" %}{% block title %}Status{% endblock %}{% block content %}{{ badge("Draft") }}{% endblock %}'
    replace(PAGE, '{{ badge("Draft") }}', caller)
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    for extra in (
        "<button>Raw</button>",
        "{{ unknown() }}",
        "<script>render()</script>",
    ):
        replace(PAGE, caller, caller + extra)
        assert "page.html:2" in check().stderr
        replace(PAGE, caller + extra, caller)


def test_navigation_transfer_rejects_caller_overrides():
    register("main-navigation", "base.css:1", "page.html:1", "main-nav")
    replace(PAGE, "<p>Old</p>", '<nav class="main-nav">Main</nav>')
    original = ".main-nav { display:flex } .nav-link { color:red }"
    add_source("base.css", original)
    label = "#428 Site frame, brand and navigation"
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "{label}"')
    git("add", ".")
    git("commit", "-qm", "legacy navigation")
    replace(REGISTRY, label, "@main-navigation")
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    for extra in (
        ".nav-link { color:green }",
        ".account-menu .nav-link { color:green }",
        "@container (width < 59rem) { .page .main-nav { display:none } }",
    ):
        Path("app/frontend/base.css").write_text(original + extra)
        assert "override" in check().stderr


def test_registered_call_can_split_a_legacy_range_without_reusing_lines():
    PAGE.write_text('<p>Before</p>\n<p>Old</p>\n<p>After</p>\n{{ badge("Draft") }}\n')
    replace(REGISTRY, '"1-1" = "#428 Heading"\n"2-2"', '"1-3" = "#428 Heading"\n"4-4"')
    replace(REGISTRY, "page.html:2", "page.html:4")
    generate()
    git("add", ".")
    git("commit", "-qm", "legacy section")
    replace(PAGE, "<p>Old</p>", '{{ badge("New") }}')
    replace(
        REGISTRY,
        '"1-3" = "#428 Heading"',
        '"1-1" = "#428 Heading"\n"2-2" = "@badge"\n"3-3" = "#428 Heading"',
    )
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    valid = PAGE.read_text()
    for changed in (
        valid.replace("After", "Before"),
        valid.replace("After", "Old"),
        valid.replace("After", "New"),
        valid.replace("Before", "Old").replace("After", "Before"),
    ):
        PAGE.write_text(changed)
        assert "changed migration exception" in check().stderr


def test_collection_tile_inherits_only_retired_selectors_once():
    register("collection-tile", "catalog.css:1", "page.html:1", "tile-copy")
    replace(PAGE, "<p>Old</p>", '<div class="tile-copy">Title</div>')
    rule = ".light .tile-copy { padding-top: 18px; }"
    add_source("catalog.css", rule)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "#429 Tile title and copy"')
    git("add", ".")
    git("commit", "-qm", "existing card")
    replace(REGISTRY, "#429 Tile title and copy", "@collection-tile")
    generate()
    assert check().returncode == 0
    for extra in (rule, ".page .tile-copy {color:red}"):
        Path("app/frontend/catalog.css").write_text(rule + extra)
        assert "override" in check().stderr


@pytest.mark.parametrize(
    "component, parent, label",
    [
        ("preview-banner", "program-intro", "#430 Preview summary and cover"),
        ("preview-credit", "workout-intro", "#431 Tile and preview credit"),
    ],
)
def test_preview_cover_rejects_repeated_or_local_overrides(component, parent, label):
    register(component, "catalog.css:1", "page.html:1", component)
    replace(PAGE, "<p>Old</p>", f'<div class="{component}">Title</div>')
    rule = f".{parent} .{component} {{ align-content: end; }}"
    add_source("catalog.css", rule)
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "{label}"')
    git("add", ".")
    git("commit", "-qm", "existing preview")
    replace(REGISTRY, label, "@" + component)
    generate()
    assert check().returncode == 0
    git("add", ".")
    git("commit", "-qm", "registered preview")
    for extra in (rule, f".page .{component} {{color:red}}"):
        Path("app/frontend/catalog.css").write_text(rule + extra)
        assert "override" in check().stderr


def test_registered_macro_cannot_be_copied_into_a_second_range():
    BADGE.write_text(BADGE.read_text() * 2)
    replace(REGISTRY, '"1-3" = "@badge"', '"1-3" = "@badge"\n"4-6" = "@badge"')
    generate()
    result = check()
    assert result.returncode
    assert "duplicate" in result.stderr and "badge.html:4" in result.stderr


@pytest.mark.parametrize(
    "parent,stylesheet",
    [
        (".workout-builder", "editors.css"),
        (".reminder-sheet", "schedule.css"),
        ("#progress-view", "progress.css"),
        (".cardio-entry", "live-cardio.css"),
    ],
)
def test_field_accepts_named_density_but_rejects_registered_masks(parent, stylesheet):
    register("input-field", "base.css:1", "page.html:1", "input-field")
    replace(
        REGISTRY,
        'consumer = "input-field"',
        'consumer = "input-field"\nselector = ".input-field"',
    )
    replace(PAGE, "<p>Old</p>", '<input class="input-field" data-density="draft">')
    replace(REGISTRY, "#428 Heading", "@input-field")
    rule = '.input-field[data-density="draft"] { padding-inline:15px }'
    add_source("base.css", rule)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@input-field"')
    generate()
    assert check().returncode == 0
    git("add", ".")
    git("commit", "-qm", "register draft density")
    mask = parent + " .input-field { padding:10px }"
    css = Path("app/frontend/base.css")
    css.write_text(rule + mask)
    result = check()
    assert result.returncode and "override" in result.stderr and parent in result.stderr
    css.write_text(rule)
    add_source(stylesheet, mask)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@input-field"')
    generate()
    result = check()
    assert (
        result.returncode
        and "override" in result.stderr
        and stylesheet in result.stderr
    )


@pytest.mark.parametrize(
    "owner, path, macro_name, renderer, filename, function, mode",
    [
        (
            "progress-header",
            "progress/_header.html",
            "progress_header",
            "progress-navigation",
            "progress.js",
            "progressNavigation",
            "defer",
        ),
        (
            "schedule-controls",
            "components/schedule.html",
            "schedule_controls",
            "personal-schedule-controls",
            "schedule.js",
            "setupPersonalSchedule",
            "defer",
        ),
        (
            "training-suggestions",
            "home/_suggestions.html",
            "training_suggestions",
            "create-sheet",
            "training.js",
            "enhanceCreate",
            "defer",
        ),
        (
            "private-editor",
            "exercises/_picker.html",
            "private_editor",
            "embedded-creation",
            "private-editor.js",
            "openPrivateExercise",
            "defer",
        ),
        (
            "placement-template",
            "components/program_editor.html",
            "placement_template",
            "program-draft",
            "program-draft.js",
            "programDraft",
            'type="module"',
        ),
        (
            "routine-layout",
            "workouts/_positions.html",
            "routine_layout",
            "workout-dialogs",
            "workout-details.js",
            "setupWorkoutActions",
            "defer",
        ),
        (
            "draft-symbols",
            "components/workout_editor.html",
            "draft_symbols",
            "workout-draft",
            "workout-draft.js",
            "workoutDraft",
            'type="module"',
        ),
    ],
)
def test_editor_loads_only_its_registered_renderer_inside_its_macro(
    owner, path, macro_name, renderer, filename, function, mode
):
    source = PAGE.parent / path
    source.parent.mkdir()
    Path("app/frontend/static").mkdir()
    register(owner, path + ":1", "page.html:2", macro_name + "(")
    register(
        renderer,
        "static/" + filename + ":1",
        "static/" + filename + ":2",
        function + "(",
    )
    replace(
        PAGE, '{{ badge("Draft") }}', '{{ badge("Draft") }}{{ ' + macro_name + "() }}"
    )
    add_source("static/" + filename, f"function {function}() {{}}\n{function}();")
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-2" = "@{renderer}"')
    script = """<script MODE src="/static/FILE?v={{ asset_versions['FILE'] }}"></script>""".replace(
        "MODE", mode
    ).replace("FILE", filename)
    macro = "{% macro " + macro_name + "() %}" + script + "{% endmacro %}"
    add_source("templates/" + path, macro)
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "@{owner}"')
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    for extra in (
        script * 2,
        script.replace(filename, "other.js"),
        script.replace(mode, "async"),
        "<script>render()</script>",
    ):
        source.write_text(macro.replace(script, extra))
        assert "register scripts" in check().stderr
    source.write_text(script + macro.replace(script, ""))
    generate()
    assert "register scripts" in check().stderr


def test_workout_targets_inherit_only_their_retired_styles():
    register("draft-targets", "editors.css:1", "page.html:1", "draft-targets")
    replace(PAGE, "<p>Old</p>", '<div class="draft-targets">Sets</div>')
    rule = "#positions .draft-targets label { font-size:14px; }"
    add_source("editors.css", rule)
    label = "#434 Position summary and targets"
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "{label}"')
    git("add", ".")
    git("commit", "-qm", "existing targets")
    replace(REGISTRY, label, "@draft-targets")
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    for extra in (rule, ".page .draft-targets {color:red}"):
        Path("app/frontend/editors.css").write_text(rule + extra)
        assert "override" in check().stderr


@pytest.mark.parametrize(
    "owner,filename,function",
    [
        ("filter-updates", "progress.js", "bindProgressFilters"),
        ("attempt-selection", "progress.js", "bindAttempts"),
        ("visit-preview", "schedule.js", "previewVisit"),
        ("elapsed-clock", "session-dialogs.js", "elapsedClock"),
        ("set-save", "active-session.js", "initializeSetRow"),
        ("timer-clock", "cardio-timers.js", "updateClocks"),
        ("timer-refresh", "cardio-timers.js", "offerSessionRefresh"),
        ("live-measurements", "active-session.js", "showCardioResult"),
        ("correction-dialog", "session-review.js", "resultReview"),
        ("queue-row", "active-session.js", "queueItem"),
        ("start-request", "session-dialogs.js", "listenForStarts"),
        ("workout-position", "workout-draft.js", "position"),
        ("exercise-match", "workout-details.js", "renderExerciseMatch"),
    ],
)
def test_workout_renderer_cannot_be_duplicated(owner, filename, function):
    Path("app/frontend/static").mkdir()
    register(owner, f"static/{filename}:1", f"static/{filename}:2", function + "(")
    renderer = f"function {function}() {{}}\n{function}();"
    add_source("static/" + filename, renderer + "\n" + renderer)
    replace(
        REGISTRY,
        '"1-1" = "@badge"',
        f'"1-2" = "@{owner}"\n"3-4" = "@{owner}"',
    )
    generate()
    result = check()
    assert "duplicate" in result.stderr and f"{filename}:3" in result.stderr


def test_layout_migration_cannot_claim_shared_field_styles():
    register("workout-fields", "base.css:1", "page.html:1", "workout-fields")
    replace(PAGE, "<p>Old</p>", '<div class="workout-fields">Settings</div>')
    rule = ".workout-fields :is(.input-field, .select-field) { background: red; }"
    label = "#437 Workout fields shared with reminders #439"
    add_source("base.css", rule)
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "{label}"')
    git("add", ".")
    git("commit", "-qm", "existing layout")
    replace(REGISTRY, label, "@workout-fields")
    generate()
    result = check()
    assert result.returncode and "workout-fields" in result.stderr


def test_program_form_cannot_claim_hero_styles():
    register("program-form", "program-editor.css:1", "page.html:1", "program-form")
    replace(PAGE, "<p>Old</p>", '<div class="program-form">My plan</div>')
    rule = (
        ".program-form { display:grid; } #program-draft .draft-hero { padding:24px; }"
    )
    label = "#435 Tablet and phone positioning"
    add_source("program-editor.css", rule)
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "{label}"')
    git("add", ".")
    git("commit", "-qm", "existing draft")
    replace(REGISTRY, label, "@program-form")
    generate()
    result = check()
    assert "override" in result.stderr and "program-editor.css" in result.stderr


def test_program_cover_cannot_copy_or_extend_an_inherited_selector():
    register("program-cover", "plans.css:1", "page.html:1", "plan-cover")
    replace(PAGE, "<p>Old</p>", '<header class="plan-cover">Program</header>')
    rule = ".plan-cover .headline { width:85%; }"
    add_source("plans.css", rule)
    label = "#436 Run status, facts, counts and cover actions"
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "{label}"')
    git("add", ".")
    git("commit", "-qm", "existing cover")
    replace(REGISTRY, label, "@program-cover")
    generate()
    result = check()
    assert result.returncode == 0, result.stderr
    git("add", ".")
    git("commit", "-qm", "register cover")
    for extra in (rule, ".page .plan-cover {color:red}"):
        Path("app/frontend/plans.css").write_text(rule + extra)
        failure = check()
        assert failure.returncode and "plans.css:1 (program-cover)" in failure.stderr
        assert "override" in failure.stderr or "private selector" in failure.stderr


@pytest.mark.parametrize(
    "owner,root,legacy,selector",
    [
        (
            "active-training",
            "training-cover",
            "Training cover and card",
            ".training-cover .btn-primary",
        ),
        (
            "program-header",
            "dashboard-program-header",
            "Training status and hover",
            ".training-card .dashboard-program-header h2",
        ),
        (
            "program-header",
            "dashboard-program-header",
            "Compact dashboard header",
            ".program-grid .dashboard-program-header h2",
        ),
        (
            "program-header",
            "dashboard-program-header",
            "Responsive training card and rest advice",
            ".program-grid .training-card:only-child .dashboard-program-header h2",
        ),
        (
            "program-header",
            "training-card",
            "Progress and recommendation details",
            ".training-card .run-status form button",
        ),
        (
            "workout-suggestion",
            "training-card",
            "Progress and recommendation details",
            ".training-card .run-status form button",
        ),
    ],
)
def test_training_layout_cannot_keep_control_overrides(owner, root, legacy, selector):
    register(owner, "dashboard.css:1", "page.html:1", root)
    replace(PAGE, "<p>Old</p>", f'<div class="{root}">Active</div>')
    label = f"#438 {legacy}"
    add_source("dashboard.css", selector + " { font-size:30px; }")
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "{label}"')
    git("add", ".")
    git("commit", "-qm", "legacy training cover")
    replace(REGISTRY, label, "@" + owner)
    generate()
    result = check()
    assert result.returncode and "dashboard.css:1" in result.stderr
    assert selector in result.stderr


def test_progress_response_cannot_copy_filters():
    partial = "progress/_overview.html"
    (PAGE.parent / "progress").mkdir()
    register("overview-response", partial + ":1", partial + ":1", "progress-view")
    add_source("templates/" + partial, '<div id="progress-view"></div>')
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@overview-response"')
    generate()
    assert check().returncode == 0
    replace(
        PAGE.parent / partial,
        "</div>",
        '<dialog aria-label="Custom dates">Apply</dialog></div>',
    )
    result = check()
    assert result.returncode and "reuse Progress controls" in result.stderr


def test_progress_summary_cannot_copy_a_metric_card():
    partial = "progress/_plan_totals.html"
    (PAGE.parent / "progress").mkdir()
    register("plan-totals", partial + ":1", partial + ":1", "plan-totals")
    add_source("templates/" + partial, '<section class="plan-totals"></section>')
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@plan-totals"')
    generate()
    assert check().returncode == 0
    replace(
        PAGE.parent / partial,
        "</section>",
        '<article class="progress-metric"><strong>2 sets</strong></article></section>',
    )
    result = check()
    assert result.returncode and "metric-card" in result.stderr


def test_metric_card_rejects_plan_specific_styles():
    register("metric-card", "progress.css:1", "page.html:1", "progress-metric")
    replace(PAGE, "<p>Old</p>", '<article class="progress-metric">2 sets</article>')
    replace(REGISTRY, "#428 Heading", "@metric-card")
    rule = ".progress-metric { padding:18px }"
    add_source("progress.css", rule)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@metric-card"')
    generate()
    assert check().returncode == 0
    git("add", ".")
    git("commit", "-qm", "register shared card")
    mask = ".plan-totals .progress-metric { padding:10px }"
    Path("app/frontend/progress.css").write_text(rule + mask)
    result = check()
    assert (
        result.returncode
        and "override" in result.stderr
        and mask.split(" {")[0] in result.stderr
    )


@pytest.mark.parametrize(
    ("owner", "root"), [("training-frame", "session-shell"), ("set-row", "set-row")]
)
def test_training_frame_cannot_add_controls(owner, root):
    page = "sessions/active.html"
    (PAGE.parent / "sessions").mkdir()
    register(owner, page + ":1", page + ":1", root)
    add_source("templates/" + page, f'<div class="{root}"><button>Log</button></div>')
    replace(REGISTRY, '"1-1" = "@badge"', f'"1-1" = "@{owner}"')
    generate()
    result = check()
    assert result.returncode and owner in result.stderr


def test_set_stepper_rejects_local_field_override():
    register("effort-stepper", "sessions.css:1", "page.html:1", "step-controls")
    replace(PAGE, "<p>Old</p>", '<div class="step-controls">Reps</div>')
    replace(REGISTRY, "#428 Heading", "@effort-stepper")
    rule = ".step-controls { display:grid }"
    add_source("sessions.css", rule)
    replace(REGISTRY, '"1-1" = "@badge"', '"1-1" = "@effort-stepper"')
    generate()
    assert check().returncode == 0
    git("add", ".")
    git("commit", "-qm", "register stepper")
    mask = ".step-controls .input-field"
    Path("app/frontend/sessions.css").write_text(rule + mask + " { padding:0 }")
    result = check()
    assert result.returncode and "sessions.css:1" in result.stderr
    assert mask in result.stderr
