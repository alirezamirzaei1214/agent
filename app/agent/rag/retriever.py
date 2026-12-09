"""Finds the most relevant knowledge for a question (cosine similarity)."""
import math

from app.agent.rag.ingest import get_index


def _cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def retrieve(db, clinic_id: str, question: str, top_k: int = 3) -> list[dict]:
    idx = get_index()
    if not idx.entries:
        idx.rebuild_from_db(db, clinic_id)
    if not idx.vectors:
        return []
    q = idx.embedder.embed([question])[0]
    scored = [(_cosine(q, v), e) for v, e in zip(idx.vectors, idx.entries)]
    scored.sort(key=lambda x: -x[0])
    return [e for score, e in scored[:top_k] if score > 0.05]
