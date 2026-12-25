import asyncio
from uuid import UUID

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from messagekit import service
from messagekit.database import MessageTemplate
from messagekit.main import app

COLLECTION = "/api/v1/templates"
DRAFT = {
    "name": "order_confirmation",
    "language": "en",
    "category": "UTILITY",
    "body": "Hello {{name}}. Order {{order_id}} for {{name}}.",
}


async def create(client: AsyncClient, **changes: str) -> str:
    response = await client.post(COLLECTION, json=DRAFT | changes)
    assert response.status_code == 201, response.text
    return f"{COLLECTION}/{response.json()['id']}"


async def test_create_and_preview(client: AsyncClient) -> None:
    path = await create(client)
    template = (await client.get(path)).json()
    assert template["status"] == "DRAFT"
    assert template["version"] == 1
    assert template["variables"] == ["name", "order_id"]
    assert template["created_at"].endswith("Z")
    preview = await client.post(
        path + "/preview", json={"values": {"name": "{{order_id}}", "order_id": "X12"}}
    )
    assert preview.json() == {"rendered": "Hello {{order_id}}. Order X12 for {{order_id}}."}
    assert len((await client.get(path + "/activity")).json()) == 1


@pytest.mark.parametrize(
    "samples",
    [
        {"name": "Ada"},
        {"name": "Ada", "order_id": " "},
        {"name": "Ada", "order_id": "X12", "extra": "oops"},
    ],
)
async def test_preview_requires_exact_nonblank_samples(
    client: AsyncClient, samples: dict[str, str]
) -> None:
    response = await client.post(await create(client) + "/preview", json={"values": samples})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "Forbidden"),
        ("name", "with spaces"),
        ("name", "prefix__suffix"),
        ("name", "_first"),
        ("name", "name_"),
        ("name", "name\n"),
        ("name", "a" * 65),
        ("language", "EN"),
        ("language", "en-US"),
        ("category", "UNKNOWN"),
        ("body", ""),
        ("body", "    "),
        ("body", "{{}}"),
        ("body", "{{ first_name }}"),
        ("body", "{{a__b}}"),
        ("body", "{{first_name}"),
        ("body", "{{{name}}}"),
        ("body", "{name}"),
        ("body", "{{" + "a" * 65 + "}}"),
        ("body", "line\x00break"),
    ],
)
async def test_invalid_inputs(client: AsyncClient, field: str, value: str) -> None:
    response = await client.post(COLLECTION, json=DRAFT | {field: value})
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == "validation_error"


async def test_unique_name_per_language_and_rollback(client: AsyncClient) -> None:
    await create(client)
    second = await create(client, language="fr")
    duplicate = await client.post(COLLECTION, json=DRAFT)
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "duplicate_name"
    conflict = await client.patch(second, json={"version": 1, "language": "en"})
    assert conflict.status_code == 409
    assert (await client.get(second)).json()["language"] == "fr"
    assert len((await client.get(second + "/activity")).json()) == 1


async def test_patch_and_delete(client: AsyncClient) -> None:
    path = await create(client)
    updated = await client.patch(path, json={"version": 1, "body": "Welcome {{first_name}}!"})
    assert updated.status_code == 200
    assert updated.json()["variables"] == ["first_name"]
    assert updated.json()["version"] == 2
    stale = await client.delete(path, params={"version": 1})
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "version_conflict"
    assert (await client.delete(path, params={"version": 2})).status_code == 204
    assert (await client.get(path)).status_code == 404
    assert (await client.get(path + "/activity")).status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"version": 1},
        {"name": "new_name"},
        {"version": True, "name": "new_name"},
        {"version": 1, "status": "APPROVED"},
        {"version": 1, "name": None},
        {"version": 1, "body": "{{bad"},
    ],
)
async def test_invalid_patch(client: AsyncClient, payload: dict[str, object]) -> None:
    response = await client.patch(await create(client), json=payload)
    assert response.status_code == 422


async def test_parallel_writes_produce_one_event(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Both writers must read version 1 before either attempts a database write.
    barrier = asyncio.Barrier(2)
    original = service.current

    async def synchronized_read(
        session: AsyncSession, template_id: UUID, version: int
    ) -> MessageTemplate:
        template = await original(session, template_id, version)
        await asyncio.wait_for(barrier.wait(), timeout=5)
        return template

    monkeypatch.setattr(service, "current", synchronized_read)
    path = await create(client)
    responses = await asyncio.gather(
        client.patch(path, json={"version": 1, "body": "First"}),
        client.patch(path, json={"version": 1, "body": "Second"}),
    )
    success, conflict = sorted(responses, key=lambda response: response.status_code)
    assert success.status_code == 200
    assert conflict.status_code == 409
    assert conflict.json()["error"]["code"] == "version_conflict"
    assert (await client.get(path)).json() == success.json()
    events = (await client.get(path + "/activity")).json()
    assert [(event["action"], event["version"]) for event in events] == [
        ("UPDATED", 2),
        ("CREATED", 1),
    ]


async def test_lifecycle_and_history(client: AsyncClient) -> None:
    path = await create(client)
    steps = [
        ("submit", "SUBMITTED", "IN_REVIEW"),
        ("demo/reject", "REJECTED", "REJECTED"),
        ("revise", "REVISED", "DRAFT"),
        ("submit", "SUBMITTED", "IN_REVIEW"),
        ("demo/approve", "APPROVED", "APPROVED"),
        ("archive", "ARCHIVED", "ARCHIVED"),
    ]
    for version, (endpoint, _, status) in enumerate(steps, start=1):
        response = await client.post(f"{path}/{endpoint}", json={"version": version})
        assert response.status_code == 200
        assert response.json()["status"] == status
        assert response.json()["version"] == version + 1
        if status != "DRAFT":
            assert (
                await client.patch(path, json={"version": version + 1, "body": "oops"})
            ).status_code == 409
            assert (await client.delete(path, params={"version": version + 1})).status_code == 409
            failure = await client.post(path + "/submit", json={"version": version + 1})
            assert failure.status_code == 409
            assert failure.json()["error"]["code"] == "invalid_transition"
    events = (await client.get(path + "/activity")).json()
    assert [event["version"] for event in events] == list(range(7, 0, -1))
    assert [event["action"] for event in reversed(events)] == [
        "CREATED",
        *[step[1] for step in steps],
    ]


async def test_search_filters_sort_and_pagination(client: AsyncClient) -> None:
    await create(client, name="beta", body="10% saved")
    await create(client, name="alpha", body="10% SAVED")
    await create(client, name="gamma", body="100 saved")
    await create(client, name="delta", body="10% saved", category="MARKETING")
    await create(client, name="epsilon", body="10% saved", language="fr")
    submitted = await create(client, name="zeta", body="10% saved")
    await client.post(submitted + "/submit", json={"version": 1})
    filters = {
        "q": "% saved",
        "category": "UTILITY",
        "language": "en",
        "status": "DRAFT",
        "page_size": "1",
        "sort": "name",
        "order": "asc",
    }
    for number, name in enumerate(["alpha", "beta"], start=1):
        page = (await client.get(COLLECTION, params=filters | {"page": str(number)})).json()
        assert page["total"] == 2
        assert page["page"] == number
        assert [item["name"] for item in page["items"]] == [name]
    assert (await client.get(COLLECTION, params={"q": "ALPH"})).json()["total"] == 1
    assert (await client.get(COLLECTION, params={"page_size": 101})).status_code == 422


async def test_probes_and_missing_route(client: AsyncClient) -> None:
    assert (await client.get("/health")).status_code == 200
    assert (await client.get("/ready")).status_code == 200
    assert (await client.get("/unknown")).json()["error"]["code"] == "not_found"


def test_patch_contract_allows_omission_but_not_null() -> None:
    schema = app.openapi()["components"]["schemas"]["TemplateUpdate"]
    assert schema["required"] == ["version"]
    assert schema["minProperties"] == 2
    for field in ("name", "category", "language", "body"):
        definition = schema["properties"][field]
        assert (
            definition.get("type") == "string"
            or definition.get("$ref") == "#/components/schemas/Category"
        )
