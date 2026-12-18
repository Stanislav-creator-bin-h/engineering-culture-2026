"""A06:2025: надмірний опис не має потрапляти до сховища в пам'яті."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.mark.parametrize("method", ["POST", "PATCH"])
@pytest.mark.parametrize("size", [2000, 2001])
def test_description_size_limit(method, size):
    storage.clear()
    created = client.post("/items", json={"title": "Тестова знахідка"}).json()
    payload = {"description": "x" * size}
    if method == "POST":
        payload["title"] = "Інша тестова знахідка"
        response = client.post("/items", json=payload)
    else:
        response = client.patch(f"/items/{created['id']}", json=payload)

    if size == 2000:
        assert response.status_code == (201 if method == "POST" else 200)
        assert len(response.json()["description"]) == 2000
    else:
        assert response.status_code == 422
        assert any(error["loc"] == ["body", "description"] for error in response.json()["detail"])
        assert client.get("/items").json() == [created]
