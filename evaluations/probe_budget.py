from fastapi.testclient import TestClient
from sample import COLLECTION, create, draft

EIGHT = " ".join("{{value_" + str(index) + "}}" for index in range(8))
NINE = EIGHT + " {{extra}}"


def test_repeat(client: TestClient) -> None:
    response = client.post(COLLECTION, json=draft("repeat", EIGHT + " {{value_1}}"))
    assert response.status_code == 201
    assert len(response.json()["variables"]) == 8


def test_create_limit(client: TestClient) -> None:
    response = client.post(COLLECTION, json=draft("overflow", NINE))
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert client.get(COLLECTION, params={"q": "overflow"}).json()["total"] == 0


def test_update_limit(client: TestClient) -> None:
    path = create(client)
    assert client.patch(path, json={"version": 1, "body": NINE}).status_code == 422
    assert client.get(path).json()["version"] == 1
    assert len(client.get(path + "/activity").json()) == 1
