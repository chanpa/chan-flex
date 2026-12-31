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
        if key and (owner == key or owner.startswith("#424 ")):
            yield path, first, key, block


def migrated_selectors(original_regions, first, size):
    # Only the first registration can inherit global selectors. Match the
    # same slice of the old stylesheet, including split legacy ranges.
    for path, start, owner, lines in original_regions:
        if path != "base.css" or not start <= first < start + len(lines):
            continue
        if owner.startswith("#424 "):
            offset = first - start
            yield from css_selectors("\n".join(lines[offset : offset + size]))


# Transfer only selectors already present in these particular legacy blocks.
# Each occurrence is consumed once, just like selectors at existing owners.
CONTROL_STYLES = {
    "#425 Checkbox selection and hover": "@checkbox",
    "#425 Input and select focus": "@input-field",
    "#425 Ghost and accent actions": "@secondary-action",
    "#425 Shared button layout and field corners": "@primary-action",
    "#425 Shared action alignment": "@primary-action",
    "#425 Choice sheet and backdrop": "@sheet-heading",
    "#425 Heading, entries and focus": "@sheet-heading",
    "#425 Responsive placement and reduced motion": "@sheet-heading",
}


# The old header blocks interleaved several components. Transfer each
# retired selector once to the owner of its root, never to the entire shell.
SHELL_ROOTS = {
    "@breadcrumbs": (".breadcrumb-active",),
    "@settings-list": (".settings-list",),
    "@landing-hero": (".hero-label", ".hero-copy", "main:has(> .hero)"),
    "@site-header": (".brand", ".account-actions"),
    "@main-navigation": (
        ".nav-link",
        "html:has(.training)",
        ".training > main",
        "body:has(.mobile-actions) .main-nav",
    ),
    "@account-menu": (
        ".account-menu[",
        ".account-menu .avatar",
        ".account-menu-trigger",
        ".account-menu-name",
        ".account-menu-chevron",
        "@layer components",
        ".menu-item:focus-visible",
    ),
    "@account-links": (
        ".menu-item",
        ".account-menu-logout",
        ".account-links",
        ".account-zone",
    ),
    "@theme-switch": (".light .sun", "html:not(.light) .moon"),
}


def shell_selectors(regions, retired, label):
    roots = SHELL_ROOTS.get(label, ())
    if not roots:
        return
    for path, _, owner, lines in regions:
        if path != "base.css" or not owner.startswith("#428 "):
            continue
        for selector in css_selectors("\n".join(lines)):
            if selector.startswith(roots) and retired[selector]:
                retired[selector] -= 1
                yield selector


# Transfer the existing collection selectors once, including compound rules
# shared across layouts. Responsive ranges mix controls from several owners.
COLLECTION_STYLES = {
    "#441 Progress tabs shared with Library #429": "collection-tabs",
    "#429 Responsive Library tabs": "collection-tabs",
    "#429 Collection layout and headings": "collection-tabs library-empty",
    "#429 Segmented views": "collection-tabs",
    "#429 Search toolbar and filters": "catalog-filters collection-search",
    "#429 Layout switch and catalog grid": "result-count library-search catalog-filters catalog-grid",
    "#429 Tile overlay, hover and link": "collection-tile",
    "#429 Exercise artwork": "exercise-art",
    "#429 Tile title and copy": "collection-tile",
    "#429 Tile launch and motion": "collection-tile",
    "#429 Library actions": "library-actions",
    "#429 Library empty state": "library-empty",
    "#429 Pagination and responsive cards including bookmark #430": (
        "collection-paging catalog-grid collection-tabs collection-search "
        "catalog-filters result-count collection-tile"
    ),
    "#429 List variant including bookmark #430": "collection-tile",
    "#430 Preview body and filter fields #429": "catalog-filters",
    "#429 Filter fields and selection disclosures": "catalog-filters",
    "#429 Mobile filter spacing": "catalog-filters",
    "#429 Mobile filter grid": "catalog-filters",
    "#430 Exercise preview sheet and anatomy": "preview-sheet",
    "#430 Exercise preview actions": "preview-sheet",
    "#430 Bookmark states on tiles and previews": "bookmark-button",
    "#430 Modal lock, backdrop and preview header shared with filters #429": "preview-sheet preview-banner",
    "#430 Sticky preview actions and start": "preview-sheet workout-start",
    "#431 Tile and preview credit": "preview-credit",
    "#430 Preview summary and cover": "preview-banner preview-credit preview-sheet program-summary workout-overview workout-links",
    "#430 Progression, sequence and muscles": "program-overview preview-sequence preview-muscles",
    "#430 Positions, guidance and responsive preview": "preview-position workout-overview preview-banner preview-sheet",
    "#430 Responsive preview links, actions and positions": "preview-sheet workout-start workout-overview preview-banner workout-links preview-muscles preview-position",
}


EDITOR_STYLES = {
    "#435 Draft layout and fields": "program-form",
    "#435 Tablet and phone positioning": "draft-hero program-form",
    "#435 Child editor frame": "nested-workout",
    "#435 Cover hover, recovery and placement disclosure icons": "draft-order",
    "#434 Shared editor layout, breadcrumbs, hero, covers and labels": "workout-layout draft-heading draft-hero draft-covers",
    "#434 Mobile editor layout, breadcrumbs, hero and covers": "workout-layout draft-heading draft-hero draft-covers",
    "#434 Mobile editor panel headings": "workout-layout",
    "#434 Workout fields and role": "workout-form draft-heading draft-hero",
    "#434 Add choice and empty override": "workout-position",
    "#434 Position summary and targets": "workout-position draft-order choice-label draft-targets workout-button workout-form",
    "#434 Responsive ordering and choice art": "choice-label draft-targets workout-form draft-heading draft-hero workout-position draft-order",
    "#434 Editor hero, panel counts and select spacing": "draft-hero",
    "#434 Target toggle, draft row order controls and disclosure states": "draft-order draft-row draft-tools",
    "#434 Tablet editor cover placement and phone breakpoint": "draft-hero",
    "#434 Compact editor covers, labels, recovery and ordering tools": "draft-hero draft-tools draft-order",
}


PROGRAM_STYLES = {
    "#442 Progress direction": "comparison-tag",
    "#442 Progress table, links and chart axis": "progress-table plot-guides",
    "#442 Progress statistics": "hold-metrics",
    "#442 Exercise chart and frequency bar focus": "attempt-plot period-bar",
    "#442 Session history rows": "history-dialog",
    "#442 Metric cards and sparklines": "metric-grid metric-card metric-sparkline metric-comparison",
    "#442 Chart headers and actions": "metric-sparkline analysis-layout trend-heading measure-menu chart-action",
    "#442 Plot labels, targets, hints and table": "plot-guides period-bar plot-target plot-hint progress-enhancement frequency-table",
    "#442 Awards and records": "record-highlights record-award record-dialog record-amount",
    "#442 Cardio overview, responsive metrics and awards": "metric-card analysis-layout record-award",
    "#442 Responsive chart layout, table and metrics": "analysis-layout trend-heading exercise-table plot-hint metric-grid record-highlights",
    "#442 Responsive comparison and awards": "metric-comparison record-award record-dialog",
    "#442 Compact records and metric labels": "record-dialog metric-grid metric-card",
    "#442 Narrow trend and metric switch": "analysis-layout",
    "#442 Compact metrics, award links and selected points": "record-award metric-card attempt-plot workout-points",
    "#442 Plan totals, Hold review and tables": "analysis-layout hold-metrics hold-review exercise-table attempt-table plan-history plot-hint plan-totals",
    "#442 Measures and Hold records": "more-totals hold-metrics",
    "#442 Mobile charts, plan history and history disclosures": "frequency-trend plan-history result-history history-entry",
    "#442 Attempt details": "attempt-details prescription-change effort-layout attempt-steps strength-lines effort-notes",
    "#438 Current Program grid": "followed-programs",
    "#438 Dashboard Program header and Run status layout": "program-header",
    "#438 Dashboard header corners": "program-header",
    "#438 Resume links and clock": "resume-links resume-action",
    "#438 Heading, counts and bars": "discover-shortcuts dashboard-columns dashboard-heading training-counts activity-bars",
    "#438 Goal ring and day selection": "goal-ring week-picker week-summary",
    "#438 Training cover and card": "active-training training-card program-header followed-programs",
    "#438 Training week links": "training-week",
    "#438 Responsive grid": "dashboard-columns training-counts active-training workout-suggestion",
    "#438 Training status and hover": "active-training program-header workout-suggestion followed-programs dashboard-columns",
    "#438 Progress and recommendation details": "workout-suggestion training-links active-training program-header dashboard-columns",
    "#438 Links and streaks": "discover-shortcuts activity-preview week-summary",
    "#438 Recent history and responsive training layout": "recent-sessions dashboard-columns",
    "#438 Mobile cover and feature controls": "program-header training-card program-options other-training",
    "#438 Rotation and rest advice": "training-card training-links program-header training-week active-training workout-suggestion rest-advice",
    "#438 Compact dashboard header": "program-header",
    "#438 Responsive training card and rest advice": "program-header followed-programs training-links",
    "#437 Workout choice divider": "routine-position",
    "#437 Exercise search wrapper and result dropdown": "exercise-search",
    "#437 Workout fields shared with reminders #439": "workout-fields",
    "#437 Workout action layout": "workout-action",
    "#437 Personal Exercise sheet and actions": "preview-sheet",
    "#437 Workout cover and anatomy": "workout-cover workout-anatomy",
    "#437 Workout anatomy disclosures": "workout-anatomy",
    "#437 Routine positions and dose": "routine-layout routine-latest routine-position routine-option",
    "#437 Options, advice and assignment modal": "routine-option routine-targets routine-layout assign-workout",
    "#437 Responsive routine layout": "routine-layout",
    "#437 Compact anatomy and latest Session": "routine-layout routine-latest",
    "#437 Narrow routine options": "routine-option routine-layout",
    "#437 Routine name motion": "routine-option",
    "#437 Exercise sheet and measurements": "exercise-anatomy exercise-factsheet exercise-author workout-anatomy target-review",
    "#437 Session sheet and next targets": "target-review next-targets",
    "#437 Proposal, results and status": "next-targets target-entry last-result",
    "#437 Nudge controls and responsive actions": "target-fields resistance-steps target-actions target-diff next-targets",
    "#436 Setup meter": "preference-sheet",
    "#436 Program cover shared with Workout details #437": "plan-add plan-link program-cover",
    "#436 Run status, facts, counts and cover actions": "program-cover program-totals",
    "#436 Run actions, story and management": "program-cover program-guidance program-management program-settings run-decisions run-history",
    "#436 Preferences and close action": "plan-close preference-list",
    "#436 Preference sheet labels": "preference-sheet",
    "#436 Placement list and cover": "plan-flag program-placement",
    "#436 Placement start and reminder action #439": "program-placement",
    "#436 Expand archive": "program-rotation",
    "#436 Responsive Program cover": "program-cover",
    "#436 Compact cover and story": "program-cover program-guidance program-totals",
    "#436 Compact preferences and placements": "preference-list program-placement program-settings",
    "#436 Narrow Program cover, Run actions and placements": "plan-add program-cover program-placement program-settings program-totals run-decisions",
    "#436 Narrow counts and Run dialog": "program-totals run-decisions run-history",
    "#436 Plan link and placement motion including reminders #439": "plan-link program-placement",
    "#436 Run status": "run-status",
    "#436 Ready and paused Run badges": "run-status",
    "#436 Equipment meter and inventory": "equipment-alternatives equipment-form setup-contents setup-coverage",
}


PROGRAM_CONTROL = re.compile(
    r"\.(?:dashboard-program-header|run-status)\b.*[ >](?:h2|button)\b"
)


# A retired mixed rule may transfer once at its original location only.
TRAINING_STYLES = {
    ("sessions.css", 1): ("training-frame", 11),
    ("sessions.css", 12): ("attempt-title", 21),
    ("sessions.css", 22): ("training-progress", 28),
    ("sessions.css", 29): ("training-frame", 37),
    ("sessions.css", 38): ("exercise-card", 41),
    ("sessions.css", 42): ("exercise-card", 46),
    ("sessions.css", 96): ("order-link", 96),
    ("sessions.css", 110): ("workout-queue", 110),
    ("sessions.css", 111): ("order-dialog", 115),
    ("sessions.css", 116): ("queue-row", 121),
    ("sessions.css", 122): ("workout-queue", 126),
    ("sessions.css", 127): ("queue-row", 146),
    ("sessions.css", 147): ("progression-guide", 147),
    ("sessions.css", 148): ("next-exercise", 148),
    ("sessions.css", 149): ("training-frame", 150),
    ("sessions.css", 151): ("workout-queue", 151),
    ("sessions.css", 152): ("attempt-title", 157),
    ("sessions.css", 158): ("training-frame", 159),
    ("sessions.css", 162): ("order-link", 162),
    ("sessions.css", 165): ("next-exercise", 170),
    ("sessions.css", 171): ("workout-queue", 171),
    ("sessions.css", 172): ("queue-row", 174),
    ("sessions.css", 175): ("exercise-card", 175),
    ("sessions.css", 176): ("exercise-card", 178),
    ("sessions.css", 195): ("training-heading", 199),
    ("sessions.css", 447): ("session-sheet", 479),
    ("sessions.css", 480): ("start-conflict", 483),
    ("sessions.css", 484): ("session-sheet", 486),
    ("sessions.css", 512): ("training-heading", 513),
    ("sessions.css", 515): ("training-heading", 516),
    ("sessions.css", 525): ("training-heading", 527),
    ("sessions.css", 528): ("training-preferences", 529),
    ("sessions.css", 530): ("training-option", 541),
    ("sessions.css", 578): ("order-link", 578),
    ("session-guide.css", 1): ("current-exercise", 19),
    ("session-guide.css", 20): ("exercise-artwork", 29),
    ("session-guide.css", 30): ("current-exercise", 30),
    ("session-guide.css", 31): ("exercise-choices", 64),
    ("session-guide.css", 65): ("exercise-switch", 70),
    ("session-guide.css", 71): ("exercise-instructions", 71),
    ("session-guide.css", 72): ("training-heading", 74),
    ("session-guide.css", 75): ("exercise-instructions", 88),
    ("session-guide.css", 89): ("guide-source", 94),
    ("session-guide.css", 95): ("exercise-instructions", 97),
    ("session-guide.css", 98): ("current-exercise", 101),
    ("session-guide.css", 102): ("exercise-choices", 103),
    ("session-guide.css", 104): ("exercise-instructions", 105),
    ("session-guide.css", 106): ("current-exercise", 108),
    ("session-guide.css", 109): ("exercise-artwork", 110),
}


# Only these existing combinations of private and shared selectors may
# transfer from the original Session Set ranges. Match the complete source
# slices once, including the two removed correction action rules.
SET_STYLES = {
    (59, "set-position"): (59, 62),
    (65, "set-comparison"): (65, 72),
    (80, "set-notes"): (83, 87),
    (85, "discomfort"): (88, 89),
    (94, "rest-actions"): (99, 109),
    (180, "set-fields"): (186, 187),
    (408, "resistance-review"): (418, 426),
    (433, "discomfort"): (444, 446),
    (493, "saved-bar"): (504, 511),
    (506, "saved-bar"): (517, 518),
    (511, "saved-bar"): (522, 524),
    (531, "result-line"): (542, 550),
    (540, "result-editor"): (551, 561),
}


def component_selectors(regions, path, first, lines, key):
    if (path, first, key) == ("sessions.css", 475, "training-frame"):
        # Only the existing all-logged layout can hide the queue and rest actions.
        for filename, start, label, block in regions:
            if (
                filename == path
                and start == first
                and label.startswith("#446 ")
                and len(lines) == 2
                and lines == block[:2]
            ):
                yield from css_selectors("\n".join(lines))
        return
    if path == "sessions.css" and (first, key) in SET_STYLES:
        # After migration the old resistance lines overlap remaining timer
        # rules. Never transfer those selectors from a later ledger.
        if not any(
            filename == path
            and start == 47
            and label == "#444 Targets, Set strip and comparisons"
            for filename, start, label, _ in regions
        ):
            return
        low, high = SET_STYLES[first, key]
        expected = [
            line.replace("padding-block:14px", "padding-block:13px")
            if index == 544
            else line
            for filename, start, label, block in regions
            if filename == path
            and (
                label.startswith("#444 ")
                or (
                    key == "resistance-review"
                    and start == 401
                    and label == "#445 Hold timer, resistance and compact clocks"
                )
            )
            for index, line in enumerate(block, start)
            if low <= index <= high and index not in (557, 558, 559)
        ]
        size = high - low + 1 - (3 if key == "result-editor" else 0)
        if len(expected) == size and lines == expected:
            yield from css_selectors("\n".join(lines))
        return
    if (path, first, key) == ("base.css", 1219, "theme-switch"):
        for filename, start, label, block in regions:
            if (
                filename == "sessions.css"
                and start == 528
                and label == "#443 Training preferences and theme options"
                and lines == block[14:18]
            ):
                yield from css_selectors("\n".join(lines))
        return
    if path in {"sessions.css", "session-guide.css"}:
        if path == "sessions.css" and first >= 542:
            # The four theme rules moved to base.css.
            first += 4
        if TRAINING_STYLES.get((path, first)) != (key, first + len(lines) - 1):
            return
        original = {
            start + offset: line
            for filename, start, label, block in regions
            if filename == path and label.startswith("#443 ")
            for offset, line in enumerate(block)
        }
        for index, line in enumerate(lines, first):
            prior = original.get(index)
            if prior is None:
                return
            if (
                path == "sessions.css" and index in {20, 21, 153, 154, 472, 475, 525}
            ) or (path == "session-guide.css" and index == 96):
                prior = ""
            prior = (
                prior.replace(".training-dialog", "[data-training-dialog]")
                .replace(".exercise-dialog[open]", "[data-exercise-dialog][open]")
                .replace(
                    ".exercise-dialog.exercise-sheet",
                    "[data-training-dialog][data-exercise-dialog=instructions]",
                )
                .replace(
                    ".exercise-sheet .exercise-dialog-body",
                    "[data-exercise-dialog=instructions] .exercise-dialog-body",
                )
            )
            if line != prior:
                return
        yield from css_selectors("\n".join(lines))
        return
    transfers = (
        EDITOR_STYLES
        if path in ("editors.css", "plans.css", "program-editor.css")
        else COLLECTION_STYLES
    )
    # Only the original slice at this position may transfer. In particular,
    # splitting a mixed range cannot grant all its selectors to each owner.
    if path == "progress.css":
        # The panel variants moved to surfaces. Project this position back
        # through just those retired lines, once, on the migration base.
        for retired in (220, 221, 222, 223, 398, 435, 488, 614):
            if first >= retired:
                first += 1
    for old_path, start, owner, block in regions:
        if path != old_path or not start <= first < start + len(block):
            continue
        if key in PROGRAM_STYLES.get(owner, transfers.get(owner, "")).split():
            offset = first - start
            original = block[offset : offset + len(lines)]
            if owner.startswith("#442 ") and path == "progress.css":
                # Preserve only the old rules with the new panel hooks.
                original = [
                    line.replace(".trend-panel", "[data-trend-panel]")
                    .replace(".history-details", "[data-history-details]")
                    .replace(".history-preview", "[data-history-preview]")
                    .replace(".plan-history", "[data-plan-history]")
                    .replace(".attempt-details", "#attempt-details")
                    .replace(
                        ".progress-awards .chart-heading",
                        "#progress-awards .chart-heading",
                    )
                    .replace(
                        "#progress-view .progress-awards",
                        "#progress-view #progress-awards",
                    )
                    for line in original
                ]
            if owner.startswith("#438 "):
                # The shared title and Run action replace these indirect
                # overrides. Keep the surrounding layout at its exact lines.
                original = [
                    "" if PROGRAM_CONTROL.search(line) else line for line in original
                ]
            if lines == original:
                for selector in css_selectors("\n".join(lines)):
                    # A layout may inherit its old structure, never a mask
                    # on shared fields, even inside :is().
                    if re.search(r"\.(?:input|select)-field\b", selector):
                        continue
                    # Training covers use named action variants. Only the
                    # existing link rules excluding those controls can move.
                    if owner.startswith("#438 ") and re.search(
                        r"(?<!:not\()\.btn-(?:primary|ghost)\b", selector
                    ):
                        continue
                    if path == "program-editor.css":
                        # Only the viewport clearance belongs to the form.
                        # The tablet artwork and title stay with the hero.
                        if (
                            key == "program-form"
                            and selector != "body > main:has(#program-draft)"
                        ):
                            continue
                        if key == "draft-hero" and not selector.startswith(
                            "#program-draft .draft-hero"
                        ):
                            continue
                    yield selector


def legacy_selectors(regions):
    selectors = defaultdict(Counter)
    for path, _, owner, lines in regions:
        if path.endswith(".css") and owner.startswith("#"):
            selectors[path].update(css_selectors("\n".join(lines)))
    return selectors


def retired_layout_selectors(retired, root, declared):
    # A viewport rule tied to the component can transfer only when removed
    # from the ledger in this same file, and only once per occurrence.
    for selector in retired.elements():
        if declared == "#" + root[1:] and selector == f"html:has({declared}[open])":
            yield selector
        if f":has({root})" in selector or selector == f"html:has({root}[open])":
            yield selector

    # Consolidate form-specific states only onto an existing shared
    # class and control pair. Ambiguous parents cannot inherit a rule.
    pair = re.compile(r"\.[\w-]+ " + re.escape(root))
    shared = [selector for selector in retired if pair.fullmatch(selector)]
    if len(shared) == 1:
        state = re.compile(r"(#[\w-]+ " + re.escape(root) + r")(::?[\w-]+)?")
        for selector in retired.elements():
            match = state.fullmatch(selector)
            if match and match[1] in retired:
                yield shared[0] + (match[2] or "")


def validate_regions(registry, files, regions, original_regions):
    components = registry["component"]
    fixed = list(foundation_blocks(original_regions))
    regions = list(regions)
    previous = legacy_selectors(original_regions)
    current = legacy_selectors(regions)
    retired_shell = previous["base.css"] - current["base.css"]
    known_selectors = {}
    private_roots = {
        entry["selector"] for entry in components.values() if "selector" in entry
    }
    stylesheets = {}
    boundaries = {key: list(values) for key, values in TRAINING_BOUNDARIES.items()}
    renderer_definitions = set()
    macro_definitions = set()
    for path, first, label, lines in regions:
        if not label.startswith("@"):
            continue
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
                    if old_path == path
                    and (owner == label or CONTROL_STYLES.get(owner) == label)
                    for selector in css_selectors("\n".join(block))
                ]
                if path == "base.css":
                    known_selectors[path, label].extend(
                        shell_selectors(original_regions, retired_shell, label)
                    )
                # Only the component's own class, never an arbitrary selector.
                root = "." + entry["consumer"].removesuffix("(").replace("_", "-")
                known_selectors[path, label].extend(
                    retired_layout_selectors(
                        previous[path] - current[path], root, entry.get("selector")
                    )
                )
            existing = known_selectors[path, label]
            if path == "base.css" and key in {
                "theme",
                "keyboard-focus",
                "motion",
                "page-frame",
                "typography",
                "surfaces",
                "anatomy",
                "icon",
            }:
                existing.extend(migrated_selectors(original_regions, first, len(lines)))
            if path in (
                "base.css",
                "sessions.css",
                "session-guide.css",
                "progress.css",
                "dashboard.css",
                "resume.css",
                "catalog.css",
                "editors.css",
                "plans.css",
                "schedule.css",
                "program-editor.css",
            ):
                existing.extend(
                    component_selectors(original_regions, path, first, lines, key)
                )
            problem = stylesheet(entry, text, existing)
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
        if problem:
            raise ValueError(f"{path}:{first} ({key}): {problem}")


def css_selectors(text):
    rules = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for group in re.findall(r"([^{}]+)\{", rules):
        if not group.strip().startswith(("@media ", "@container ")):
            yield from (selector.strip() for selector in group.split(","))


def has_sibling_combinator(selector):
    # Only a top-level + or ~ can move the target outside the owned root.
    depth = 0
    tokens = re.findall(
        r"""\\.|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[][()+~]""", selector
    )
    for token in tokens:
        if token in "([":
            depth += 1
        elif token in ")]":
            depth -= 1
        elif not depth and token in "+~":
            return True
    return False


def stylesheet(entry, text, existing):
    root = entry.get("selector", "." + entry["consumer"].removesuffix("("))
    selectors = list(css_selectors(text))
    if not selectors:
        return "register complete CSS rules"
    for selector in selectors:
        if selector in existing:
            existing.remove(selector)
            continue
        if has_sibling_combinator(selector) or not re.fullmatch(
            re.escape(root) + r"(?:[\s:>\[].*)?", selector
        ):
            return f"remove caller override {selector!r} and style {root} at its owner"
        if re.search(r"[.#][\w-]+", selector[len(root) :]):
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
