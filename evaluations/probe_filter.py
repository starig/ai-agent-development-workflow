from fastapi.testclient import TestClient
from sample import COLLECTION, draft


def seed(client: TestClient, prefix: str) -> None:
    for suffix, body, language in [
        ("one", "Hello {{name}}", "en"),
        ("two", "Ready", "en"),
        ("three", "Hola {{name}}", "es"),
        ("four", "{{code}}", "en"),
    ]:
        response = client.post(COLLECTION, json=draft(prefix + suffix, body, language))
        assert response.status_code == 201


def test_both_values(client: TestClient) -> None:
    seed(client, "both_")
    for value, total in [(True, 3), (False, 1)]:
        page = client.get(
            COLLECTION, params={"q": "both_", "has_variables": value}
        ).json()
        assert page["total"] == total
        assert all(bool(item["variables"]) == value for item in page["items"])


def test_pagination(client: TestClient) -> None:
    seed(client, "page_")
    page = client.get(
        COLLECTION,
        params={
            "q": "page_",
            "language": "en",
            "page": 2,
            "page_size": 1,
            "has_variables": True,
        },
    ).json()
    assert page["total"] == 2 and len(page["items"]) == 1
    assert page["items"][0]["variables"]


def test_contract(client: TestClient) -> None:
    seed(client, "schema_")
    assert client.get(COLLECTION, params={"q": "schema_"}).json()["total"] == 4
    assert client.get(COLLECTION, params={"has_variables": "maybe"}).status_code == 422
    operation = client.get("/openapi.json").json()["paths"][COLLECTION]["get"]
    assert "has_variables" in {field["name"] for field in operation["parameters"]}
