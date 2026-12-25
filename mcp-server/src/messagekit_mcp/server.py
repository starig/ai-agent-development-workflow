from collections.abc import Sequence
from typing import Annotated, Literal
from uuid import UUID

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ContentBlock, ToolAnnotations
from pydantic import Field, ValidationError

from .client import PublicError, Settings, TemplateClient
from .models import (
    Activity,
    Body,
    Category,
    Changes,
    History,
    Language,
    Name,
    Page,
    Preview,
    Status,
    Template,
    Version,
)

READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)
CREATE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)
MODIFY = ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=False)


class MessageKitServer(FastMCP[None]):
    async def call_tool(
        self, name: str, arguments: dict[str, object]
    ) -> Sequence[ContentBlock] | dict[str, object]:
        # FastMCP normally ignores unknown arguments and includes input values in errors.
        schemas = {tool.name: tool.inputSchema for tool in await self.list_tools()}
        if name not in schemas or arguments.keys() - schemas[name]["properties"].keys():
            raise ToolError("Unknown tool or argument. Check the advertised input schema.")
        try:
            return await super().call_tool(name, arguments)
        except ToolError as error:
            cause = error.__cause__
            if isinstance(cause, PublicError):
                raise ToolError(str(cause)) from None
            if isinstance(cause, ValidationError):
                field = cause.errors(include_input=False)[0]["loc"][0]
                raise ToolError(f"Invalid {field}. Check the advertised input schema.") from None
            raise ToolError("Unable to complete the MessageKit tool call.") from None


def create_server(client: TemplateClient) -> MessageKitServer:
    server = MessageKitServer("MessageKit", log_level="WARNING")

    @server.tool(annotations=READ)
    async def list_templates(
        search: Annotated[str, Field(max_length=4096, pattern=r"^[^\x00]*$")] = "",
        status: Status | None = None,
        category: Category | None = None,
        language: Language | None = None,
        page: Annotated[int, Field(ge=1, le=2147483647, strict=True)] = 1,
        page_size: Annotated[int, Field(ge=1, le=100, strict=True)] = 10,
        sort: Literal["updated_at", "name"] = "updated_at",
        order: Literal["desc", "asc"] = "desc",
    ) -> Page:
        """Search by name or body. Combine filters and advance page until total is reached."""
        filters = {
            "q": search or None,
            "status": status,
            "category": category,
            "language": language,
        }
        params: dict[str, str | int] = {
            "page": page,
            "page_size": page_size,
            "sort": sort,
            "order": order,
        }
        params.update({key: value for key, value in filters.items() if value is not None})
        return await client.request("GET", "", Page, params=params)

    @server.tool(annotations=READ)
    async def get_template(template_id: UUID) -> Template:
        """Read a template by UUID, including current state, variable names and version."""
        return await client.request("GET", f"/{template_id}", Template)

    @server.tool(annotations=CREATE)
    async def create_template(
        name: Name, category: Category, language: Language, body: Body
    ) -> Template:
        """Create a draft. Use snake_case, a two-letter language and {{variable_name}} slots."""
        payload: dict[str, object] = {
            "name": name,
            "category": category,
            "language": language,
            "body": body,
        }
        return await client.request("POST", "", Template, payload=payload)

    @server.tool(annotations=MODIFY)
    async def update_template(template_id: UUID, version: Version, changes: Changes) -> Template:
        """Edit a draft at the observed version. Pass only changed fields, never null."""
        fields = changes.model_dump(exclude_unset=True)
        if not fields or None in fields.values():
            raise PublicError("Supply at least one changed field and omit null fields.")
        return await client.request(
            "PATCH", f"/{template_id}", Template, payload={"version": version, **fields}
        )

    @server.tool(annotations=READ)
    async def preview_template(template_id: UUID, values: dict[str, str]) -> Preview:
        """Render a saved template using exactly one nonblank example per distinct variable."""
        return await client.request(
            "POST", f"/{template_id}/preview", Preview, payload={"values": values}
        )

    @server.tool(annotations=MODIFY)
    async def submit_template_for_review(template_id: UUID, version: Version) -> Template:
        """Move a draft into simulated review. Editing is locked while in review."""
        return await client.request(
            "POST", f"/{template_id}/submit", Template, payload={"version": version}
        )

    @server.tool(annotations=MODIFY)
    async def archive_template(template_id: UUID, version: Version) -> Template:
        """Permanently archive a draft, approved or rejected template at the observed version."""
        return await client.request(
            "POST", f"/{template_id}/archive", Template, payload={"version": version}
        )

    @server.tool(annotations=READ)
    async def get_template_activity(template_id: UUID) -> History:
        """Inspect changes and lifecycle events, newest first."""
        items = await client.request("GET", f"/{template_id}/activity", list[Activity])
        return History(items=items)

    return server


def main() -> None:
    create_server(TemplateClient(Settings())).run(transport="stdio")
