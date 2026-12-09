"""Text embeddings. Uses a hash-based fallback when no API key is set —
deterministic, free, good enough for keyword-level similarity."""
import hashlib
import math
import os

import requests


class BaseEmbedder:
    def embed(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class OpenAIEmbedder(BaseEmbedder):
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

    def embed(self, texts):
        r = requests.post(f"{self.base_url}/embeddings",
                          headers={"Authorization": f"Bearer {self.api_key}"},
                          json={"model": self.model, "input": texts}, timeout=30)
        r.raise_for_status()
        return [d["embedding"] for d in r.json()["data"]]


class HashEmbedder(BaseEmbedder):
    """Bag-of-words hashed into a fixed vector; cosine similarity works as expected."""

    def __init__(self, dim: int = 256):
        self.dim = dim

    def _vec(self, text: str) -> list[float]:
        v = [0.0] * self.dim
        for w in (text or "").lower().split():
            h = int(hashlib.md5(w.encode()).hexdigest(), 16)
            v[h % self.dim] += 1.0
        norm = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / norm for x in v]

    def embed(self, texts):
        return [self._vec(t) for t in texts]


def get_embedder() -> BaseEmbedder:
    if os.getenv("OPENAI_API_KEY"):
        try:
            return OpenAIEmbedder()
        except Exception:
            pass
    return HashEmbedder()
