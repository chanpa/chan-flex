"""Resolve UI registrations to their implementation, callers and checks."""

import ast
import re
from html.parser import HTMLParser
from pathlib import Path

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


def html_attributes(attrs):
    # Browsers keep the first occurrence of a duplicate attribute.
    return dict(reversed(attrs))


class ClassExample(HTMLParser):
    def __init__(self, line, token, allow_conditional):
        super().__init__()
        self.line = line
        self.token = token
        self.allow_conditional = allow_conditional
        self.found = False

    def handle_starttag(self, tag, attrs):
        first, _ = self.getpos()
        last = first + self.get_starttag_text().count("\n")
        if not first <= self.line <= last:
            return
        classes = html_attributes(attrs).get("class") or ""
        if self.token in classes.split():
            self.found = True
        elif self.allow_conditional:
            # The index includes literal Jinja alternatives. Registered examples
            # still require the class itself.
            branch = r"""(?:{{\s*|\belse\s+)["']([^"']+)["']"""
            alternatives = [classes] + [
                value for name, value in attrs if name == "jinja-class" and value
            ]
            for value in alternatives:
                if self.token in value.split() or any(
                    self.token in alternative.split()
                    for alternative in re.findall(branch, value)
                ):
                    self.found = True


JS_TOKENS = re.compile(
    r"""//[^\n]*|/\*.*?\*/|(["'\x60])(?:\\.|(?!\1).)*\1|[{}]""", re.S
)


def blank(match):
    return re.sub(r"[^\n]", " ", match[0])


def example_source(caller, lines, class_example):
    source = "\n".join(lines)
    if caller.endswith((".js", ".mjs")):

        def javascript(match):
            token = match[0]
            if token.startswith("/") or "\n" in token:
                return blank(match)
            if match[1] and not class_example:
                return blank(match)
            return token

        return JS_TOKENS.sub(javascript, source)
    if caller.startswith("templates/"):
        source = re.sub(r"{#.*?#}|<!--.*?-->", blank, source, flags=re.S)
        if not class_example:
            # Follow call sites through literal Jinja "from ... import X as Y".
            for imports in re.findall(
                r"{%-?\s*from\s+[^%]+?\s+import\s+([^%]+)%}", source
            ):
                for name, alias in re.findall(r"(\w+)\s+as\s+(\w+)", imports):
                    source = re.sub(rf"(?<![.\w]){alias}(?=\()", name, source)
        return source
    return source


def is_consumer(entry, text):
    text = re.sub(r"{#.*?#}|<!--.*?-->|/\*.*?\*/", "", text)
    if text.lstrip().startswith(("//", "{#", "<!--", "/*")):
        return False
    token = entry["consumer"]
    end = "" if token.endswith("(") else r"(?![\w-])"
    return (
        re.search(r"(?<![\w-])" + re.escape(token) + end, text)
        and "macro " not in text
        and "function " not in text
    )


def is_example(entry, caller, lines, line, *, allow_conditional=False):
    class_example = entry["source"].split(":")[0].endswith(".css")
    source = example_source(caller, lines, class_example)
    text = source.split("\n")[line - 1]
    if caller.endswith(".css") or not is_consumer(entry, text):
        return False
    if not class_example:
        return True
    if caller.endswith(".js"):
        if allow_conditional:
            text = re.sub(r"^\s*else\s+", "", text)
        token = re.escape(entry["consumer"])
        literal = f"""(?:"{token}"|'{token}')"""
        receiver = r"\s*[\w$]+(?:\.[\w$]+)*\."
        applications = (
            rf"className\s*=\s*{literal}",
            rf"classList\.add\(\s*{literal}\s*\)",
            rf"""setAttribute\(\s*(?:"class"|'class')\s*,\s*{literal}\s*\)""",
        )
        return any(
            re.fullmatch(receiver + application + r"\s*;?\s*", text)
            for application in applications
        )
    if caller.startswith("templates/"):
        # A class attribute can be on a continuation line of an opening tag.
        markup = ClassExample(line, entry["consumer"], allow_conditional)
        if allow_conditional:
            # Mutually exclusive class attributes are separate index sites.
            # Preserve line numbers when removing the surrounding Jinja tags.
            source = re.sub(
                r"({%-?\s*(?:else|elif)\b[^%]*%}\s*)class(?=\s*=)",
                r"\1jinja-class",
                source,
                flags=re.S,
            )
            source = re.sub(r"{%.*?%}", blank, source, flags=re.S)
        markup.feed(source)
        return markup.found
    return False


def registrations(registry, files, owners):
    unknown = registry.keys() - {
        "ledger",
        "component",
        "dialog",
        "duplicates",
    }
    if unknown:
        raise ValueError(f"remove unsupported sections {sorted(unknown)}")
    for source in registry["dialog"]["source"]:
        location(files, "dialog", "source", source)
    verify("dialog", registry["dialog"]["verify"])
    for (path, line), key in owners.items():
        if key not in registry["component"]:
            raise ValueError(f"{path}:{line}: register missing component ID {key}")
    for path in Path("docs/gallery").glob("*.html"):
        if "gallery" not in registry["component"].get(path.stem, {}):
            raise ValueError(
                f"{path}: register its gallery states or remove the example"
            )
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
        extras = (
            entry.keys()
            - set(FIELDS)
            - {"definition", "fragment", "selector", "gallery"}
        )
        if "gallery" in entry:
            states = entry["gallery"]
            if not (
                isinstance(states, list)
                and states
                and all(isinstance(s, str) and s.strip() for s in states)
                and len(states) == len(set(states))
            ):
                raise ValueError(f"{key}: supply distinct gallery state names")
            scenario = Path(f"docs/gallery/{key}.html")
            if not scenario.is_file() or not scenario.read_text().strip():
                raise ValueError(f"{key}: add an example to {scenario}")
        if extras:
            raise ValueError(f"{key}: remove unsupported fields {sorted(extras)}")
        if entry["status"] not in {"current", "deprecated"}:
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
        caller, number, _ = location(files, key, "example", entry["example"])
        if not is_example(entry, caller, files[caller], number):
            raise ValueError(
                f"{key}: replace obsolete example {entry['example']} with a real caller"
            )
        verify(key, entry["verify"])


def check_reachable(files, references):
    for path in references:
        if path not in files:
            raise ValueError(f"register missing source or fix reference to {path}")
    # None denotes a route or application response. A dormant cycle of
    # includes cannot make its own examples count as production callers.
    reached = {None, "input_styles.css"}
    pending = {
        path
        for path in files
        if path.startswith(("templates/", "static/"))
        or ("input_styles.css" in files and path.endswith(".css"))
    } - reached
    while pending:
        found = {
            path
            for path in pending
            if any(caller in reached for caller, _ in references.get(path, ()))
        }
        if not found:
            raise ValueError(
                f"remove orphan sources or restore production calls to {sorted(pending)}"
            )
        pending -= found
        reached.update(found)
