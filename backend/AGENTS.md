# Backend

- Work from `backend/`. Use `uv sync --locked`, `uv run ruff check`, `uv run ruff format --check`, `uv run mypy src tests` and `uv run pytest`. Set `TEST_DATABASE_URL` to a dedicated PostgreSQL database ending in `_test` with schema creation permission. The fixture migrates a unique schema per run.
- Keep placeholder parsing and transition rules in `domain.py`. Route mutations through `service.py`. Keep simulated decisions in `demo.py`. Reject invalid state and stale versions before changing data.
- Preserve mapper version checks and flush a change before inserting its activity in the same transaction. Bulk SQL updates bypass mapper protection. Test competing writes with separate sessions.
- Use `uv run alembic revision --autogenerate -m "describe change"` against a development database. Review PostgreSQL enum changes by hand. Exercise upgrade and downgrade in a disposable database, then run `uv run alembic check`.
- Check omission, explicit null and unknown fields separately. Match Pydantic runtime rules to OpenAPI, especially optional PATCH fields. Regenerate with `uv run python -m messagekit.export_openapi > openapi.json` and coordinate client regeneration before merging.
