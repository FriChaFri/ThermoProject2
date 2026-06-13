from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import chromadb

from .config import Settings

COLLECTIONS = {
    "openai": ["openai_current_text"],
    "openai-current": ["openai_current_text"],
    "openai-large": ["openai_large_text"],
    "openai-full": ["openai_full_text"],
    "gemini": ["gemini_text", "gemini_image", "gemini_video"],
    "qwen3-current": ["qwen3_current_text"],
    "qwen3-large": ["qwen3_large_text"],
    "qwen3-full": ["qwen3_full_text"],
}


@dataclass
class IndexRecord:
    record_id: str
    document: str
    embedding: list[float]
    metadata: dict[str, Any]


@dataclass
class SearchHit:
    record_id: str
    document: str
    metadata: dict[str, Any]
    distance: float
    collection: str


class LocalIndex:
    def __init__(self, settings: Settings) -> None:
        settings.index_dir.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(settings.index_dir))

    def reset_provider(self, provider: str) -> None:
        for name in COLLECTIONS[provider]:
            try:
                self._client.delete_collection(name)
            except Exception:
                pass
            self.get_collection(name)

    def get_collection(self, name: str):
        return self._client.get_or_create_collection(
            name=name,
            metadata={"hnsw:space": "cosine"},
        )

    def upsert_records(self, collection_name: str, records: list[IndexRecord], batch_size: int = 32) -> int:
        if not records:
            return 0
        collection = self.get_collection(collection_name)
        for start in range(0, len(records), batch_size):
            batch = records[start:start + batch_size]
            collection.upsert(
                ids=[item.record_id for item in batch],
                embeddings=[item.embedding for item in batch],
                documents=[item.document for item in batch],
                metadatas=[item.metadata for item in batch],
            )
        return len(records)

    def query_collection(self, collection_name: str, query_embedding: list[float], limit: int) -> list[SearchHit]:
        collection = self.get_collection(collection_name)
        payload = collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            include=["documents", "metadatas", "distances"],
        )
        ids = payload.get("ids", [[]])[0]
        documents = payload.get("documents", [[]])[0]
        metadatas = payload.get("metadatas", [[]])[0]
        distances = payload.get("distances", [[]])[0]
        hits: list[SearchHit] = []
        for record_id, document, metadata, distance in zip(ids, documents, metadatas, distances, strict=True):
            hits.append(
                SearchHit(
                    record_id=record_id,
                    document=document or "",
                    metadata=metadata or {},
                    distance=float(distance),
                    collection=collection_name,
                )
            )
        return hits
