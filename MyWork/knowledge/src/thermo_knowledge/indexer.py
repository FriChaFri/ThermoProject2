from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .chunking import chunk_document
from .config import Settings
from .embeddings import build_embedder
from .extractors import extract_document
from .schemas import SearchHit
from .stores import LexicalStore, ManifestStore
from .vector_store import QdrantVectorStore


@dataclass(slots=True)
class IndexStats:
    indexed_files: int
    skipped_files: int
    deleted_files: int
    chunk_count: int
    embedder: str


class KnowledgeIndex:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or Settings.from_repo_root()
        self.settings.ensure_runtime_dirs()
        self.lexical_store = LexicalStore(self.settings.lexical_db_path)
        self.vector_store = QdrantVectorStore(
            self.settings.qdrant_dir,
            self.settings.collection_name,
            qdrant_url=self.settings.qdrant_url,
        )
        self.manifest = ManifestStore(self.settings.manifest_path)

    def close(self) -> None:
        self.lexical_store.close()
        self.vector_store.close()

    def build(self, rebuild: bool = False, embedder_name: str = "nemotron") -> IndexStats:
        embedder = build_embedder(self.settings, embedder_name)
        if rebuild:
            self._reset_runtime()
        self.vector_store.ensure_collection(embedder.vector_size)

        manifest = self.manifest.load()
        files = manifest.setdefault("files", {})
        current_paths = set()
        indexed_files = 0
        skipped_files = 0

        for path in self.iter_source_files():
            rel_path = str(path.resolve().relative_to(self.settings.repo_root.resolve()))
            current_paths.add(rel_path)
            fingerprint = file_sha256(path)
            cached = files.get(rel_path)
            if cached and cached.get("sha256") == fingerprint:
                skipped_files += 1
                continue

            document = extract_document(path, self.settings.repo_root)
            cache_path = self._cache_path_for(rel_path)
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps(document.to_dict(), indent=2), encoding="utf-8")

            chunks = chunk_document(
                document=document,
                target_words=self.settings.target_chunk_words,
                overlap_words=self.settings.chunk_overlap_words,
                transcript_target_seconds=self.settings.transcript_target_seconds,
                transcript_min_seconds=self.settings.transcript_min_seconds,
            )
            if cached:
                self._delete_chunk_ids(cached.get("chunk_ids", []))
            vectors = embedder.embed_documents([chunk.text for chunk in chunks])
            self.lexical_store.upsert(chunks)
            self.vector_store.upsert(chunks, vectors)

            files[rel_path] = {
                "sha256": fingerprint,
                "chunk_ids": [chunk.chunk_id for chunk in chunks],
                "source_type": document.source_type,
                "title": document.title,
                "indexed_at": datetime.now(UTC).isoformat(),
                "cache_path": str(cache_path.relative_to(self.settings.runtime_dir)),
            }
            indexed_files += 1

        deleted_files = 0
        for rel_path in sorted(set(files) - current_paths):
            deleted = files.pop(rel_path)
            self._delete_chunk_ids(deleted.get("chunk_ids", []))
            cache_path = self.settings.runtime_dir / deleted.get("cache_path", "")
            if cache_path.exists():
                cache_path.unlink()
            deleted_files += 1

        self.manifest.save(manifest)
        return IndexStats(
            indexed_files=indexed_files,
            skipped_files=skipped_files,
            deleted_files=deleted_files,
            chunk_count=self.lexical_store.count_chunks(),
            embedder=embedder_name,
        )

    def search(
        self,
        query: str,
        top_k: int = 8,
        embedder_name: str = "nemotron",
        path_prefix: str | None = None,
    ) -> list[SearchHit]:
        embedder = build_embedder(self.settings, embedder_name)
        candidate_limit = max(top_k * self.settings.search_candidate_multiplier, top_k)
        dense_vector = embedder.embed_queries([query])[0]
        dense_hits = self.vector_store.search(dense_vector, candidate_limit)
        lexical_hits = self.lexical_store.search(query, candidate_limit, path_prefix=path_prefix)

        fused: dict[str, dict[str, float | int]] = {}
        for rank, (chunk_id, _) in enumerate(dense_hits, start=1):
            entry = fused.setdefault(chunk_id, {"score": 0.0})
            entry["score"] = float(entry["score"]) + 1.0 / (60 + rank)
            entry["dense_rank"] = rank
        for rank, (chunk_id, _) in enumerate(lexical_hits, start=1):
            entry = fused.setdefault(chunk_id, {"score": 0.0})
            entry["score"] = float(entry["score"]) + 1.0 / (60 + rank)
            entry["lexical_rank"] = rank

        ordered = sorted(
            fused.items(),
            key=lambda item: float(item[1]["score"]),
            reverse=True,
        )
        hits: list[SearchHit] = []
        for chunk_id, metadata in ordered:
            hit = self.lexical_store.get_chunk(chunk_id)
            if hit is None:
                continue
            if path_prefix and not hit.rel_path.startswith(path_prefix):
                continue
            hit.score = float(metadata["score"])
            hit.dense_rank = int(metadata["dense_rank"]) if "dense_rank" in metadata else None
            hit.lexical_rank = int(metadata["lexical_rank"]) if "lexical_rank" in metadata else None
            hits.append(hit)
            if len(hits) >= top_k:
                break
        return hits

    def get_chunk(self, chunk_id: str) -> SearchHit | None:
        return self.lexical_store.get_chunk(chunk_id)

    def get_neighbors(self, chunk_id: str, window: int = 1) -> list[SearchHit]:
        return self.lexical_store.get_neighbors(chunk_id, window)

    def iter_source_files(self) -> list[Path]:
        collected: list[Path] = []
        for root in self.settings.corpus_roots:
            for path in sorted(root.rglob("*")):
                if not path.is_file():
                    continue
                if self.settings.is_excluded(path):
                    continue
                if not self.settings.is_supported_file(path):
                    continue
                collected.append(path)
        return collected

    def _delete_chunk_ids(self, chunk_ids: list[str]) -> None:
        self.lexical_store.delete(chunk_ids)
        self.vector_store.delete(chunk_ids)

    def _cache_path_for(self, rel_path: str) -> Path:
        digest = hashlib.sha1(rel_path.encode("utf-8")).hexdigest()[:12]
        safe_name = rel_path.replace("/", "__").replace(" ", "_")
        return self.settings.extracted_dir / f"{digest}_{safe_name}.json"

    def _reset_runtime(self) -> None:
        self.lexical_store.reset()
        self.vector_store.reset()
        if self.settings.extracted_dir.exists():
            shutil.rmtree(self.settings.extracted_dir)
        self.settings.extracted_dir.mkdir(parents=True, exist_ok=True)
        if self.settings.manifest_path.exists():
            self.settings.manifest_path.unlink()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
