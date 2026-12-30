"""Constrain what a registered range can own outside its implementation."""

import re

from ui_registry import location


ESCAPE = re.compile(
    r"\|\s*safe\b|\b(?:caller|Markup)\s*\(|\bautoescape\s+false"
    r"|\b\w*(?:class(?:es|name)?|style|html|attrs)\s*="
    r"(?!=)(?!\s*[\"'])"
    r"|\b(?:innerHTML|outerHTML)\s*=|\.insertAdjacentHTML\s*\(",
    re.I,
)


def template(path, key, entry, text, source, components):
    if re.search(r"{%[- ]*extends\b|<(?:html|body|head)\b", text, re.I):
        return "compose the page from components"
    if re.search(r"<(?:script|style)\b|\son\w+\s*=", text, re.I):
        return "register scripts and styles separately from template markup"
    for attr, expression in re.findall(
        r"""\b(class|style)\s*=\s*["'][^>]*?{{(.*?)}}""", text, re.S
    ):
        if attr == "class" and re.fullmatch(
            r"""\s*['"][\w -]+['"]\s+if\s+.+?\s+else\s+['"][\w -]+['"]\s*""",
            expression,
            re.S,
        ):
            continue
        if attr == "style" and re.search(r"\|int\b.*\|(?:min|max)\b", expression):
            continue
        return "use named variants or bounded numeric style inputs"
    macro = re.search(r"{%[- ]*macro\s+(\w+)\((.*?)\)", text, re.S)
    if macro:
        if (
            path != source
            or macro[1] + "(" != entry["consumer"]
            or len(re.findall(r"{%[- ]*macro\b", text)) != 1
        ):
            return "register each macro at its definition"
        if re.search(r"\b\w*(?:class(?:es|name)?|style|html|attrs)\b", macro[2], re.I):
            return "replace arbitrary markup or styling inputs with named variants"
        if not re.fullmatch(
            r"\s*{%[- ]*macro\b.*{%[- ]*endmacro\s*-?%}\s*", text, re.S
        ):
            return "keep private markup inside the registered macro"
        return
    if source.endswith(".css"):
        token = re.escape(entry["consumer"])
        if not re.fullmatch(
            rf"""\s*<([a-z][\w-]*)\s+[^<>]*?class=["']{token}["'][^<>]*>[^<>]*(?:</\1>)?\s*""",
            text,
        ) or re.search(r"\b(?:style|on\w+)\s*=", text, re.I):
            return "use one native control with only its registered class"
        return
    if path == source and not entry["consumer"].endswith("("):
        return
    if path == entry.get("fragment") and entry["consumer"] in text:
        return
    if re.search(r"\b\w*(?:class(?:es|name)?|style|html|attrs)\s*=", text, re.I):
        return "remove caller styling or HTML arguments"
    tokens = {c["consumer"] for c in components.values()}
    calls = re.findall(r"{{\s*(\w+\()", text)
    if (
        entry["consumer"] not in calls
        or set(calls) - tokens
        or re.search(r"<|{%\s*(?:include|macro|call)\b", text)
    ):
        return "compose registered calls only or register a separate implementation"


def validate_regions(registry, files, regions, original_regions):
    components = registry["component"]
    for path, first, label, lines in regions:
        if not label.startswith("@"):
            continue
        key = label[1:]
        entry = components[key]
        source, _, _ = location(files, key, "source", entry["source"])
        text = "\n".join(lines)
        problem = None
        if ESCAPE.search(text):
            problem = "replace arbitrary markup and style inputs with named variants"
        elif path.startswith("templates/"):
            problem = template(path, key, entry, text, source, components)
        elif path.endswith(".css"):
            # Existing compound selectors may keep their declarations.
            # Never grant a new parent selector through registry metadata.
            existing = [
                selector
                for old_path, _, owner, block in original_regions
                if old_path == path and owner == label
                for selector in css_selectors("\n".join(block))
            ]
            problem = stylesheet(entry, text, existing)
        elif path != source:
            token = entry["consumer"]
            if not token.endswith("(") or not re.fullmatch(
                r"\s*" + re.escape(token) + r"[^();<>]*\);?\s*", text
            ):
                problem = "invoke the registered renderer without caller markup"
        elif entry.get("definition", entry["consumer"]) not in text:
            problem = "register a separate renderer at its source"
        if problem:
            raise ValueError(f"{path}:{first} ({key}): {problem}")


def css_selectors(text):
    rules = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for group in re.findall(r"([^{}]+)\{", rules):
        if not group.strip().startswith("@media "):
            yield from (selector.strip() for selector in group.split(","))


def stylesheet(entry, text, existing):
    root = entry.get("selector", "." + entry["consumer"].removesuffix("("))
    selectors = list(css_selectors(text))
    if not selectors:
        return "register complete CSS rules"
    for selector in selectors:
        if selector in existing:
            existing.remove(selector)
            continue
        if not re.fullmatch(re.escape(root) + r"(?:[\s:>\[].*)?", selector):
            return f"remove caller override {selector!r} and style {root} at its owner"
        if re.search(r"[.#][\w-]+", selector[len(root) :]):
            return f"keep {selector!r} within {root} or register a private selector"


def check_deprecated(previous, original, registry, files):
    from collections import Counter

    for key, entry in registry["component"].items():
        old = previous["component"].get(key, {})
        if "deprecated" not in (entry["status"], old.get("status")):
            continue
        token = entry["consumer"]
        for path, lines in files.items():
            prior = Counter(original.get(path, []))
            for number, line in enumerate(lines, 1):
                if token in line:
                    prior[line] -= 1
                    if prior[line] < 0:
                        raise ValueError(
                            f"{path}:{number}: replace deprecated {key} with {entry['alternatives']}"
                        )
