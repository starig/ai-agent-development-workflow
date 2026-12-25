from fastapi.testclient import TestClient
from sample import create


def pending(client: TestClient) -> str:
    path = create(client)
    assert client.post(path + "/submit", json={"version": 1}).status_code == 200
    return path


def test_withdraw(client: TestClient) -> None:
    path = pending(client)
    result = client.post(path + "/withdraw", json={"version": 2}).json()
    assert (result["status"], result["version"]) == ("DRAFT", 3)
    assert client.get(path + "/activity").json()[0]["action"] == "WITHDRAWN"


def test_draft(client: TestClient) -> None:
    path = create(client)
    assert client.post(path + "/withdraw", json={"version": 1}).status_code == 409
    assert len(client.get(path + "/activity").json()) == 1


def test_conflict(client: TestClient) -> None:
    path = pending(client)
    response = client.post(path + "/withdraw", json={"version": 1})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "version_conflict"
    assert client.get(path).json()["status"] == "IN_REVIEW"
