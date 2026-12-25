"""Run against a disposable backend. Leaves one uniquely named template in review."""

import asyncio
import sysconfig
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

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


async def smoke() -> None:
    async with connect(str(Settings().api_url)) as session:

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
        print(f"Verified all eight tools over stdio against MessageKit. Left {name} in review.")


if __name__ == "__main__":
    asyncio.run(smoke())
