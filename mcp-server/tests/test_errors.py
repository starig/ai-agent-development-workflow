import httpx
import pytest
from mcp.server.fastmcp.exceptions import ToolError
from pydantic import ValidationError

from messagekit_mcp.client import Settings, TemplateClient
from messagekit_mcp.server import create_server

REFERENCE = {"template_id": "907b1015-16e8-47b6-9f69-4db2c7284267", "version": 1}


@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("list_templates", {"page_size": 101}),
        ("list_templates", {"status": "UNKNOWN"}),
        ("list_templates", {"unexpected": "value"}),
        ("get_template", {"template_id": "private"}),
        ("update_template", {**REFERENCE, "changes": {}}),
        ("update_template", {**REFERENCE, "changes": {"name": None}}),
        ("submit_template_for_review", {**REFERENCE, "version": 0}),
    ],
)
async def test_invalid_input(tool: str, arguments: dict[str, object]) -> None:
    def unexpected(request: httpx.Request) -> httpx.Response:
        pytest.fail("Invalid input reached HTTP transport")

    server = create_server(TemplateClient(Settings(), httpx.MockTransport(unexpected)))
    with pytest.raises(ToolError) as caught:
        await server.call_tool(tool, arguments)
    assert "private" not in str(caught.value)


@pytest.mark.parametrize(
    ("status", "code", "expected"),
    [
        (422, "validation_error", "validation_error"),
        (409, "version_conflict", "reconcile"),
        (409, "invalid_transition", "current state"),
        (500, "private", "HTTP 500"),
        (200, "private", "invalid response"),
    ],
)
async def test_safe_failures(status: int, code: str, expected: str) -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, json={"error": {"code": code, "message": "private"}})

    server = create_server(TemplateClient(Settings(), httpx.MockTransport(fail)))
    with pytest.raises(ToolError, match=expected) as caught:
        await server.call_tool("submit_template_for_review", REFERENCE)
    assert "private" not in str(caught.value)


@pytest.mark.parametrize(
    ("failure", "expected"),
    [(httpx.ReadTimeout("private"), "timed out"), (httpx.ConnectError("private"), "unreachable")],
)
async def test_network_failure(failure: httpx.HTTPError, expected: str) -> None:
    attempts: list[httpx.Request] = []

    def fail(request: httpx.Request) -> httpx.Response:
        attempts.append(request)
        raise failure

    settings = Settings(mcp_timeout_seconds=3)
    server = create_server(TemplateClient(settings, httpx.MockTransport(fail)))
    with pytest.raises(ToolError, match=expected) as caught:
        await server.call_tool("archive_template", REFERENCE)
    assert "private" not in str(caught.value)
    assert len(attempts) == 1
    assert attempts[0].extensions["timeout"]["read"] == 3


def test_timeout_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        Settings(mcp_timeout_seconds=0)
