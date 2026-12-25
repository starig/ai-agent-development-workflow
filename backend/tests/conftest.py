import os
import subprocess
import sys
from collections.abc import AsyncIterator, Iterator
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from psycopg import connect, sql
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from messagekit.database import session_scope
from messagekit.main import app


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    url = make_url(
        os.getenv(
            "TEST_DATABASE_URL", "postgresql+psycopg://postgres@127.0.0.1:5432/messagekit_test"
        )
    )
    if not url.database or not url.database.endswith("_test"):
        raise ValueError("TEST_DATABASE_URL must refer to an isolated database ending in _test.")

    # Migrate a private schema so concurrent runs never share or truncate existing test data.
    schema = f"run_{uuid4().hex}"
    schema_name = sql.Identifier(schema)
    address = url.set(drivername="postgresql").render_as_string(hide_password=False)
    scoped = url.update_query_dict({"options": f"-csearch_path={schema}"}).render_as_string(
        hide_password=False
    )
    with connect(address, autocommit=True) as connection:
        connection.execute(sql.SQL("CREATE SCHEMA {}").format(schema_name))
        try:
            subprocess.run(
                [sys.executable, "-m", "alembic", "upgrade", "head"],
                env={**os.environ, "DATABASE_URL": scoped},
                check=True,
            )
            yield scoped
        finally:
            connection.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(schema_name))


@pytest.fixture
async def client(database_url: str) -> AsyncIterator[AsyncClient]:
    engine = create_async_engine(database_url)
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def test_session() -> AsyncIterator[AsyncSession]:
        async with sessions() as session:
            yield session

    app.dependency_overrides[session_scope] = test_session
    try:
        async with engine.begin() as connection:
            await connection.execute(text("TRUNCATE templates, activities"))
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            yield client
    finally:
        del app.dependency_overrides[session_scope]
        await engine.dispose()
