"""Інтеграційні тести ендпойнтів сервісу «Бюро знахідок»."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_by_title_is_case_insensitive_and_combines_with_status():
    storage.clear()
    client.post("/items", json={"title": "Синя парасолька", "status": "new"})
    client.post("/items", json={"title": "Чорна ПАРАСОЛЬКА", "status": "done"})
    client.post("/items", json={"title": "Ключі", "status": "new"})

    response = client.get("/items?q=парасолька&status=new")

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Синя парасолька"]


def test_search_with_empty_query_returns_all_items():
    storage.clear()
    client.post("/items", json={"title": "Навушники"})
    client.post("/items", json={"title": "Павербанк"})

    response = client.get("/items?q=")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_patch_item_updates_only_provided_fields():
    storage.clear()
    created = client.post(
        "/items",
        json={"title": "Рюкзак", "description": "Залишено в холі", "status": "new"},
    ).json()

    response = client.patch(f"/items/{created['id']}", json={"status": "done"})

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Рюкзак"
    assert data["description"] == "Залишено в холі"
    assert data["status"] == "done"


def test_patch_nonexistent_item_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404


def test_get_nonexistent_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
