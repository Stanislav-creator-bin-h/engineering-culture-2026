import csv
import io

import pytest
from fastapi.testclient import TestClient

from app import reports
from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_export(tmp_path, monkeypatch):
    storage.clear()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(reports, "EXPORT_DIR", tmp_path / "exports")


def test_summary_counts_statuses():
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий", "status": "done"})
    assert client.get("/reports/summary").json() == {"new": 1, "done": 1}


def test_export_contains_every_item():
    title = 'Ключі, "сині"'
    created = client.post("/items", json={"title": title}).json()
    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert len(rows) == 1
    assert rows[0]["id"] == str(created["id"])
    assert rows[0]["title"] == title
    assert rows[0]["status"] == "new"
    assert (reports.EXPORT_DIR / "items.csv").read_bytes().decode("utf-8") == response.text


@pytest.mark.parametrize(
    "filename",
    [
        "../outside.csv",
        "..\\outside.csv",
        "/tmp/outside.csv",
        "C:\\outside.csv",
        "",
        "../.env",
        "ok.csv/../bad.csv",
    ],
)
def test_export_rejects_unsafe_filename(filename, tmp_path):
    client.post("/items", json={"title": "Запис"})
    response = client.get("/reports/export.csv", params={"filename": filename})
    assert response.status_code == 422
    assert not list(tmp_path.glob("*.csv"))


def test_empty_export_has_exact_header():
    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert list(csv.reader(io.StringIO(response.text))) == [list(reports.FIELDS)]
