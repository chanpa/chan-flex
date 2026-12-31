import subprocess
import sys
from functools import cache
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_generator():
    return subprocess.check_output(
        [sys.executable, "scripts/ui_index.py"], cwd=ROOT, text=True
    )


# The registry is read-only throughout these tests. Reuse the generated index.
generate = cache(run_generator)


def test_find_primary_action():
    index = generate()
    action = index.split("### primary-action")[1].split("\n###")[0]
    assert "primary action" in action
    assert ".btn-primary" in action
    assert "base.css#L153" in action
    assert "home/landing.html" in action
    assert "disabled" in action
    assert "summary" in action and "disclosure" in action
    assert "components/create.html" in action and "progress/_exercise.html" in action
    assert "components/create.html#L5" in action.split("**Consumers**")[1]
    assert "base.css#L929" in action
    assert "test_ui_screenshots" in action


def test_find_shared_empty_state_and_picker_row():
    index = generate()
    empty = index.split("### library-empty")[1].split("\n###")[0]
    assert "empty state" in empty and "empty_library" in empty
    assert "programs/list.html" in empty and "exercises/collection.html" in empty
    row = index.split("### picker-row")[1].split("\n###")[0]
    assert "search-and-select" in row and "draft-picker.js#L" in row
    assert "program-draft.js" in row and "workout-draft.js" in row
    assert "Retry" in row and "aria-pressed" in row
    assert "#432" not in index
    result = index.split("### picker-result")[1].split("\n###")[0]
    assert "draft_picker.html" in result and "template_picker.html" in result
    assert "picker_result(" in result and "preview" in result
    picker = index.split("### exercise-picker\n")[1].split("\n###")[0]
    consumers = picker.split("**Consumers**")[1]
    assert "workout-draft.js" in consumers
    assert "home/_arrange.html" not in consumers
    assert "progress/_controls_script.html" not in consumers


def test_find_scalar_dialog_and_boundaries():
    index = generate()
    dialogs = index.split("## One-line input dialog")[1].split("\n## ")[0]
    for term in (
        "Recovery",
        "Save rest days",
        "programs/_preferences.html",
        "input-dialog",
        "Equipment setup",
        "Dashboard",
        "Current",
        "Defer to a date",
        "search-and-select",
        "multiline",
        "confirmation",
        "multi-field",
    ):
        assert term in dialogs
    assert "#427" not in index
    owner = index.split("### input-dialog\n")[1].split("\n###")[0]
    for term in (
        "programs/_preferences.html",
        "components/input_dialog.html",
        "text",
        "number",
        "gallery/input-dialog.html",
        "test_shared_input_dialog_change",
    ):
        assert term in owner


def test_reconcile_frontend_sources():
    import re

    inventory = generate().split("## Source ledger")[-1]
    frontend = ROOT / "app/frontend"
    for pattern in ("templates/**/*.html", "*.css", "static/*.js"):
        for path in frontend.glob(pattern):
            name = path.relative_to(frontend).as_posix()
            ranges = re.findall(
                re.escape(f"../app/frontend/{name}#L") + r"(\d+)-L(\d+)\)", inventory
            )
            lines = [
                i for start, end in ranges for i in range(int(start), int(end) + 1)
            ]
            assert lines == list(range(1, len(path.read_text().splitlines()) + 1)), name
            if "{% extends " in path.read_text() and path.suffix == ".html":
                assert len(ranges) > 1, name


def test_every_range_has_a_current_owner():
    import tomllib

    registry = tomllib.loads((ROOT / "docs/ui.toml").read_text())
    assert "rollout" not in registry and "provenance" not in registry
    assert {e["status"] for e in registry["component"].values()} == {"current"}
    owners = {
        label for spans in registry["ledger"].values() for label in spans.values()
    }
    assert owners == {"@" + key for key in registry["component"]}
    assert "Remaining migration" not in generate()


def test_reproduce_component_index():
    first = generate()
    assert first == run_generator()
    assert first == (ROOT / "docs/ui.md").read_text()


def test_follow_response_paths():
    index = generate()
    for template, handler in (
        ("progress/_workouts.html", "routes/progress.py"),
        ("exercises/_selected.html", "routes/exercises.py"),
        ("error.html", "application.py"),
        ("sessions/start_conflict.html", "routes/sessions.py"),
    ):
        entry = index.split(f"### `templates/{template}`")[1].split("\n###")[0]
        assert handler in entry


def test_find_program_specific_preview():
    preview = generate().split("### rest-preview")[1].split("\n##")[0]
    assert "program-detail.js" in preview and "programs/_rest_preview.html" in preview
    assert "Return" in preview and "invalid" in preview


def test_find_styles_by_rollout():
    import re

    inventory = generate().split("## Source ledger")[-1]
    for filename, selector, issue in (
        ("base.css", ".exercise-search-wrapper", "[exercise-search]"),
        ("base.css", ".exercise-results-dropdown", "[exercise-search]"),
        ("base.css", ".progress-stat", "[hold-metrics]"),
        ("base.css", ".workout-badge", "[workout-badge]"),
        ("base.css", ".dashboard-program-header", "[program-header]"),
        ("base.css", ".ui-icon", "[icon]"),
        ("base.css", "body.training", "[surfaces]"),
        ("catalog.css", "#preview .workout-sheet .top-container", "[preview-sheet]"),
        ("catalog.css", ".preview-banner", "[preview-banner]"),
        ("catalog.css", ".catalog-fields", "[catalog-filters]"),
        ("catalog.css", ".collection-heading", "[collection-heading]"),
        ("dashboard.css", ".reminder-row", "[reminder-row]"),
        ("dashboard.css", ".reminder-toggle[open] > summary svg", "[reminder-toggle]"),
        ("editors.css", ".draft-picker::backdrop", "[draft-picker]"),
        ("plans.css", ".workout-builder .draft-hero .tag", "[draft-hero]"),
        ("base.css", ".publication-panel", "[publication-panel]"),
        ("progress.css", "#training-calendar", "[training-calendar]"),
        ("sessions.css", ".history-search", "[history-filters]"),
        ("sessions.css", ".effort-timer", "[effort-timer]"),
        ("sessions.css", "#all-logged:focus", "[logged-review]"),
        ("sessions.css", "#finish-form [aria-disabled=", "[finish-launcher]"),
        ("base.css", ".btn-primary[data-log][aria-disabled=", "[primary-action]"),
    ):
        source = (ROOT / "app/frontend" / filename).read_text().splitlines()
        lines = [
            i
            for i, line in enumerate(source, 1)
            if selector in line
            and not (
                selector == ".collection-heading"
                and line.strip().startswith(selector + " +")
            )
        ]
        assert lines, selector
        ranges = re.findall(
            re.escape(f"../app/frontend/{filename}#L") + r"(\d+)-L(\d+)\) (.*)",
            inventory,
        )
        for line in lines:
            assert any(
                int(start) <= line <= int(end) and issue in label
                for start, end, label in ranges
            ), (filename, line, selector, issue)


def test_gallery_links():
    index = generate()
    action = index.split("### primary-action")[1].split("\n###")[0]
    assert "http://127.0.0.1:8023/#primary-action" in action
    assert "gallery/primary-action.html" in action
    assert "Legacy" not in index.split("## Source ledger")[1]


def test_foundation_consumers_use_classes():
    index = generate()
    surfaces = (
        index.split("### surfaces\n")[1].split("**Consumers**")[1].splitlines()[0]
    )
    assert "home/_recent.html#L3" in surfaces
    assert "session-dialogs.js#L159" in surfaces
    assert "account.js" not in surfaces
    assert "active-session.js" not in surfaces

    typography = (
        index.split("### typography\n")[1].split("**Consumers**")[1].splitlines()[0]
    )
    assert "home/_dashboard.html#L5" in typography
    assert "sessions/_cardio.html" in typography
    assert "progress/_efforts.html" not in typography
    assert "active-session.js" not in typography


def test_find_shared_foundations():
    index = generate()
    assert "#424 " not in index
    for owner, tokens in {
        "theme": ["--lime", "--accent", "--focus", "--chart", "--record-gold"],
        "typography": ["Barlow", "Anton"],
        "surfaces": ["radius", "shadow", "border"],
        "page-frame": ["--frame-width", "site-header", "collection"],
        "keyboard-focus": ["focus-visible", "skip"],
        "motion": ["prefers-reduced-motion"],
        "icon": ["19", "54", "aria-hidden", "components/icon.html"],
        "anatomy": ["muscle_colors"],
    }.items():
        entry = index.split(f"### {owner}\n")[1].split("\n###")[0]
        for token in tokens:
            assert token in entry, (owner, token)


def test_find_form_components_and_consumers():
    index = generate()
    for key, purpose, caller in (
        ("action", "submit", "components/choice_sheet.html"),
        ("entry-field", "multiline", "components/forms.html"),
        ("input-field", "focus", "components/forms.html"),
        ("choice-group", "radio", "components/forms.html"),
        ("checkbox", "checkbox", "components/catalog_filters.html"),
        ("feedback", "retry", "components/forms.html"),
        ("select-form", "select", "settings.html"),
        ("program-basics", "Program", "components/program_editor.html"),
    ):
        entry = index.split("### " + key + "\n")[1].split("\n###")[0]
        assert purpose in entry and caller in entry
        assert "gallery/" + key + ".html" in entry
    assert "#425 " not in index.split("## Source ledger")[1]


def test_find_shared_draft_components():
    index = generate()
    targets = index.split("### draft-targets\n")[1].split("\n###")[0]
    consumers = targets.split("**Consumers**")[1]
    assert "static/workout-draft.js" in consumers
    assert "sessions/_cardio.html" not in consumers
    empty = index.split("### draft-empty\n")[1].split("\n###")[0]
    assert "components/draft_actions.html" in empty and "draft-items" in empty
    assert "gallery/draft-empty.html" in empty and "Program, Workout" in empty
    assert "program_editor.html#L65" in empty and "workout_editor.html#L149" in empty
    for component in ("draft-items", "draft-actions"):
        entry = index.split(f"### {component}\n")[1].split("\n###")[0]
        assert (
            "components/program_editor.html" in entry
            and "components/workout_editor.html" in entry
        )
        assert "e2e/" in entry


def test_registered_site_shell():
    index = generate()
    assert "#428" not in index
    for component, caller in (
        ("site-header", "base.html"),
        ("main-navigation", "components/shell.html"),
        ("account-menu", "components/shell.html"),
        ("account-sheet", "_account.html"),
        ("select-field", "components/preferences.html"),
        ("sheet-heading", "_account.html"),
        ("sign-in", "home/landing.html"),
        ("sign-in", "error.html"),
        ("breadcrumbs", "settings.html"),
    ):
        section = index.split(f"### {component}\n")[1].split("\n###")[0]
        assert caller in section.split("**Consumers**")[1], component


def test_find_dynamic_collection_results():
    index = generate()
    for owner, source, state in (
        ("collection-paging", "static/results.js", "retry"),
        ("collection-layout", "static/results.js", "List"),
        ("filter-chips", "static/discovery.js", "remove"),
    ):
        entry = index.split("### " + owner + "\n")[1].split("\n###")[0]
        assert source in entry and state in entry


def test_find_shared_collection_controls():
    index = generate()
    for key in (
        "collection-tabs",
        "collection-search",
        "result-count",
        "library-empty",
    ):
        entry = index.split("### " + key + "\n")[1].split("\n###")[0]
        assert "Library" in entry and "Discover" in entry
        assert "components/collections.html" in entry


def test_trace_collection_tile_and_wrappers():
    index = generate()
    for key, callers in (
        ("collection-tile", ("components/catalog_card.html", "personal")),
        (
            "published-tile",
            ("components/publication", "components/library_cards"),
        ),
        ("saved-grid", ("programs/saved", "workouts/saved", "exercises/collection")),
        (
            "catalog-grid",
            ("programs/discover", "workouts/discover", "exercises/discover"),
        ),
        ("personal-grid", ("programs/list", "workouts/list", "exercises/list")),
    ):
        entry = index.split("### " + key + "\n")[1].split("\n###")[0]
        for caller in callers:
            assert caller in entry


def test_trace_preview_owners():
    index = generate()
    for key, callers in (
        (
            "preview-sheet",
            ("programs/preview", "workouts/publication", "exercises/detail"),
        ),
        ("preview-title", ("components/preview_sheet", "components/preview_banner")),
        (
            "preview-bookmark",
            (
                "programs/_preview_summary",
                "components/preview_banner",
                "exercises/_preview",
            ),
        ),
        ("bookmark-button", ("components/catalog_card", "components/bookmark")),
        (
            "preview-position",
            (
                "programs/_preview_workouts",
                "workouts/_preview.html",
                "workouts/_template",
            ),
        ),
    ):
        entry = index.split("### " + key + "\n")[1].split("\n###")[0]
        for caller in callers:
            assert caller in entry
    assert "| #430 |" not in index


def test_trace_publication_owners():
    index = generate()
    for key, callers in (
        (
            "private-report",
            ("programs/_preview", "workouts/_preview", "exercises/_preview"),
        ),
        ("withdraw-listing", ("components/publication", "exercises/_publication")),
        ("published-plans", ("programs/published", "workouts/published")),
        (
            "public-author",
            (
                "programs/_publication",
                "workouts/_publication",
                "exercises/_publication",
                "components/private_exercises",
            ),
        ),
        (
            "publication-actions",
            (
                "programs/_publication",
                "workouts/_publication",
                "exercises/_publication",
            ),
        ),
        ("exercise-release", ("components/publication", "exercises/_publication")),
        (
            "variation-credit",
            (
                "programs/_preview",
                "programs/_publication",
                "workouts/_publication_info",
            ),
        ),
        ("revision-changes", ("programs/_preview", "programs/_comparison")),
        (
            "publication-action-row",
            (
                "programs/restart",
                "workouts/review",
                "components/private_exercises",
                "components/publication",
            ),
        ),
    ):
        entry = index.split("### " + key + "\n")[1].split("\n###")[0]
        for caller in callers:
            assert caller in entry
    assert "| #431 |" not in index


def test_find_private_exercise_creation():
    index = generate()
    editor = index.split("### exercise-builder\n")[1].split("\n###")[0]
    assert "private Exercise" in editor and "exercises/new.html" in editor
    host = index.split("### private-editor\n")[1].split("\n###")[0]
    assert "workouts/new.html" in host and "workouts/_prescribe.html" in host
    for purpose in (
        "exercise-role-guide",
        "muscle-assignment",
        "exercise-measurements",
    ):
        assert f"### {purpose}\n" in index
    assert "#433 " not in index


def test_find_workout_editor_and_recovery():
    index = generate()
    for component in ("draft-heading", "draft-hero", "draft-order"):
        entry = index.split(f"### {component}\n")[1].split("\n###")[0]
        assert (
            "components/program_editor.html" in entry
            and "components/workout_editor.html" in entry
        )
    for component in (
        "workout-position",
        "choice-order",
        "workout-save",
        "workout-recovery",
    ):
        entry = index.split(f"### {component}\n")[1].split("\n###")[0]
        assert "static/workout-draft.js" in entry
        assert "e2e/" in entry
    assert "#434 " not in index


def test_find_program_placement_and_schedule():
    index = generate()
    for owner in ("program-form", "placement-template", "nested-workout"):
        entry = index.split(f"### {owner}\n")[1].split("\n###")[0]
        assert (
            "programs/new.html" in entry and "components/program_editor.html" in entry
        )
    for owner in (
        "program-draft",
        "draft-summary",
        "draft-rotation",
        "placement-list",
        "placement-order",
        "placement-role",
        "nested-return",
        "program-replacement",
    ):
        entry = index.split(f"### {owner}\n")[1].split("\n###")[0]
        assert "static/program-draft.js" in entry and "e2e/" in entry
    assert "#435 " not in index


def test_find_personal_program_controls():
    index = generate()
    for purpose, destinations in {
        "equipment-setup": ["programs/_preview.html", "programs/_equipment.html"],
        "run-status": [
            "home/_program.html",
            "programs/_details.html",
            "workouts/_details.html",
        ],
        "plan-link": ["static/workout-draft.js", "Add alternative"],
        "program-placement": ["Archived", "Supplementary"],
        "program-guidance": ["Progression", "description"],
        "restart-options": ["schedule", "adopt"],
    }.items():
        owner = index.split(f"### {purpose}\n")[1].split("\n###")[0]
        for destination in destinations:
            assert destination in owner
    assert "#436" not in index


def test_find_workout_details_and_exercise_search():
    index = generate()
    for purpose, destinations in {
        "routine-cover": ["workouts/detail.html", "Supplementary"],
        "exercise-match": ["static/workout-details.js", "equipment"],
        "workout-anatomy": ["workouts/_summary.html", "workouts/_positions.html"],
        "next-targets": ["workouts/next_targets.html", "confirmation"],
        "exercise-link": ["workouts/_positions.html", "exercises/_source.html"],
        "target-label": ["workouts/review.html", "sessions/_results.html"],
    }.items():
        owner = index.split(f"### {purpose}\n")[1].split("\n###")[0]
        for destination in destinations:
            assert destination in owner
    assert "#437 " not in index


def test_find_resume_from_active_attempts_and_suggestions():
    index = generate()
    action = index.split("### resume-action\n")[1].split("\n###")[0]
    for caller in (
        "components/resume.html",
        "home/_suggestions.html",
        "home/_workout_row.html",
    ):
        assert caller in action.split("**Consumers**")[1]
    clock = index.split("### elapsed-clock\n")[1].split("\n###")[0]
    assert "pageshow" in clock and "session-dialogs.js" in clock


def test_find_training_and_dashboard_destinations():
    index = generate()
    for purpose, destinations in {
        "training-suggestions": ["programs/current.html", "home/_dashboard.html"],
        "program-header": ["home/_choices.html", "Followed Program"],
        "workout-suggestion": ["home/_training.html", "home/_choices.html"],
        "completed-today": ["home/_training.html", "home/_choices.html"],
        "rest-advice": ["home/_workout_row.html", "home/_choices.html"],
        "create-menu": ["components/collections.html", "home/_dashboard.html"],
        "goal-ring": ["home/_week.html", "Qualifying"],
        "activity-bars": ["Progress", "empty"],
    }.items():
        entry = index.split(f"### {purpose}\n")[1].split("\n###")[0]
        for destination in destinations:
            assert destination in entry
    assert "#438 " not in index


def test_find_personal_schedule_and_its_weekday_controls():
    index = generate()
    entry = index.split("### personal-schedule\n")[1].split("\n###")[0]
    assert "home/_choices.html" in entry and "programs/_preferences.html" in entry
    assert "Regular" in entry and "Flexible" in entry


def test_find_shared_reminder_and_schedule_controls():
    index = generate()
    for purpose, destinations in {
        "schedule-save": ["home/_schedule.html", "workouts/_reminder.html"],
        "reminder-dialog": ["home/_reminders.html", "workouts/_reminder.html"],
        "reminder-fields": ["Selected Programs", "weekdays"],
        "confirmation": ["workouts/_reminder.html", "programs/_runs.html"],
    }.items():
        entry = index.split(f"### {purpose}\n")[1].split("\n###")[0]
        for destination in destinations:
            assert destination in entry


def test_find_visit_choices_and_handoff():
    index = generate()
    for purpose, destinations in {
        "visit-order": ["home/_arrange.html", "home/_workout_row.html"],
        "visit-preview": ["static/schedule.js", "duration"],
        "visit-handoff": ["home/_training.html", "sessions/detail.html"],
    }.items():
        entry = index.split(f"### {purpose}\n")[1].split("\n###")[0]
        for destination in destinations:
            assert destination in entry


def test_find_shared_choice_labels_after_schedule_migration():
    index = generate()
    entry = index.split("### action-label\n")[1].split("\n###")[0]
    for caller in (
        "components/create.html",
        "home/_week.html",
        "programs/_runs.html",
        "home/_reminders.html",
    ):
        assert caller in entry.split("**Consumers**")[1]
    assert "#439 " not in index


def test_find_session_history_and_report():
    index = generate()
    for owner, callers in {
        "history-link": (
            "sessions/_history.html",
            "home/_recent.html",
            "home/_week.html",
            "progress/_focused.html",
            "progress/_history.html",
        ),
        "confirmation": (
            "sessions/detail.html",
            "programs/_runs.html",
            "workouts/_reminder.html",
        ),
        "report-grid": ("sessions/detail.html",),
        "cardio-outcome": ("sessions/active.html", "sessions/_results.html"),
        "record-summary": ("progress/_exercise_points.html", "sessions/_results.html"),
    }.items():
        entry = index.split(f"### {owner}\n")[1].split("\n###")[0]
        consumers = entry.split("**Consumers**")[1]
        for caller in callers:
            assert caller in consumers
    assert "#440 " not in index


def test_find_progress_replacements():
    index = generate()
    assert "#441" not in index
    filters = index.split("### progress-filters\n")[1].split("\n###")[0]
    for view in ["overview", "exercise", "programs", "workouts"]:
        assert f"progress/_{view}.html" in filters
    dates = index.split("### custom-dates\n")[1].split("\n###")[0]
    assert (
        "progress/_filters.html" in dates and "progress/_controls_script.html" in dates
    )
    tabs = index.split("### collection-tabs\n")[1].split("\n###")[0]
    assert "progress/_header.html" in tabs


def test_find_progress_results():
    index = generate()
    for owner, callers in {
        "metric-card": ("_metrics", "_exercise", "_plan_totals"),
        "chart-action": (
            "_controls",
            "_overview",
            "_exercise",
            "_workouts",
            "_programs",
        ),
        "attempt-details": ("_exercise", "_workouts"),
        "period-plot": ("_overview", "_programs"),
    }.items():
        entry = index.split(f"### {owner}\n")[1].split("\n###")[0]
        for caller in callers:
            assert f"progress/{caller}.html" in entry
    assert "#442 " not in index


def test_trace_active_navigation():
    index = generate()
    resume = index.split("### resume-action\n")[1].split("\n###")[0]
    assert "conflict" in resume and "sessions/start_conflict.html" in resume
    conflict = index.split("### start-conflict\n")[1].split("\n###")[0]
    assert "start_conflict.html" in conflict and "sheet" in conflict
    assert (
        "session-dialogs.js" in index.split("### start-request\n")[1].split("\n###")[0]
    )

    for owner, callers in {
        "training-heading": (
            "sessions/_options.html",
            "sessions/_exercise.html",
            "sessions/_review.html",
        ),
        "theme-switch": ("_account.html", "sessions/_options.html"),
        "exercise-choices": ("sessions/_exercise.html", "Switch"),
        "guide-bookmark": ("exercise-guide.js", "retry"),
    }.items():
        section = index.split(f"### {owner}\n")[1].split("\n###")[0]
        for caller in callers:
            assert caller in section

    for owner, token in (
        ("training-frame", "sessions/active.html"),
        ("queue-row", "active-session.js"),
        ("order-save", "rejected"),
        ("switch-request", "unsaved"),
    ):
        assert token in index.split(f"### {owner}\n")[1].split("\n###")[0]
    assert "#443 " not in index


def test_find_training_dialog_styles():
    index = generate()
    for rules, owner in (
        ("session-guide.css#L71-L71", "exercise-instructions"),
        ("session-guide.css#L72-L74", "training-heading"),
        ("base.css#L1219-L1222", "theme-switch"),
    ):
        assert f"{rules}) [{owner}](#{owner})" in index
    assert "sessions.css#L555-L559) [training-decision]" in index


def test_find_session_set_controls():
    index = generate()
    for owner, token in (
        ("effort-stepper", "seconds"),
        ("set-save", "Retry"),
        ("rest-clock", "extend"),
        ("result-editor", "sessions/_options.html"),
        ("correction-fields", "session-review.js"),
        ("undo-result", "sibling"),
    ):
        assert token in index.split(f"### {owner}\n")[1].split("\n###")[0]
    assert "#444 " not in index


def test_find_effort_timers_and_recovery():
    index = generate()
    for owner, names in (
        (
            "effort-timer",
            ("Hold", "Cardio", "sessions/active.html", "sessions/_cardio.html"),
        ),
        ("timer-clock", ("preparation", "overtime")),
        ("timer-refresh", ("Refresh session", "cardio-timers.js")),
        ("timer-decision", ("Finish", "discard")),
        ("cardio-field", ("duration", "distance")),
        ("cardio-save", ("Use last", "retry")),
        ("cardio-measurement", ("saved", "template")),
    ):
        entry = index.split(f"### {owner}\n")[1].split("\n###")[0]
        for name in names:
            assert name in entry
    assert "#445 " not in index


def test_find_training_review_and_decisions():
    index = generate()
    for owner, terms in {
        "review-totals": ("Duration", "sessions/_review.html"),
        "logged-review": ("correction", "sessions/active.html"),
        "logged-entry": ("Cardio", "active-session.js"),
        "review-values": ("pending", "active-session.js"),
        "finish-review": ("unsaved", "sessions/active.html"),
        "session-notes": ("Workout notes", "sessions/_review.html"),
        "training-decision": (
            "Keep training",
            "sessions/_review.html",
            "sessions/_options.html",
        ),
        "discard-attempt": ("saved results", "sessions/_options.html"),
    }.items():
        entry = index.split(f"### {owner}\n")[1].split("\n###")[0]
        for term in terms:
            assert term in entry
    assert "#446 " not in index
    assert "owned ranges" in index


def test_follow_renamed_imports_to_production_calls():
    index = generate()
    for component, caller in (
        ("icon", "home/_week.html#L67"),
        ("icon", "components/ui.html#L10"),
        ("personal-program-facts", "components/library_cards.html#L77"),
    ):
        section = index.split(f"### {component}\n")[1].split("\n###")[0]
        consumers = section.split("**Consumers**")[1]
        assert caller in consumers


def test_follow_each_source_to_a_production_entry_point():
    import re

    inventory = generate().split("## Source ledger")[1]
    paths = {}
    for section in inventory.split("### `")[1:]:
        name, _, body = section.partition("`\n")
        references = body.split("\n- [")[0]
        paths[name] = re.findall(r"\]\(\.\./app/([^#]+)#", references)
    reachable = {"frontend/input_styles.css", "application.py"}
    reachable.update(
        ref for refs in paths.values() for ref in refs if ref.startswith("routes/")
    )
    # Follow the links outwards from entry points, excluding isolated cycles.
    while (
        targets := {
            "frontend/" + name
            for name, refs in paths.items()
            if reachable.intersection(refs)
        }
        - reachable
    ):
        reachable.update(targets)
    assert not [name for name in paths if "frontend/" + name not in reachable]


def test_conditional_action_classes():
    index = generate()
    for owner, callers in {
        "primary-action": [
            "components/resume.html:20",
            "components/resume.html:22",
            "components/resume.html:24",
            "home/_workout_row.html:75",
        ],
        "secondary-action": [
            "components/schedule.html:60",
            "home/_workout_row.html:75",
        ],
    }.items():
        links = (
            index.split(f"### {owner}\n")[1].split("**Consumers** ")[1].splitlines()[0]
        )
        for caller in callers:
            assert f"[{caller}]" in links
