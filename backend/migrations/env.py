import asyncio

from alembic import context
from sqlalchemy.engine import Connection

from messagekit.database import DATABASE_URL, Base, engine


def migrate(connection: Connection | None = None) -> None:
    context.configure(connection=connection, url=DATABASE_URL, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


async def online() -> None:
    async with engine.connect() as connection:
        await connection.run_sync(migrate)
    await engine.dispose()


if context.is_offline_mode():
    migrate()
else:
    asyncio.run(online())
