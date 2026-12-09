"""Verified Q&A — the only source the agent may answer questions from."""
from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class KnowledgeEntry(BaseModel, ClinicMixin):
    __tablename__ = "knowledge_entries"

    question: Mapped[str] = mapped_column(String(300))
    answer: Mapped[str] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(80))  # pricing/hours/policies/aftercare...
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    verified_by: Mapped[str | None] = mapped_column(String(64))  # username of the verifier
    keywords: Mapped[str | None] = mapped_column(String(500))  # keywords for search
