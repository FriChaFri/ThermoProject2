from __future__ import annotations

import shutil
from pathlib import Path

from .schemas import ChunkRecord


class QdrantVectorStore:
    def __init__(self, qdrant_dir: Path, collection_name: str, qdrant_url: str | None = None) -> None:
        try:
            from qdrant_client import QdrantClient
            from qdrant_client.models import Distance, VectorParams
        except ImportError as exc:
            raise RuntimeError("qdrant-client is required to use the knowledge index") from exc
        self._models = __import__("qdrant_client.models", fromlist=["PointStruct", "PointIdsList"])
        self._distance = Distance
        self._vector_params = VectorParams
        self.qdrant_dir = qdrant_dir
        self.qdrant_url = qdrant_url
        self.collection_name = collection_name
        if qdrant_url:
            self.mode = "server"
            self.client = QdrantClient(url=qdrant_url)
        else:
            self.mode = "local"
            self.client = QdrantClient(path=str(qdrant_dir))

    def ensure_collection(self, vector_size: int) -> None:
        collections = self.client.get_collections().collections
        if any(collection.name == self.collection_name for collection in collections):
            return
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=self._vector_params(size=vector_size, distance=self._distance.COSINE),
        )

    def reset(self) -> None:
        if self.mode == "server":
            client_type = self.client.__class__
            self.client.close()
            self.client = client_type(url=self.qdrant_url)
            collections = self.client.get_collections().collections
            if any(collection.name == self.collection_name for collection in collections):
                self.client.delete_collection(self.collection_name)
            return
        self.client.close()
        if self.qdrant_dir.exists():
            shutil.rmtree(self.qdrant_dir)
        self.qdrant_dir.mkdir(parents=True, exist_ok=True)
        self.client = self.client.__class__(path=str(self.qdrant_dir))

    def upsert(self, chunks: list[ChunkRecord], vectors: list[list[float]]) -> None:
        if not chunks:
            return
        points = [
            self._models.PointStruct(
                id=chunk.chunk_id,
                vector=vector,
                payload=chunk.to_payload(),
            )
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]
        self.client.upsert(collection_name=self.collection_name, points=points, wait=True)

    def delete(self, chunk_ids: list[str]) -> None:
        if not chunk_ids:
            return
        selector = self._models.PointIdsList(points=chunk_ids)
        self.client.delete(collection_name=self.collection_name, points_selector=selector, wait=True)

    def search(self, query_vector: list[float], limit: int) -> list[tuple[str, float]]:
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit,
            with_payload=False,
        ).points
        return [(str(point.id), float(point.score)) for point in results]

    def close(self) -> None:
        self.client.close()
