"""Run against a disposable backend. Remove the smoke template after a successful run."""

import asyncio
import sysconfig
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID, uuid4

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from messagekit_mcp.client import Settings

TOOLS = {
    "list_templates",
    "get_template",
    "create_template",
    "update_template",
    "preview_template",
    "submit_template_for_review",
    "archive_template",
    "get_template_activity",
}


@asynccontextmanager
async def connect(origin: str) -> AsyncIterator[ClientSession]:
    command = Path(sysconfig.get_path("scripts")) / "messagekit-mcp"
    parameters = StdioServerParameters(command=str(command), env={"API_URL": origin})
    async with stdio_client(parameters) as streams, ClientSession(*streams) as session:
        await session.initialize()
        assert {tool.name for tool in (await session.list_tools()).tools} == TOOLS
        yield session


async def remove_sample(settings: Settings, identifier: UUID, version: int) -> None:
    # Review decisions, revision and draft deletion are deliberately REST-only.
    path = f"{str(settings.api_url).rstrip('/')}/api/v1/templates/{identifier}"
    async with httpx.AsyncClient(timeout=settings.mcp_timeout_seconds, trust_env=False) as client:
        for action in ("demo/reject", "revise"):
            response = await client.post(f"{path}/{action}", json={"version": version})
            response.raise_for_status()
            version = response.json()["version"]
        deleted = await client.delete(path, params={"version": version})
        deleted.raise_for_status()
        assert deleted.status_code == 204


async def smoke() -> None:
    settings = Settings()
    async with connect(str(settings.api_url)) as session:

        async def call(tool: str, **arguments: object) -> dict[str, object]:
            result = await session.call_tool(tool, arguments)
            assert not result.isError and result.structuredContent is not None, result.content
            return result.structuredContent

        name = f"mcp_smoke_{uuid4().hex}"
        created = await call(
            "create_template", name=name, category="UTILITY", language="en", body="Hi {{name}}"
        )
        identifier = created["id"]
        assert (await call("list_templates", search=name))["total"] == 1
        assert (await call("get_template", template_id=identifier))["version"] == 1
        edited = await call(
            "update_template", template_id=identifier, version=1, changes={"body": "Hello {{name}}"}
        )
        assert edited["version"] == 2
        preview = await call("preview_template", template_id=identifier, values={"name": "Ada"})
        assert preview == {"rendered": "Hello Ada"}
        submitted = await call("submit_template_for_review", template_id=identifier, version=2)
        assert submitted["status"] == "IN_REVIEW"
        rejected = await session.call_tool(
            "archive_template", {"template_id": identifier, "version": 3}
        )
        assert rejected.isError and "invalid_transition" in str(rejected.content)
        events = (await call("get_template_activity", template_id=identifier))["items"]
        assert isinstance(events, list)
        assert [event["action"] for event in events] == ["SUBMITTED", "UPDATED", "CREATED"]
        assert submitted["id"] == identifier and submitted["name"] == name
        assert isinstance(submitted["version"], int)
        await remove_sample(settings, UUID(str(identifier)), submitted["version"])
        print(f"Verified all eight tools over stdio against MessageKit. Removed {name}.")


if __name__ == "__main__":
    asyncio.run(smoke())
