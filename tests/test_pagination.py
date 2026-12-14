"""Перевірка сторінок списку та їх поєднання з фільтрами через HTTP API."""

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


def create_items(count: int) -> None:
    for number in range(count):
        response = client.post("/items", json={"title": f"Знахідка {number + 1}"})
        assert response.status_code == 201


def test_default_page_returns_twenty_items_and_total_count():
    create_items(25)

    response = client.get("/items")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == list(range(1, 21))
    assert response.headers["X-Total-Count"] == "25"


@pytest.mark.parametrize(
    ("limit", "offset", "expected_ids"),
    [(2, 0, [1, 2]), (2, 2, [3, 4]), (2, 4, [5]), (2, 5, []), (2, 50, [])],
)
def test_requested_page_returns_expected_items(limit, offset, expected_ids):
    create_items(5)

    response = client.get("/items", params={"limit": limit, "offset": offset})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == expected_ids
    assert response.headers["X-Total-Count"] == "5"


@pytest.mark.parametrize("requested_limit", [100, 101, 500])
def test_page_size_is_capped_at_one_hundred(requested_limit):
    create_items(101)

    response = client.get("/items", params={"limit": requested_limit})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == list(range(1, 101))
    assert response.headers["X-Total-Count"] == "101"


def test_zero_limit_returns_empty_page_with_total_count():
    create_items(3)

    response = client.get("/items", params={"limit": 0})

    assert response.status_code == 200
    assert response.json() == []
    assert response.headers["X-Total-Count"] == "3"


@pytest.mark.parametrize(
    "params", [{"limit": -1}, {"offset": -1}, {"limit": "abc"}, {"offset": "abc"}]
)
def test_invalid_pagination_parameters_return_422(params):
    response = client.get("/items", params=params)

    assert response.status_code == 422


def test_empty_storage_returns_empty_page_and_zero_total():
    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == []
    assert response.headers["X-Total-Count"] == "0"


def test_pagination_follows_search_status_filter_and_descending_sort():
    payloads = [
        {"title": "Парасолька нова", "status": "new"},
        {"title": "Ключі", "status": "done"},
        {"title": "Парасолька синя", "status": "done"},
        {"title": "ПАРАСОЛЬКА чорна", "status": "done"},
        {"title": "Парасолька зелена", "status": "done"},
    ]
    for payload in payloads:
        assert client.post("/items", json=payload).status_code == 201

    response = client.get(
        "/items",
        params={
            "q": "парасолька",
            "status": "done",
            "sort": "-created_at",
            "limit": 1,
            "offset": 1,
        },
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [4]
    assert response.headers["X-Total-Count"] == "3"
