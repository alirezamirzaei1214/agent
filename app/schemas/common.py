"""Shared schemas: pagination, errors, date filters."""
from datetime import datetime

from pydantic import BaseModel, Field


class PageParams(BaseModel):
    page: int = Field(1, ge=1)
    size: int = Field(20, ge=1, le=100)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class PageOut(BaseModel):
    total: int
    page: int
    size: int
    items: list


class DateRange(BaseModel):
    from_date: datetime | None = None
    to_date: datetime | None = None


class ErrorOut(BaseModel):
    code: str
    message: str
    detail: dict | None = None


class Ok(BaseModel):
    ok: bool = True
