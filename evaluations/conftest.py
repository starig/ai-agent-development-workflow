from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from messagekit.main import app


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    with TestClient(app) as session:
        yield session
