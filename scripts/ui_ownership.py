"""Constrain what a registered range can own outside its implementation."""

import re
from collections import Counter, defaultdict
from html.parser import HTMLParser

from ui_registry import JS_TOKENS, html_attributes, location


ESCAPE = re.compile(
    r"\|\s*safe\b|\b(?:caller|Markup)\s*\(|\bautoescape\s+false"
    r"|\b\w*(?:class(?:es|name)?|style|html|attrs)\s*="
    r"(?!=)(?!\s*[\"'])"
    r"|\b(?:innerHTML|outerHTML)\s*=|\.insertAdjacentHTML\s*\(",
    re.I,
)


def style_expressions(text):
    for attr, _, value in re.findall(
        r"""\s(class|style)\s*=\s*(["'])((?:{{.*?}}|(?!\2|{{).)*)\2""",
        text,
        re.S | re.I,
    ):
        for expression in re.findall(r"{{(.*?)}}", value, re.S):
            yield attr.lower(), expression


class ComponentMarkup(HTMLParser):
    def __init__(self, components):
        super().__init__()
        self.classes = {
            entry["consumer"]
            for entry in components.values()
            if entry["source"].split(":")[0].endswith(".css")
        }
        self.override = None
        self.stack = []
        self.roots = []

    def handle_starttag(self, tag, attrs):
        attrs = html_attributes(attrs)
        if not self.stack:
            self.roots.append((tag, attrs))
        if (
            tag
            not in "area base br col embed hr img input link meta param source track wbr".split()
        ):
            self.stack.append(tag)
        classes = (attrs.get("class") or "").split()
        for name in classes:
            if name in self.classes and (len(classes) != 1 or "style" in attrs):
                self.override = f"remove caller styling on .{name}"

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def owns_fragment(self, token):
        if self.stack or not self.roots:
            return False
        *support, (_, attrs) = self.roots
        return all(tag == "template" for tag, _ in support) and (
            attrs.get("id") == token or token in (attrs.get("class") or "").split()
        )


def renders_directly(text, start):
    # Filters inside arguments are data. The outer call must end the output.
    depth = 1
    for token in re.finditer(r"""(["'])(?:\\.|(?!\1).)*\1|[()]""", text[start:], re.S):
        if token[0] == "(":
            depth += 1
        elif token[0] == ")":
            depth -= 1
            if not depth:
                return re.match(r"\s*-?}}", text[start + token.end() :])
    return False


# Fixed boundaries around the remaining Set, timer and review implementations.
# Keep versioned imports, route composition and shared bindings literal. No
# additional controls or statements can enter these ranges.
TRAINING_BOUNDARIES = {
    ("static/cardio-timers.js", "timer-bindings"): {
        """const finishForm = document.getElementById("finish-form");
const finishDialog = document.getElementById("finish-timer-dialog");
const finishStatus = document.getElementById("finish-status");
const dialogStatus = finishDialog.querySelector('[role="status"]');
const timerCards = new Map();
let timers = {};
let sampledAt = Date.now();
let pending = false;
let reviewedTimer;""",
    },
    ("static/active-session.js", "duration-entry"): {
        """const durationParts = ["hours", "minutes", "seconds"];""",
    },
    ("static/active-session.js", "cardio-rate"): {
        """// Match the recorded result's round-to-even formatting. Pass enough digits
// to distinguish an exact tie from a value just above or below it.
const rateOptions = { useGrouping: false, roundingMode: "halfEven" };
const paceSeconds = new Intl.NumberFormat("en-US", { ...rateOptions, maximumFractionDigits: 0 });
const speedKmh = new Intl.NumberFormat("en-US", {
  ...rateOptions, minimumFractionDigits: 1, maximumFractionDigits: 1,
});""",
    },
    ("static/active-session.js", "training-setup"): {
        """export function initializeTraining({resultReview, lastResultText}) {
  const dock = document.querySelector(".session-dock");
  const next = document.getElementById("up-next");
  const log = document.getElementById("log-effort");
  const order = document.getElementById("session-order");
  const progress = document.getElementById("session-progress");
  const effortSelector = "[data-set-url], [data-cardio-url], [data-read-only-cardio], [data-pending-choice]";
  const finish = document.getElementById("finish-form");
  const timerReview = document.querySelector("[data-unfinished]");
  initializeSteps();
  initializeHoldPreferences();
  initializeRest();
  let selected;

  const summary = document.getElementById("all-logged");
  const back = document.getElementById("return-to-review");
  const reviewResult = resultReview(corrections, card => {
    if (!summary.hidden) {
      refreshTotals();
      updateSummaryItem(card);
    }
    updateAction();
  });
  const undo = document.getElementById("undo-result");
  initializeLastResult(undo, jump, reviewResult, lastResultText);
  let correcting = false;""",
        "const summaryItems = new WeakMap();",
        """let active;
  const dialog = document.getElementById("order-dialog");
  const lineup = document.getElementById("session-lineup");
  const reorder = document.getElementById("reorder");
  const review = document.getElementById("session-end");
  const notes = document.getElementById("session-notes");""",
        """const headerFinish = finish.querySelector("[data-review]");""",
        "let fromSidebar = false;",
        "}",
    },
    ("static/active-session.js", "card-bindings"): {
        """const exerciseList = document.getElementById("exercise-list");
const setRowSelector = "[data-set-url]";
const cardioFormSelector = "[data-cardio-url]";
// A correction sheet uses the row's existing request, retry and conflict handling.
const corrections = new WeakMap();""",
        """for (const card of exerciseCards()) initializeExercise(card);

const queueCards = new WeakMap();""",
    },
    ("static/active-session.js", "queue-row"): {
        """const completed = row => row.hasAttribute("data-completed");
  const unfinished = row => !completed(row);
  const runningTimer = () => exerciseList.querySelector('[data-state=running]:not([hidden])');
  const number = value => String(value).padStart(2, "0");""",
    },
    ("templates/sessions/active.html", "training-frame"): (
        "</div>",  # Scroll area
        "</div>",  # Logger
        "</div>",  # Header
        """{% include "sessions/_options.html" %}""",
        """</div>
    </div>
    {% if use_timers %}""",
        """<div class="session-layout">
            <div class="session-logger min-w-0">
                <div class="log-scroll">""",
        """<script
            type="module"
            src="/static/cardio-timers.js?v={{ asset_versions['cardio-timers.js'] }}"
        ></script>
    {% endif %}
    <script defer src="/static/vendor/sortable-1.15.2.min.js"></script>
    <script type="module">
        import "/static/exercise-guide.js?v={{ asset_versions['exercise-guide.js'] }}";
        import { initializeTraining } from "/static/active-session.js?v={{ asset_versions['active-session.js'] }}";
        import * as review from "/static/session-review.js?v={{ asset_versions['session-review.js'] }}";
        initializeTraining(review);
    </script>
{% endblock %}""",
        """{% extends "base.html" %}
{% import "sessions/_cardio.html" as cardio_ui %}
{% block title %}{{ ws.display_workout_name }} — In Progress{% endblock %}

{% block content %}
    {% from "sessions/_review.html" import logged_review, finish_review, finish_status %}
    {% from "sessions/_navigation.html" import attempt_title, finish_launcher, training_progress, training_symbols, exercise_navigation, training_target, next_exercise, workout_queue %}
    {% from "sessions/_sets.html" import resistance_review, movement_note, set_strip, set_position, rest_marker, set_history, set_fields, effort_notes, discomfort, saved_bar, logging_dock %}
    <div class="session-shell">
        <div class="session-bar">""",
    ),
    ("templates/sessions/active.html", "exercise-card"): {
        """</div>
                        {% endfor %}
                    </div>""",
        """<div
                        id="exercise-list"
                        data-result-revision="{{ ws.result_revision }}"
                        {% if ws.undo_result_id %}data-undo-result="{{ ws.undo_result_id }}"{% endif %}
                        data-order-url="/sessions/{{ ws.id }}/order"
                    >
                        {% for card in cards %}
                            {% set choices = card.choices %}
                            {% set we = card.workout_exercise %}
                            {% set target = card.target %}
                            {% set cardio = card.cardio %}
                            <div
                                class="live-exercise"
                                id="exercise-{{ card.workout_exercise_id }}"
                                data-exercise-card
                                data-name="{{ 'Choose an exercise' if choices else card.prescribed_name or we.prescribed_name if we else 'Removed exercise' }}"
                                {% if card.selection_id %}data-selection-id="{{ card.selection_id }}"{% endif %}
                                data-exercise-id="{{ card.workout_exercise_id }}"
                                {% if card.completion_index is not none %}data-completion-index="{{ card.completion_index }}"{% endif %}
                            >
                                {% include "sessions/_exercise.html" %}
                                {% if target and card.sets %}
                                    <div class="target-line">""",
        "{% if card.review_resistance %}",
        """{% endif %}
                                    </div>
                                {% endif %}""",
        """{% if cardio and cardio.editable %}
                                    {{ cardio_ui.active(cardio, ws.id, card.workout_exercise_id) }}
                                {% elif cardio %}
                                    <div
                                        data-read-only-cardio
                                        data-completed
                                        data-saved-measurements="{{ cardio.result.actuals|tojson|forceescape }}"
                                    >
                                        {{ cardio_ui.read_only(cardio) }}
                                    </div>
                                {% endif %}""",
    },
    ("templates/sessions/active.html", "set-row"): {
        """<div class="set-editors">
                                        {% for row in card.sets %}
                                            {% set s = row.set %}
                                            {% set timed = target and target.seconds %}
                                            <div
                                                class="set-row"
                                                id="set-{{ s.id }}"
                                                data-set-url="/sessions/{{ ws.id }}/sets/{{ s.id }}"
                                                data-set-number="{{ s.set_number }}"
                                                data-side="{{ s.side if s.side != 'together' else '' }}"
                                                {% if s.completed %}data-completed{% endif %}
                                            >""",
        "{% if timed and not s.completed %}",
        """</div>
                                        {% endfor %}
                                    </div>
                                {% endif %}""",
    },
    ("templates/base.html", "start-request"): {
        """<script src="/static/session-dialogs.js?v={{ asset_versions['session-dialogs.js'] }}"></script>
        {% endif %}""",
    },
    ("templates/sessions/_options.html", "training-heading"): {
        "</dialog>",
        """<dialog
    class="panel"
    data-training-dialog
    id="result-review"
    aria-labelledby="result-heading"
>
    {{ training_heading("result-heading", "") }}""",
    },
}


def template(path, key, entry, text, source, components):
    if path in {
        "templates/sessions/_exercise.html",
        "templates/sessions/_sets.html",
        "templates/sessions/_options.html",
    }:
        text = re.sub(r'^({% from "[\w./]+" import [\w, ]+ %}\n)+', "", text)
    if path == "templates/base.html":
        if key == "page-frame" and text.strip() == (
            '<main id="content" tabindex="-1" class="py-6 sm:py-10">\n'
            "            {% block content %}{% endblock %}\n"
            "        </main>"
        ):
            return
        if key == "theme" and text.split() == ["</body>", "</html>"]:
            return
        if key == "account-behavior" and source == "static/account.js":
            expected = """{% if current_user %}
            <script src="/static/account.js?v={{ asset_versions['account.js'] }}"></script>
        {% endif %}"""
            if text.strip() == expected:
                return
    if (path, key) == ("templates/components/preview.html", "preview-dialog"):
        if (
            components["preview-navigation"]["source"].split(":")[0]
            == "static/preview.js"
        ):
            text = text.removesuffix(
                """<script src="/static/preview.js?v={{ asset_versions['preview.js'] }}"></script>"""
            )
    if (path, key) == ("templates/base.html", "library-return"):
        # Export the three search suffixes with their return helper.
        text = re.sub(
            r"^(?: *{% set (?:library_term|library_suffix|library_append) = [^<>{}]+ %}\n){3}",
            "",
            text,
        )
    if (path, key) == ("templates/components/draft_picker.html", "draft-picker"):
        if (
            components.get("picker-row", {}).get("source", "").split(":")[0]
            == "static/draft-picker.js"
        ):
            text = text.replace(
                """<script src="/static/draft-picker.js?v={{ asset_versions['draft-picker.js'] }}"></script>""",
                "",
                1,
            )
    if (path, key) == ("templates/progress/_header.html", "progress-header"):
        text = text.replace(
            '<script defer src="/static/vendor/htmx-2.0.4.min.js"></script>', "", 1
        )
    if (
        path.startswith("templates/progress/")
        and key.endswith("-response")
        and re.search(r"<(?:dialog|form|input|label|select|button)\b", text, re.I)
    ):
        return "reuse Progress controls inside the response layout"
    if key != "metric-card" and re.search(
        r"""\bclass\s*=\s*["'][^"']*\b(?:progress-metric|metric-label|metric-delta)\b""",
        text,
    ):
        return "reuse metric-card for Progress summaries"
    # Only allow the existing fragment selection after progress_header().
    if path.startswith("templates/progress/") and path != source:
        routes = {
            "overview": """{% if tab == 'programs' %}
        {% include "progress/_programs.html" %}
    {% else %}
        {% include "progress/_overview.html" %}
    {% endif %}""",
            "exercises": '{% include "progress/_exercise.html" %}',
            "workouts": '{% include "progress/_workouts.html" %}',
        }
        name = path.removeprefix("templates/progress/").removesuffix(".html")
        if name in routes and key == name + "-response":
            partial = "exercise" if name == "exercises" else name
            if (
                source == f"templates/progress/_{partial}.html"
                and text.strip() == routes[name] + "\n{% endblock %}"
            ):
                return
            return "compose Progress from registered responses only"
    # Only the owning macro can load its versioned external renderer.
    asset = {
        ("templates/progress/_header.html", "progress-header"): (
            "progress.js",
            "progress-navigation",
        ),
        ("templates/sessions/_history.html", "history-filters"): (
            "history.js",
            "history-behavior",
        ),
        ("templates/components/schedule.html", "schedule-controls"): (
            "schedule.js",
            "personal-schedule-controls",
        ),
        ("templates/home/_suggestions.html", "training-suggestions"): (
            "training.js",
            "create-sheet",
        ),
        ("templates/workouts/_positions.html", "routine-layout"): (
            "workout-details.js",
            "workout-dialogs",
        ),
        ("templates/programs/_details.html", "program-settings"): (
            "program-detail.js",
            "program-preferences",
        ),
        ("templates/components/program_editor.html", "placement-template"): (
            "program-draft.js",
            "program-draft",
        ),
        ("templates/components/workout_editor.html", "draft-symbols"): (
            "workout-draft.js",
            "workout-draft",
        ),
        ("templates/components/exercise_editor.html", "exercise-builder"): (
            "exercise-editor.js",
            "exercise-controls",
        ),
        ("templates/exercises/_requirements.html", "equipment-requirements"): (
            "exercise-equipment.js",
            "equipment-suggestions",
        ),
        ("templates/exercises/_picker.html", "private-editor"): (
            "private-editor.js",
            "embedded-creation",
        ),
        ("templates/components/collections.html", "collection-tabs"): (
            "results.js",
            "collection-layout",
        ),
        ("templates/components/discovery.html", "catalog-filters"): (
            "discovery.js",
            "filter-behavior",
        ),
    }.get((path, key))
    if asset and re.fullmatch(
        r"\s*{%[- ]*macro\s+"
        + re.escape(entry["consumer"])
        + r".*{%[- ]*endmacro\s*-?%}\s*",
        text,
        re.S,
    ):
        filename, renderer = asset
        if (
            components.get(renderer, {}).get("source", "").split(":")[0]
            == "static/" + filename
        ):
            src = "/static/" + filename + "?v={{ asset_versions['" + filename + "'] }}"
            mode = (
                'type="module"'
                if key in {"draft-symbols", "placement-template"}
                else "defer"
            )
            text = re.sub(
                r"<script\s+" + mode + r'\s+src="' + re.escape(src) + r'"\s*></script>',
                "",
                text,
                count=1,
            )
    if path == "templates/exercises/_navigation.html" and key == "exercise-trail":
        # These exported query values also serve creation and detail routes.
        text = re.sub(
            r"^(?:{% set (?:query_suffix|collection_query|collection_suffix) = [^<>{}]+ %}\n){3}",
            "",
            text,
        )
    if (path, key) == ("templates/programs/new.html", "program-form"):
        text = text.replace(
            '{{ "Edit Program" if editing else "New Program" }}', "Program", 1
        )
    if (path, key) == ("templates/workouts/new.html", "workout-layout"):
        text = text.replace(
            '{{ "Edit Workout" if editing else "New Workout" }}\n    — {{ program.name if program else "Workouts" }}',
            "Workout",
            1,
        )
    if (path, key) == ("templates/programs/detail.html", "collection-heading"):
        text = text.replace("{% set guard_availability = true %}", "", 1)
        text = text.replace("{{ program.name }} — ChanFlex", "Program", 1)
    if (path, key) == ("templates/workouts/detail.html", "collection-heading"):
        text = text.replace("{% set guard_availability = true %}", "", 1)
        text = text.replace(
            '{{ workout.name }}\n    — {{ program.name if program else "Workouts" }}',
            "Workout",
            1,
        )
    if (path, key) == ("templates/workouts/next_targets.html", "next-targets"):
        text = text.replace("Next targets — {{ workout.name }}", "Next targets", 1)
    if (path, key) == ("templates/sessions/detail.html", "report-frame"):
        # The report frame wraps registered calls. Only its title, opening
        # and closing boundaries belong to the frame in this route.
        if text.strip() in {
            """{% extends "base.html" %}
{% block title %}
    {{ ws.display_workout_name }}
    —
    {{ local_datetime(ws.finished_at or ws.started_at, current_user.timezone).strftime('%b %d, %Y') }}
{% endblock %}

{% block content %}
    <div class="session-report" {% if just_finished %}data-finished{% endif %}>""",
            "</div>\n{% endblock %}",
        }:
            return
        return "compose the report from registered components"
    # Inheriting pages supply title data and direct component calls only.
    text = re.sub(
        r'^\s*{% extends "base\.html" %}\s*{% block title %}'
        r"(?:{{ (?:status_code|review_title|destination|listing\.name|exercise\.name|snapshot\.workouts\[0\]\.name) }})?[^<>{}]*{% endblock %}\s*{% block content %}",
        "",
        text,
        count=1,
    )
    if re.search(r"{%[- ]*extends\b|<(?:html|body|head)\b", text, re.I):
        return "compose the page from components"
    if re.search(r"<(?:script|style)\b|\son\w+\s*=", text, re.I):
        return "register scripts and styles separately from template markup"
    for attr, expression in style_expressions(text):
        if attr == "class" and re.fullmatch(
            r"""\s*['"][\w -]+['"]\s+if\s+.+?\s+else\s+['"][\w -]+['"]\s*""",
            expression,
            re.S,
        ):
            continue
        if attr == "style" and re.search(r"\|int\b.*\|(?:min|max)\b", expression):
            continue
        return "use named variants or bounded numeric style inputs"
    markup = ComponentMarkup(components)
    markup.feed(text)
    if markup.override:
        return markup.override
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
    if path == source == "templates/components/icon.html" and key == "icon":
        # A literal path table is private data for the icon macro.
        if not re.fullmatch(
            r"{%\s*set paths\s*=\s*{(?:\s*'\w+':\s*'[Mm][MmZzLlHhVvCcSsQqTtAa0-9., +\-]+'\s*,?)+}\s*%}",
            text,
        ):
            return "keep only named SVG paths alongside the icon macro"
        return
    if source.endswith(".css"):
        if (
            not re.fullmatch(r"\s*<([a-z][\w-]*)\s+[^<>]*>[^<>]*(?:</\1>)?\s*", text)
            or len(markup.roots) != 1
            or markup.roots[0][1].get("class") != entry["consumer"]
        ):
            return "use one native control with only its registered class"
        return
    if path == source and not entry["consumer"].endswith("("):
        return
    if path == entry.get("fragment"):
        if not markup.owns_fragment(entry["consumer"]):
            return "keep fragment markup inside the registered root"
        return
    if re.search(r"\b\w*(?:class(?:es|name)?|style|html|attrs)\s*=", text, re.I):
        return "remove caller styling or HTML arguments"
    tokens = {c["consumer"] for c in components.values()}
    calls = set()
    for call in re.finditer(r"{{-?\s*(\w+\()?", text):
        if not call[1] or not renders_directly(text, call.end()):
            return "render registered calls directly without transforming their output"
        calls.add(call[1])
    if (
        entry["consumer"] not in calls
        or calls - tokens
        or re.search(r"<|{%[-+]?\s*(?:include|macro|call|filter)\b", text)
    ):
        return "compose registered calls only or register a separate implementation"


def owns_renderer(entry, text):
    # Allow a DOM lookup before the function and a direct event binding after it.
    name = (
        entry.get("definition", entry["consumer"])
        .removeprefix("function ")
        .removesuffix("(")
    )
    text = re.sub(r"^(?://[^\n]*\n)+", "", text)
    header = re.match(
        r"\s*(?:const \w+ = document\.querySelector\([^()]+\);\s*)?"
        + r"(?:export\s+)?(?:async\s+)?function\s+"
        + re.escape(name)
        + r"\s*\([^()]*\)\s*\{",
        text,
    )
    if not header:
        return False
    depth = 1
    for token in JS_TOKENS.finditer(text, header.end()):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            depth -= 1
            if not depth:
                tail = text[token.end() :].strip()
                return (
                    not tail
                    or tail == name + "();"
                    or re.fullmatch(
                        r"(?:if \(\w+\) )?document\.querySelector\([^()]+\)\.on\w+ = "
                        + re.escape(name)
                        + ";",
                        tail,
                    )
                )
    return False


# Keep the boot sequence, stylesheet order and data-driven illustration
# intact. None of these blocks is an ordinary macro or a CSS class caller.
FIXED_BLOCKS = {
    "templates/base.html": "@theme",
    "input_styles.css": "@theme",
    "templates/components/anatomy_card.html": "@anatomy",
    "templates/components/anatomy_map.html": "@anatomy",
}


def foundation_blocks(original_regions):
    for path, first, owner, block in original_regions:
        key = FIXED_BLOCKS.get(path)
        if key == owner:
            yield path, first, key, block


def control_sites(path, text):
    if path.endswith((".js", ".mjs")):
        yield from re.findall(
            r"""\b(createElement(?:NS)?\s*\(\s*[^)]*|cloneNode\s*\()""", text
        )
    if path.startswith("templates/"):
        yield from re.findall(
            r"<(a|button|dialog|form|input|select|summary|textarea)\b", text.lower()
        )


def validate_regions(registry, files, regions, original_regions):
    components = registry["component"]
    fixed = list(foundation_blocks(original_regions))
    regions = list(regions)
    # A range covers one implementation, not every new control inserted
    # into its markup. Consume the original sites once across split ranges.
    sites = defaultdict(Counter)
    for path, _, label, block in original_regions:
        sites[path, label].update(control_sites(path, "\n".join(block)))
    known_selectors = {}
    private_roots = {
        entry["selector"] for entry in components.values() if "selector" in entry
    }
    stylesheets = {}
    boundaries = {key: list(values) for key, values in TRAINING_BOUNDARIES.items()}
    renderer_definitions = set()
    macro_definitions = set()
    macro_bodies = {}
    for path, first, label, lines in regions:
        key = label[1:]
        entry = components[key]
        source, _, _ = location(files, key, "source", entry["source"])
        text = "\n".join(lines)
        problem = None
        if (path, first, label, lines) in fixed:
            continue
        boundary = boundaries.get((path, key))
        if boundary and text.strip() in boundary:
            boundary.remove(text.strip())
            continue
        if boundary is not None and path == "templates/sessions/active.html":
            problem = "compose training from registered components"
        elif ESCAPE.search(text):
            problem = "replace arbitrary markup and style inputs with named variants"
        elif path.startswith("templates/"):
            problem = template(path, key, entry, text, source, components)
            if not problem and re.search(r"{%[- ]*macro\b", text):
                if key in macro_definitions:
                    problem = "remove duplicate macro and use its registered definition"
                macro_definitions.add(key)
                body = " ".join(text.partition("%}")[2].split())
                owner = macro_bodies.setdefault(body, key)
                if owner != key:
                    problem = f"remove duplicate markup and reuse {owner}"
        elif path.endswith(".css"):
            # A second file can override a private component even with the
            # same selector and ledger label as the shared implementation.
            root = entry.get("selector", "." + entry["consumer"].removesuffix("("))
            if root in private_roots:
                owner, stylesheet_path = stylesheets.setdefault(root, (key, path))
                if (owner, stylesheet_path) != (key, path):
                    raise ValueError(
                        f"{path}:{first} ({key}): remove caller override of {root}. "
                        f"Keep its rules together at {owner} in {stylesheet_path}."
                    )
            # Existing compound selectors may keep their declarations.
            # Never grant a new parent selector through registry metadata.
            if (path, label) not in known_selectors:
                known_selectors[path, label] = [
                    selector
                    for old_path, _, owner, block in original_regions
                    if old_path == path and owner == label
                    for selector in css_selectors("\n".join(block))
                ]
            existing = known_selectors[path, label]
            problem = stylesheet(
                entry,
                text,
                existing,
                source if source.endswith(".css") and source != path else None,
            )
        elif path != source:
            token = entry["consumer"]
            if not token.endswith("(") or not re.fullmatch(
                r"\s*" + re.escape(token) + r"[^();<>]*\);?\s*", text
            ):
                problem = "invoke the registered renderer without caller markup"
        elif not owns_renderer(entry, text):
            problem = "register a separate renderer at its source"
        elif key in renderer_definitions:
            problem = "remove duplicate renderer and reuse its registered definition"
        else:
            renderer_definitions.add(key)
        if not problem and (path, label) in sites:
            available = sites[path, label]
            for control in control_sites(path, text):
                available[control] -= 1
                if available[control] < 0:
                    problem = (
                        f"reuse or register a separate owner for the new {control}"
                    )
                    break
        if problem:
            raise ValueError(f"{path}:{first} ({key}): {problem}")


def css_selectors(text):
    rules = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for group in re.findall(r"([^{}]+)\{", rules):
        if not group.strip().startswith(("@media ", "@container ")):
            start = 0
            depth = 0
            for index, char in enumerate(group + ","):
                if char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
                elif char == "," and not depth:
                    selector = group[start:index].strip()
                    start = index + 1
                    # Compare simple :is() parent alternatives individually.
                    # Removing a parent never authorizes a different wrapper.
                    parents = re.fullmatch(r":is\(([^()]+)\)(\s+.+)", selector)
                    if parents:
                        for parent in parents[1].split(","):
                            yield f":is({parent.strip()}){parents[2]}"
                    else:
                        yield selector


def targets_outside_root(selector):
    # Preserve root variants (including attribute word matching) and private
    # tags. Attribute and pseudo-only descendants can target nested controls.
    depth = 0
    tokens = re.findall(
        r"""\\.|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[][()+~>\s]|.""", selector
    )
    descendant = False
    subject_start = False
    for token in tokens:
        if not depth and (token.isspace() or token == ">"):
            descendant = True
            subject_start = True
            continue
        # Only plain tag names may introduce a private descendant. Reject
        # escaped identifiers and namespace selectors instead of guessing
        # which element an encoded selector matches.
        if subject_start and not re.fullmatch("[a-zA-Z]", token):
            return True
        if descendant and (token.startswith("\\") or token == "|"):
            return True
        subject_start = False
        if descendant and token == "[":
            return True
        if token in "([":
            depth += 1
        elif token in ")]":
            depth -= 1
        elif not depth and token in "+~":
            return True
    return False


def stylesheet(entry, text, existing, other_source):
    root = entry.get("selector", "." + entry["consumer"].removesuffix("("))
    selectors = list(css_selectors(text))
    if not selectors:
        return "register complete CSS rules"
    for selector in selectors:
        if selector in existing:
            existing.remove(selector)
            continue
        if other_source:
            return f"remove caller override {selector!r} and style {root} in {other_source}"
        if targets_outside_root(selector) or not re.fullmatch(
            re.escape(root) + r"(?:[\s:>\[].*)?", selector
        ):
            return f"remove caller override {selector!r} and style {root} at its owner"
        suffix = selector[len(root) :]
        if re.search(
            r"[\s>(](?:a|button|dialog|form|input|select|summary|textarea|\*)(?![\w-])",
            suffix,
            re.I,
        ):
            return f"remove caller override {selector!r} and style the control at its owner"
        if re.search(r"[.#][\w-]+", suffix):
            return f"keep {selector!r} within {root} or register a private selector"


def check_deprecated(previous, original, registry, files):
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
