.PHONY: dev build watch migrate upgrade downgrade status history seed seed-ppl reset install server-setup test test-e2e check-uv check-node check-tailwind check-prettier

# ── Dependency checks ─────────────────────────────────────────────────────────

node_bin := $(shell sh scripts/node-bin.sh)
ifneq ($(node_bin),)
export PATH := $(node_bin):$(PATH)
endif

make_root := $(shell cd "$$(dirname "$(firstword $(MAKEFILE_LIST))")" && pwd)
uv_version := $(shell awk '$$1 == "uv" { print $$2 }' "$(make_root)/.tool-versions")
uv_install_dir := $(make_root)/.uv-bin/$(uv_version)
export PATH := $(uv_install_dir):$(PATH)

check-uv:
	@set -eu; \
		test -n "$(uv_version)" || { echo "Error: no uv version pinned in .tool-versions."; exit 1; }; \
		if [ "$$(uv --version 2>/dev/null | cut -d ' ' -f 2)" != "$(uv_version)" ]; then \
			echo "Installing uv $(uv_version) in $(uv_install_dir)..."; \
			installer=$$(mktemp); trap 'rm -f "$$installer"' EXIT; \
			curl -LsSf "https://astral.sh/uv/$(uv_version)/install.sh" -o "$$installer"; \
			UV_UNMANAGED_INSTALL="$(uv_install_dir)" sh "$$installer"; \
		fi; \
		test "$$(uv --version | cut -d ' ' -f 2)" = "$(uv_version)"

check-node:
	@which npm > /dev/null 2>&1 || (echo "Error: Node.js/npm not found. Please install Node.js first." && exit 1)
	@required=$$(sed 's/^v//; s/\..*//' .nvmrc); actual=$$(node -p 'process.versions.node.split(".")[0]'); \
		test "$$actual" = "$$required" || { echo "Error: Node.js $$required (see .nvmrc) is required; found $$actual."; exit 1; }

check-tailwind: check-node
	@which npx > /dev/null 2>&1 || (echo "Error: Node.js/npx not found. Please install Node.js first." && exit 1)
	@npx tailwindcss --version > /dev/null 2>&1 || (echo "Installing Tailwind CSS..." && npm install)

check-prettier: check-node
	@which npx > /dev/null 2>&1 || (echo "Error: Node.js/npx not found. Please install Node.js first." && exit 1)
	@npx prettier --version > /dev/null 2>&1 || (echo "Installing Pretttier..." && npm install)

# ── Setup ─────────────────────────────────────────────────────────────────────

install: check-uv check-tailwind
	uv sync

# ── Docker server setup ──────────────────────────────────────────────────────

server-setup:
	@bash scripts/server-setup.sh

# ── Dev ───────────────────────────────────────────────────────────────────────

dev: install
	$(MAKE) -f "$(firstword $(MAKEFILE_LIST))" bootstrap-dev-db
	npx tailwindcss -i ./app/frontend/input_styles.css -o ./app/frontend/static/styles.css
	ENV=dev AUTH_PROVIDER="$${AUTH_PROVIDER:-local}" SECRET_KEY="$${SECRET_KEY:-local-manual-testing-secret}" ADMIN_EMAIL="$${ADMIN_EMAIL:-admin@example.test}" uv run uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload --lifespan on --log-level debug

css: check-tailwind
	npx tailwindcss -i ./app/frontend/input_styles.css -o ./app/frontend/static/styles.css

watch: check-tailwind
	npx tailwindcss -i ./app/frontend/input_styles.css -o ./app/frontend/static/styles.css --watch

format: check-uv check-prettier
	uv run ruff check --select I --fix
	uv run ruff format
	npx prettier --write "app/frontend/templates/**/*.html"

# ── Checks ───────────────────────────────────────────────────────────────────

.PHONY: check-css check-html
check-html: check-prettier
	npx prettier --check "app/frontend/templates/**/*.html"

check-css: check-node
	@set -eu; output=$$(mktemp); trap 'rm -f "$$output"' EXIT; \
		npx tailwindcss -i ./app/frontend/input_styles.css -o "$$output"; \
		git show :app/frontend/static/styles.css | cmp -s - "$$output" || \
		{ echo 'Run make css and stage app/frontend/static/styles.css'; exit 1; }

tooling_files := tests/test_batch_audit.py tests/test_batch_order.py tests/test_check_commit.py \
    tests/test_obsolete_verification.py tests/test_workflow.py
migration_files := tests/test_exercise_identity.py tests/test_exercise_seeding.py \
    tests/test_exercise_types.py tests/test_runtime.py tests/test_seed_programs.py
# Chromium waits on interaction and network events. The joint queue can
# use an extra worker per two CPUs while keeping serial overrides intact.
test-full: PYTEST_WORKERS ?= $$(uv run --locked python -c 'import os; n = os.process_cpu_count() or 1; print(n + n // 2)')
test-full: pytest_limit := 12
PYTEST_WORKERS ?= auto
pytest_limit := 8
pytest_dist := worksteal
pytest_suite = uv run --locked pytest --durations=25 -n $(PYTEST_WORKERS) --maxprocesses=$(pytest_limit) --dist=$(pytest_dist)

.PHONY: test-tooling test-publication test-migrations test-source test-full
test-tooling: check-uv
	$(pytest_suite) $(tooling_files) -m 'not publication'

test-publication: check-uv
	$(pytest_suite) $(tooling_files) -m publication

test-migrations: check-uv check-node
	$(pytest_suite) $(migration_files)

# New files default to source. Local make test always runs the entire suite.
test-source: pytest_selection := $(addprefix --ignore=,$(tooling_files) $(migration_files))
test-full: pytest_selection := e2e tests
test-full: extra_checks := install-chromium
test test-full: check-ui
test test-source test-full: check-uv check-node
	npm ci
	uv sync --locked --all-groups
	$(MAKE) -j4 check-css check-html check-quality check-production-import $(extra_checks)
	$(pytest_suite) $(pytest_selection)

.PHONY: check-production-import
check-production-import: check-uv
	@set -eu; prod_root=$$(mktemp -d); trap 'rm -rf "$$prod_root"' EXIT; \
		prod_env="$$prod_root/.venv"; \
		UV_PROJECT_ENVIRONMENT="$$prod_env" uv sync --locked --no-dev; \
		SECRET_KEY=test-secret-key ADMIN_EMAIL=admin@example.test UV_PROJECT_ENVIRONMENT="$$prod_env" uv run --locked --no-dev python -c "from app.main import app; assert app"

.PHONY: install-chromium browser-deps test-ui
install-chromium: check-uv
	uv run --locked playwright install --only-shell chromium

browser-deps: install-chromium check-node
	@test -f node_modules/@fontsource/barlow/files/barlow-latin-400-normal.woff2 || npm ci

# Focused runs share their selections with test-ui so the combined suite
# starts pytest once and can reuse module-scoped browser fixtures.
test-ui-screenshots_files := e2e/test_ui_regressions.py::test_ui_screenshots e2e/test_ui_regressions.py::test_ui_screenshots_training \
    e2e/test_ui_regressions.py::test_ui_screenshots_finish
test-ui-sessions_files := e2e/test_ui_regressions.py::test_phone_keeps_next_set_reachable \
	e2e/test_application_journeys.py::test_active_workout_logs_set_and_finishes_session \
	e2e/test_application_journeys.py::test_active_session_completions_move_to_bottom_and_preserve_order
test-ui-programs_files := e2e/test_dashboard_training.py e2e/test_run_journey.py
test-ui-progress_files := e2e/test_progress_visuals.py e2e/test_cardio_exercise_progress.py

ui_targets := test-ui-screenshots test-ui-sessions test-ui-programs test-ui-progress
test-ui_files := $(foreach target,$(ui_targets),$($(target)_files))

.PHONY: test-ui $(ui_targets)
test-ui $(ui_targets): browser-deps
	uv run --locked pytest -q $($@_files)

test-python-programs_files := tests/test_program_following.py tests/test_program_weeks.py \
	tests/test_run_outcomes.py tests/test_dashboard_suggestions.py tests/test_plan_archives.py
test-python-sessions_files := tests/test_session_*.py tests/test_cardio_results.py tests/test_workout_history.py
test-python-progress_files := tests/test_*progress.py tests/test_progress_shortcuts.py

python_targets := test-python-programs test-python-sessions test-python-progress
.PHONY: $(python_targets)
$(python_targets): check-uv
	uv run --locked pytest -q $($@_files)

browser-journeys := e2e/test_application_journeys.py e2e/test_workout_order.py
browser-catalog := e2e/test_catalog_journeys.py e2e/test_equipment_setups.py
browser-navigation := e2e/test_library_navigation.py e2e/test_published_cards.py \
    e2e/test_run_journey.py
browser-alternatives := e2e/test_exercise_alternatives.py
browser-training := e2e/test_dashboard_training.py e2e/test_dashboard_visit.py \
    e2e/test_hold_timer.py e2e/test_cardio_session.py e2e/test_focused_training.py \
    e2e/test_weekly_goal.py
browser-workouts := e2e/test_workout_start.py e2e/test_workout_creation.py \
    e2e/test_workout_publication.py
browser-progress := e2e/test_browser_diagnostics.py e2e/test_progress_visuals.py \
    e2e/test_cardio_exercise_progress.py e2e/test_cardio_plan_progress.py \
    e2e/test_progress_workout_journey.py e2e/test_hold_progress.py
browser_groups := journeys catalog navigation alternatives training workouts progress
browser-remaining := e2e $(addprefix --ignore=,$(foreach group,$(browser_groups),$(browser-$(group))))

# Replay each indexed action, icon and feedback call once per browser setting.
# A single process collects responses across these HTTP journeys.
.PHONY: test-ui-replay
test-ui-replay: check-uv
	uv run --locked python -m pytest -q -p tests.ui_replay \
		tests/test_alternative_progress.py tests/test_cardio_planning.py \
		tests/test_cardio_results.py tests/test_community_publication.py \
		tests/test_community_reports.py tests/test_dashboard_suggestions.py \
		tests/test_exercise_creation.py tests/test_hold_preferences.py \
		tests/test_hold_progress.py tests/test_next_targets.py \
		tests/test_plan_archives.py tests/test_program_drafts.py \
		tests/test_program_following.py tests/test_program_progress.py \
		tests/test_progress_shortcuts.py tests/test_resume_link.py \
		tests/test_run_outcomes.py tests/test_standalone_sessions.py \
		tests/test_supplementary.py tests/test_timed_strength.py \
		tests/test_timezone_preferences.py tests/test_ui_consumers.py \
		tests/test_web_flows.py tests/test_workout_creation.py \
		tests/test_workout_history.py tests/test_workout_publication.py \
		tests/test_seed_programs.py::test_tendon_program_preview

test-e2e: browser-deps
	$(pytest_suite) e2e

# CI installs the browser in a separate step before running each group.
browser_targets := $(addprefix test-browser-,$(browser_groups) remaining)
.PHONY: $(browser_targets)
# Spread adjacent slow parameter variants across workers from the first round.
test-e2e test-full $(browser_targets): pytest_dist := loadgroup
$(browser_targets): test-browser-%: check-uv
	$(pytest_suite) $(browser-$*)

# ── Prod ──────────────────────────────────────────────────────────────────────

# ── Database ──────────────────────────────────────────────────────────────────

migrate: check-uv
	uv run alembic revision --autogenerate -m "$(msg)"

upgrade: check-uv
	uv run alembic upgrade head

downgrade: check-uv
	uv run alembic downgrade -1

status: check-uv
	uv run alembic current

history: check-uv
	uv run alembic history

seed: check-uv
	uv run python -m seed_catalog core

seed-ppl: check-uv
	uv run python -m seed_catalog ppl

reset: check-uv
	rm -f chanflex.db
	$(MAKE) -f "$(firstword $(MAKEFILE_LIST))" bootstrap-dev-db

.PHONY: bootstrap-dev-db
bootstrap-dev-db: check-uv
	uv run alembic upgrade head
	uv run python -m seed_catalog default
	ENV=dev uv run python -m seed_programs

.PHONY: coverage check-coverage test-postgres check-commit verify-local
coverage: check-uv
	uv run --locked python scripts/story_coverage.py

check-coverage: check-uv
	uv run --locked python scripts/story_coverage.py --check

test-postgres: pytest_dist := loadgroup
test-postgres: check-uv
	@test -n "$$CHANFLEX_TEST_POSTGRES_URL" || { echo "Set CHANFLEX_TEST_POSTGRES_URL to a disposable database"; exit 1; }
	$(pytest_suite) --postgres -q

.PHONY: check-quality check-focused verify-focused
check-quality: check-coverage
	uv run --locked ruff check .
	uv run --locked ruff format --check .

check-commit:
	bash scripts/check-commit.sh

.PHONY: check-ui
check-ui: check-uv
	python3 scripts/check_ui.py --base "$(or $(BASE),HEAD)"

check-focused: check-quality
	sh scripts/check-focused.sh "$(BASE)"

verify-focused:
	sh scripts/verify-local.sh "$(BASE)"

verify-local: check-uv check-node
	sh scripts/verify-local.sh

.PHONY: gallery
gallery: check-uv
	uv run --locked python scripts/gallery.py
