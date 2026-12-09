"""Store clinic knowledge as vectors (in-memory per process; Postgres/pgvector later)."""
from app.agent.rag.embedder import get_embedder
from app.services import knowledge_service


class KnowledgeIndex:
    def __init__(self):
        self.vectors: list[list[float]] = []
        self.entries: list[dict] = []
        self.embedder = get_embedder()

    def rebuild_from_db(self, db, clinic_id: str) -> int:
        entries = knowledge_service.list_entries(db, clinic_id, active_only=True)
        texts = [f"{e.question} {e.keywords or ''}" for e in entries]
        self.vectors = self.embedder.embed(texts) if texts else []
        self.entries = [{"id": e.id, "question": e.question, "answer": e.answer}
                        for e in entries]
        return len(self.entries)

    def add(self, question: str, answer: str, entry_id: str) -> None:
        self.entries.append({"id": entry_id, "question": question, "answer": answer})
        self.vectors += self.embedder.embed([f"{question}"])

    def size(self) -> int:
        return len(self.entries)


# one index per process; rebuilt per clinic on demand
_index = KnowledgeIndex()


def get_index() -> KnowledgeIndex:
    return _index
