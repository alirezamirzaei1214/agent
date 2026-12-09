"""Conversation and knowledge schemas."""
from pydantic import BaseModel, Field


class KnowledgeIn(BaseModel):
    question: str
    answer: str
    category: str | None = None
    keywords: str | None = None


class KnowledgeOut(KnowledgeIn):
    id: str
    is_active: bool = True


class HandoffOut(BaseModel):
    id: str
    reason: str
    summary: str | None = None
    status: str
    conversation_id: str


class HandoffDecisionIn(BaseModel):
    status: str = Field(..., pattern="^(in_progress|resolved)$")
    note: str | None = None
