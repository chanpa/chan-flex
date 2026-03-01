.PHONY: uv
uv:
	@command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh

node_modules:
	npm install

run: uv
	uv run uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload --lifespan on --log-level debug

format: uv node_modules
	uv run ruff check --select I --fix
	uv run ruff format
	npx prettier --write **/*.html --tab-width 4

tailwind: node_modules
	npx @tailwindcss/cli -i ./app/frontend/input_styles.css -o ./app/frontend/static/styles.css --watch