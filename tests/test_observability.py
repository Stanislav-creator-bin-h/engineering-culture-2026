import io
import json
import logging
from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.observability import JsonFormatter, logger, metrics, observe_request


@pytest.fixture
def observed():
    app = FastAPI()
    app.middleware("http")(observe_request)

    @app.get("/ok")
    def ok():
        return {"ok": True}

    @app.get("/crash")
    def crash():
        raise ZeroDivisionError("test")

    output = io.StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    metrics.reset()
    try:
        yield TestClient(app, raise_server_exceptions=False), output
    finally:
        logger.removeHandler(handler)
        metrics.reset()


def test_requests_have_distinct_ids_and_timestamp(observed):
    client, output = observed
    first = client.get("/ok")
    second = client.get("/missing")
    rows = [json.loads(line) for line in output.getvalue().splitlines()]
    assert len(rows) == 2
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]
    for response, row in zip((first, second), rows, strict=True):
        assert row["request_id"] == response.headers["X-Request-ID"]
        assert datetime.fromisoformat(row["ts"]).utcoffset().total_seconds() == 0
        assert row["event"] == "request"
        assert row["duration_ms"] >= 0
    assert rows[0]["level"] == "info"
    assert rows[1]["level"] == "warning"


def test_exception_is_counted_and_logged_once(observed):
    client, output = observed
    assert client.get("/crash").status_code == 500
    (row,) = [json.loads(line) for line in output.getvalue().splitlines()]
    assert row["status"] == 500
    assert row["level"] == "error"
    assert row["exception"] == "ZeroDivisionError"
    snapshot = metrics.snapshot()
    assert snapshot["requests_total"] == snapshot["errors_total"] == 1
    assert snapshot["status_codes"] == {"500": 1}


def test_client_errors_do_not_consume_availability_budget(observed):
    client, _ = observed
    client.get("/ok")
    client.get("/missing")
    snapshot = metrics.snapshot()
    assert snapshot["requests_total"] == 2
    assert snapshot["errors_total"] == 0
    assert snapshot["status_codes"] == {"200": 1, "404": 1}
