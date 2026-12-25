from httpx import AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from messagekit.seed import EXAMPLES, install_examples


async def test_seed_respects_existing_records_on_startup(
    client: AsyncClient, database_url: str
) -> None:
    engine = create_async_engine(database_url)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    collection = "/api/v1/templates"
    try:
        async with sessions.begin() as session:
            await install_examples(session, if_empty=True)
        page = (await client.get(collection, params={"page_size": 100})).json()
        assert page["total"] == len(EXAMPLES) >= 15
        draft = next(item for item in page["items"] if item["status"] == "DRAFT")
        deleted = await client.delete(
            f"{collection}/{draft['id']}", params={"version": draft["version"]}
        )
        assert deleted.status_code == 204
        async with sessions.begin() as session:
            await install_examples(session, if_empty=True)
        assert (await client.get(collection)).json()["total"] == len(EXAMPLES) - 1
        async with sessions.begin() as session:
            await install_examples(session, if_empty=False)
        assert (await client.get(collection)).json()["total"] == len(EXAMPLES)
    finally:
        await engine.dispose()
