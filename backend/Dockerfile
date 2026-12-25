FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"
WORKDIR /app

RUN useradd --create-home messagekit
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-cache
COPY src src
RUN uv sync --locked --no-dev --no-editable --no-cache
COPY alembic.ini ./
COPY migrations migrations
USER messagekit
EXPOSE 8000
CMD ["uvicorn", "messagekit.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
