"""Send each tool through the real HTTP adapter and check the wire against OpenAPI."""

import json
from pathlib import Path

import httpx
import pytest
from jsonschema import Draft202012Validator

from messagekit_mcp.client import Settings, TemplateClient
from messagekit_mcp.server import create_server

SPEC = json.loads((Path(__file__).parents[2] / "backend/openapi.json").read_text())
BASE = "/api/v1/templates"
IDENTIFIER = "907b1015-16e8-47b6-9f69-4db2c7284267"
REFERENCE = {"template_id": IDENTIFIER}
VERSIONED = {**REFERENCE, "version": 1}
CREATE = {"name": "arrival", "category": "UTILITY", "language": "en", "body": "Hi {{name}}"}
STAMP = "2026-01-02T03:04:05Z"
EVENT = {"id": IDENTIFIER, "status": "DRAFT", "version": 1, "created_at": STAMP}
TEMPLATE = {**EVENT, **CREATE, "updated_at": STAMP, "variables": ["name"]}
PAGE = {"items": [TEMPLATE], "page": 1, "page_size": 10, "total": 1}
FILTERS = {"search": "arrival", "category": "UTILITY", "language": "en", "status": "DRAFT"}


@pytest.mark.parametrize(
    ("name", "arguments", "method", "suffix", "result"),
    [
        ("list_templates", FILTERS, "GET", "", PAGE),
        ("get_template", REFERENCE, "GET", "/{template_id}", TEMPLATE),
        ("create_template", CREATE, "POST", "", TEMPLATE),
        (
            "update_template",
            {**VERSIONED, "changes": {"body": "Hello"}},
            "PATCH",
            "/{template_id}",
            TEMPLATE,
        ),
        (
            "preview_template",
            {**REFERENCE, "values": {"name": "Ada"}},
            "POST",
            "/{template_id}/preview",
            {"rendered": "Hi Ada"},
        ),
        ("submit_template_for_review", VERSIONED, "POST", "/{template_id}/submit", TEMPLATE),
        ("archive_template", VERSIONED, "POST", "/{template_id}/archive", TEMPLATE),
        (
            "get_template_activity",
            REFERENCE,
            "GET",
            "/{template_id}/activity",
            [{**EVENT, "action": "CREATED"}],
        ),
    ],
)
async def test_tool_contract(
    name: str, arguments: dict[str, object], method: str, suffix: str, result: object
) -> None:
    requests: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(201 if name == "create_template" else 200, json=result)

    server = create_server(TemplateClient(Settings(), httpx.MockTransport(handle)))
    await server.call_tool(name, arguments)
    (request,) = requests
    assert request.method == method
    assert request.url.path == BASE + suffix.format(**REFERENCE)
    operation = SPEC["paths"][BASE + suffix][method.lower()]
    validator = Draft202012Validator(SPEC)

    if method != "GET":
        payload = json.loads(request.content)
        schema = operation["requestBody"]["content"]["application/json"]["schema"]
        validator.evolve(schema=schema).validate(payload)
        if "version" in arguments:
            assert payload["version"] == arguments["version"]
        if name == "update_template":
            assert payload == {"version": 1, "body": "Hello"}
    if name == "list_templates":
        assert {parameter["name"] for parameter in operation["parameters"]} == set(
            request.url.params
        )
        assert request.url.params["q"] == "arrival"
        assert request.url.params["language"] == "en"
    status = "201" if name == "create_template" else "200"
    response_schema = operation["responses"][status]["content"]["application/json"]["schema"]
    validator.evolve(schema=response_schema).validate(result)


async def test_filter_options_follow_api() -> None:
    tools = await create_server(TemplateClient(Settings())).list_tools()
    listing = next(tool for tool in tools if tool.name == "list_templates")
    for field in ("category", "status"):
        expected = SPEC["components"]["schemas"][field.title()]["enum"]
        assert listing.inputSchema["properties"][field]["anyOf"][0]["enum"] == expected
