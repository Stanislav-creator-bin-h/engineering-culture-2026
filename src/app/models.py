"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    status: ItemStatus = ItemStatus.new


class ItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    status: ItemStatus | None = None

    @field_validator("title", "description", "status", mode="before")
    @classmethod
    def reject_explicit_null(cls, value: object) -> object:
        """Пропущене поле зберігається, явний null є помилкою запиту."""
        if value is None:
            raise ValueError("Поле не може бути null; пропустіть його, щоб зберегти значення")
        return value


class Item(ItemCreate):
    id: int
    created_at: datetime
