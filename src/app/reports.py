"""CSV reports: one formatter, explicit file boundary, no user-controlled path."""

import csv
import io
import re
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")
FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = Path("exports")


def build_csv(items: list[Item]) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow([str(item.id), item.title, item.status.value, item.created_at.isoformat()])
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,99}\.csv", filename) or ".." in filename:
        raise HTTPException(422, "Вкажіть просте ім'я CSV без каталогів")
    base = Path(EXPORT_DIR).resolve()
    target = base / filename
    # Reject existing symlinks as well as textual traversal before any write.
    if target.is_symlink() or target.resolve().parent != base:
        raise HTTPException(422, "Неприпустимий шлях експорту")
    content = build_csv(storage.list_all())
    base.mkdir(parents=True, exist_ok=True)
    # O_NOFOLLOW prevents replacing the final filename with a symlink between checks.
    import os

    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(target, flags, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
    except OSError as exc:
        raise HTTPException(503, "Не вдалося зберегти експорт") from exc
    return Response(
        content,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
