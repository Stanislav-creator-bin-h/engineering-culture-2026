"""Видалення запису через HTTP API та поведінка для відсутнього id."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def empty_storage():
    storage.clear()
    yield
    storage.clear()


def create_item(title: str) -> dict:
    response = client.post("/items", json={"title": title})
    assert response.status_code == 201
    return response.json()


def test_delete_removes_only_requested_item_and_returns_empty_204():
    removed = create_item("Помилковий запис")
    remaining = create_item("Синя парасолька")

    response = client.delete(f"/items/{removed['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/items/{removed['id']}").status_code == 404
    assert client.get(f"/items/{remaining['id']}").json() == remaining
    page = client.get("/items")
    assert page.status_code == 200
    assert page.json() == [remaining]
    assert page.headers["X-Total-Count"] == "1"


def test_repeated_delete_returns_404():
    created = create_item("Дублікат знахідки")
    assert client.delete(f"/items/{created['id']}").status_code == 204

    response = client.delete(f"/items/{created['id']}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Запис не знайдено"}
    page = client.get("/items")
    assert page.json() == []
    assert page.headers["X-Total-Count"] == "0"


def test_deleting_unknown_id_returns_404_and_preserves_existing_items():
    existing = create_item("Ключі")

    response = client.delete("/items/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Запис не знайдено"}
    page = client.get("/items")
    assert page.json() == [existing]
    assert page.headers["X-Total-Count"] == "1"
