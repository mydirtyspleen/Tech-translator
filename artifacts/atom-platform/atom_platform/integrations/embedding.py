"""
ATOM_PLATFORM AI-ready embedding backend.

Architecture is designed for clean future insertion of real embedding models
(OpenAI, Sentence-Transformers, Cohere, etc.) without structural changes.

Current implementation: mock/stub backend that returns deterministic
pseudo-vectors based on text hashing. This is architecturally correct;
replace MockEmbeddingBackend with a real implementation when ready.

Usage:
    from atom_platform.integrations.embedding import get_embedding_backend
    backend = get_embedding_backend()
    vec = backend.embed_text("class MyService(BaseService): ...")
"""

from __future__ import annotations

import hashlib
import logging
import math
from typing import Optional

from atom_platform.core.contracts.interfaces import IEmbeddingBackend

logger = logging.getLogger("atom.integrations.embedding")

_EMBEDDING_DIM = 384


class MockEmbeddingBackend(IEmbeddingBackend):
    """
    Mock embedding backend that produces deterministic pseudo-vectors.

    Replace this class with a real implementation (e.g., SentenceTransformerBackend)
    without changing any call sites. All callers use the IEmbeddingBackend interface.
    """

    def embed_text(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode()).digest()
        vec: list[float] = []
        for i in range(_EMBEDDING_DIM):
            byte = digest[i % len(digest)]
            angle = (byte / 255.0) * 2 * math.pi * (i + 1)
            vec.append(math.sin(angle))
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_text(t) for t in texts]

    def similarity(self, vec_a: list[float], vec_b: list[float]) -> float:
        if len(vec_a) != len(vec_b):
            raise ValueError("Vectors must have the same dimension.")
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a)) or 1e-9
        norm_b = math.sqrt(sum(b * b for b in vec_b)) or 1e-9
        return dot / (norm_a * norm_b)


class SemanticSearchIndex:
    """
    In-memory semantic search index built on top of IEmbeddingBackend.

    Supports:
    - Indexing nodes by text representation
    - k-nearest-neighbor retrieval by cosine similarity
    - Duplicate detection by similarity threshold
    """

    def __init__(self, backend: Optional[IEmbeddingBackend] = None) -> None:
        self._backend = backend or MockEmbeddingBackend()
        self._index: dict[str, list[float]] = {}
        self._texts: dict[str, str] = {}

    def index(self, node_id: str, text: str) -> None:
        vec = self._backend.embed_text(text)
        self._index[node_id] = vec
        self._texts[node_id] = text

    def index_all(self, texts: dict[str, str]) -> None:
        node_ids = list(texts.keys())
        text_list = [texts[nid] for nid in node_ids]
        vecs = self._backend.embed_batch(text_list)
        for nid, vec in zip(node_ids, vecs):
            self._index[nid] = vec
            self._texts[nid] = texts[nid]
        logger.info("SemanticSearchIndex: indexed %d nodes", len(node_ids))

    def search(self, query: str, top_k: int = 10) -> list[tuple[str, float]]:
        if not self._index:
            return []
        query_vec = self._backend.embed_text(query)
        scores: list[tuple[str, float]] = []
        for node_id, vec in self._index.items():
            sim = self._backend.similarity(query_vec, vec)
            scores.append((node_id, sim))
        scores.sort(key=lambda x: -x[1])
        return scores[:top_k]

    def find_duplicates(self, threshold: float = 0.95) -> list[tuple[str, str, float]]:
        node_ids = list(self._index.keys())
        duplicates: list[tuple[str, str, float]] = []
        for i in range(len(node_ids)):
            for j in range(i + 1, len(node_ids)):
                a, b = node_ids[i], node_ids[j]
                sim = self._backend.similarity(self._index[a], self._index[b])
                if sim >= threshold:
                    duplicates.append((a, b, round(sim, 4)))
        return duplicates

    def node_count(self) -> int:
        return len(self._index)


_backend_instance: Optional[IEmbeddingBackend] = None


def get_embedding_backend() -> IEmbeddingBackend:
    """Return the active embedding backend (singleton)."""
    global _backend_instance
    if _backend_instance is None:
        _backend_instance = MockEmbeddingBackend()
        logger.info(
            "Using MockEmbeddingBackend. Replace with a real backend via set_embedding_backend()."
        )
    return _backend_instance


def set_embedding_backend(backend: IEmbeddingBackend) -> None:
    """Swap the active embedding backend (e.g., for production or testing)."""
    global _backend_instance
    _backend_instance = backend
    logger.info("Embedding backend set to: %s", type(backend).__name__)
