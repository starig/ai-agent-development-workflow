from uuid import uuid4

from fastapi.testclient import TestClient

COLLECTION = "/api/v1/templates"


def draft(name: str, body: str = "Ready", language: str = "en") -> dict[str, str]:
    return {"name": name, "category": "UTILITY", "language": language, "body": body}


def create(client: TestClient) -> str:
    response = client.post(COLLECTION, json=draft("sample_" + uuid4().hex))
    assert response.status_code == 201
    return COLLECTION + "/" + response.json()["id"]
