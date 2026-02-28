.PHONY: uv
uv:
	@command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh

run: uv
	uv run uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload --lifespan on --log-level debug

format: uv
	uv run ruff check --select I --fix
	uv run ruff format

tailwind:
	npx @tailwindcss/cli -i ./app/frontend/input_styles.css -o ./app/frontend/static/styles.css --watch