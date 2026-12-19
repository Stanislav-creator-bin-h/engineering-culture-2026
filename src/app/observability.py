"""Structured request logs and bounded in-process metrics for one worker."""

import json
import logging
import math
import threading
from collections import Counter, deque
from contextvars import ContextVar
from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from fastapi import Request

request_id_context = ContextVar("request_id", default="")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        data = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
            "request_id": request_id_context.get(),
        }
        data.update(getattr(record, "fields", {}))
        return json.dumps(data, ensure_ascii=False)


logger = logging.getLogger("lost_found.events")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
logger.propagate = False


def event(name, **fields):
    logger.info(name, extra={"event": name, "fields": fields})


class Metrics:
    def __init__(self):
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        with self.lock:
            self.requests_total = 0
            self.errors_total = 0
            self.status_codes = Counter()
            self.durations = deque(maxlen=10000)

    def record(self, status, duration):
        with self.lock:
            self.requests_total += 1
            self.errors_total += int(status >= 500)
            self.status_codes[str(status)] += 1
            self.durations.append(duration)

    def snapshot(self):
        with self.lock:
            ordered = sorted(self.durations)
            p95 = ordered[max(0, math.ceil(len(ordered) * 0.95) - 1)] if ordered else 0
            return {
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "status_codes": dict(self.status_codes),
                "duration_ms_p95": round(p95, 3),
                "duration_samples": len(ordered),
            }


metrics = Metrics()


async def observe_request(request: Request, call_next):
    request_id = uuid4().hex
    request.state.request_id = request_id
    token = request_id_context.set(request_id)
    started = perf_counter()
    status = 500
    exception_name = None
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as exc:
        exception_name = type(exc).__name__
        raise
    finally:
        duration = (perf_counter() - started) * 1000
        metrics.record(status, duration)
        fields = {
            "method": request.method,
            "path": request.url.path,
            "status": status,
            "duration_ms": round(duration, 3),
        }
        if exception_name:
            fields["exception"] = exception_name
        level = (
            logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
        )
        logger.log(level, "request", extra={"event": "request", "fields": fields})
        request_id_context.reset(token)
