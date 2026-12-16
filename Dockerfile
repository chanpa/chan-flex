FROM node:26-bookworm-slim AS css
WORKDIR /build
COPY package*.json ./
RUN npm ci
COPY app ./app
RUN npx tailwindcss -i ./app/frontend/input_styles.css -o /tmp/styles.css && cmp /tmp/styles.css app/frontend/static/styles.css

FROM python:3.14-slim-trixie
WORKDIR /srv/chanflex
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/srv/chanflex/.venv/bin:$PATH"
RUN apt-get update && apt-get install -y --no-install-recommends postgresql-client-17 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd -g 10001 chanflex && useradd -u 10001 -g chanflex chanflex
COPY pyproject.toml uv.lock ./
RUN --mount=from=ghcr.io/astral-sh/uv:0.13.15,source=/uv,target=/bin/uv uv sync --locked --no-dev --no-cache
COPY --from=css /build/app ./app
COPY alembic ./alembic
COPY alembic.ini .
COPY seed_exercise_definitions.py ./
COPY scripts/backup_database.py ./scripts/
USER 10001:10001
EXPOSE 8001
CMD ["python", "-m", "app.runtime", "serve"]
