FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"
WORKDIR /app

RUN pip install --no-cache-dir uv==0.14.0 && useradd --create-home messagekit
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-cache
COPY src src
RUN uv sync --locked --no-dev --no-editable --no-cache
COPY alembic.ini ./
COPY migrations migrations
USER messagekit
EXPOSE 8000
CMD ["uvicorn", "messagekit.main:app", "--host", "0.0.0.0", "--port", "8000"]
