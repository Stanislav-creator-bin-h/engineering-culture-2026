"""Перевірки ключа з оточення; тестові значення генеруються під час запуску."""

import secrets

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture
def configured_key(monkeypatch):
    key = secrets.token_urlsafe(32)
    monkeypatch.setenv("INTERNAL_API_KEY", key)
    return key


def test_summary_without_key_returns_401(configured_key):
    response = client.get("/summary")
    assert response.status_code == 401
    assert configured_key not in response.text


def test_summary_wrong_key_returns_401(configured_key):
    response = client.get("/summary", headers={"X-Internal-Key": secrets.token_urlsafe(32)})
    assert response.status_code == 401


def test_summary_without_config_returns_503(monkeypatch):
    monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    assert client.get("/summary").status_code == 503


def test_summary_empty_config_returns_503(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "   ")
    assert client.get("/summary").status_code == 503


def test_summary_lists_items(configured_key):
    storage.clear()
    created = client.post("/items", json={"title": "Тестова парасолька"}).json()
    response = client.get("/summary", headers={"X-Internal-Key": configured_key})
    assert response.status_code == 200
    assert response.text == f"Записів: 1\n#{created['id']} [new] Тестова парасолька\n"
    assert configured_key not in response.text


def test_summary_rotation_rejects_previous_key(monkeypatch, configured_key):
    next_key = secrets.token_urlsafe(32)
    monkeypatch.setenv("INTERNAL_API_KEY", next_key)
    assert client.get("/summary", headers={"X-Internal-Key": configured_key}).status_code == 401
    assert client.get("/summary", headers={"X-Internal-Key": next_key}).status_code == 200
