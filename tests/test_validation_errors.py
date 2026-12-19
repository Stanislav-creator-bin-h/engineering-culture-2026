import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.mark.parametrize(
    "payload,field",
    [
        ({"title": ""}, "title"),
        ({"description": "опис"}, "title"),
        ({"title": "Річ", "status": "invalid"}, "status"),
    ],
)
def test_validation_errors_explain_field_and_reason(payload, field):
    response = client.post("/items", json=payload)
    assert response.status_code == 422
    body = response.json()
    assert isinstance(body["errors"], list)
    assert any(error["field"] == field for error in body["errors"])
    assert all(isinstance(error["reason"], str) and error["reason"] for error in body["errors"])
    assert all(set(error) == {"field", "reason"} for error in body["errors"])
    assert "request_id" not in body
    assert response.headers["X-Request-ID"]
    assert all("input" not in entry and "ctx" not in entry for entry in body["detail"])


def test_query_validation_uses_same_shape():
    response = client.get("/items", params={"limit": -1})
    assert response.status_code == 422
    assert response.json()["errors"][0]["field"] == "query.limit"


def test_invalid_sort_is_explained():
    response = client.get("/items", params={"sort": "password"})
    assert response.status_code == 422
    assert set(response.json()["errors"][0]) == {"field", "reason"}
