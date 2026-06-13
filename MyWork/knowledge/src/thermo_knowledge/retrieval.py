from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Literal

from .config import Settings
from .corpus import (
    ChunkProfile,
    TextChunk,
    build_manifest,
    build_text_chunks,
    discover_image_sources,
    discover_video_sources,
    hash_file,
)
from .embeddings import GeminiEmbedder, OllamaEmbedder, OpenAIEmbedder
from .index_store import IndexRecord, LocalIndex, SearchHit
from .media import segment_video
from .powerpoint import render_slide_images

ProviderName = Literal["openai", "gemini", "qwen3-current", "qwen3-large", "qwen3-full", "qwen3-all", "all"]

QWEN3_PROFILES: dict[str, ChunkProfile] = {
    "qwen3-current": "current",
    "qwen3-large": "large",
    "qwen3-full": "full",
}

QWEN3_COLLECTIONS = {
    "qwen3-current": "qwen3_current_text",
    "qwen3-large": "qwen3_large_text",
    "qwen3-full": "qwen3_full_text",
}


@dataclass
class SyncSummary:
    provider: str
    text_records: int
    image_records: int
    video_records: int


def sync_provider(settings: Settings, provider: ProviderName) -> dict:
    if provider == "all":
        return {
            "providers": [
                sync_provider(settings, "openai"),
                sync_provider(settings, "gemini"),
            ]
        }
    if provider == "qwen3-all":
        return {
            "providers": [
                sync_provider(settings, "qwen3-current"),
                sync_provider(settings, "qwen3-large"),
                sync_provider(settings, "qwen3-full"),
            ]
        }
    manifest = build_manifest(settings)
    index = LocalIndex(settings)
    index.reset_provider(provider)
    if provider == "openai":
        summary = _sync_openai(settings, index, manifest)
    elif provider == "gemini":
        summary = _sync_gemini(settings, index, manifest)
    elif provider in QWEN3_PROFILES:
        summary = _sync_qwen3(settings, index, manifest, provider)
    else:
        raise ValueError(f"Unsupported provider: {provider}")
    return {
        "provider": summary.provider,
        "text_records": summary.text_records,
        "image_records": summary.image_records,
        "video_records": summary.video_records,
        "index_dir": str(settings.index_dir),
    }


def _batched(items: list, batch_size: int) -> Iterable[list]:
    for start in range(0, len(items), batch_size):
        yield items[start:start + batch_size]


def _record_path_id(path: str) -> str:
    return hashlib.sha256(path.encode("utf-8")).hexdigest()[:12]


def _sync_openai(settings: Settings, index: LocalIndex, manifest: list) -> SyncSummary:
    embedder = OpenAIEmbedder(settings)
    text_chunks = build_text_chunks(settings, manifest)
    total = 0
    for batch in _batched(text_chunks, 32):
        embeddings = embedder.embed_texts([item.text for item in batch])
        records = [
            IndexRecord(
                record_id=f"openai:text:{item.sha256}:{item.chunk_index:04d}",
                document=item.text,
                embedding=embedding,
                metadata={
                    "provider": "openai",
                    "modality": "text",
                    "source_path": item.relative_path,
                    "source_type": item.source_type,
                    "title": item.title,
                    "chunk_index": item.chunk_index,
                    "sha256": item.sha256,
                },
            )
            for item, embedding in zip(batch, embeddings, strict=True)
        ]
        total += index.upsert_records("openai_text", records)
    return SyncSummary(provider="openai", text_records=total, image_records=0, video_records=0)


def _sync_gemini(settings: Settings, index: LocalIndex, manifest: list) -> SyncSummary:
    embedder = GeminiEmbedder(settings)
    text_total = _sync_gemini_text(settings, index, embedder, manifest)
    image_total = _sync_gemini_images(settings, index, embedder, manifest)
    video_total = _sync_gemini_videos(settings, index, embedder)
    return SyncSummary(
        provider="gemini",
        text_records=text_total,
        image_records=image_total,
        video_records=video_total,
    )


def _sync_qwen3(settings: Settings, index: LocalIndex, manifest: list, provider: str) -> SyncSummary:
    embedder = OllamaEmbedder(settings)
    text_chunks = build_text_chunks(settings, manifest, profile=QWEN3_PROFILES[provider])
    collection = QWEN3_COLLECTIONS[provider]
    total = 0
    for batch in _batched(text_chunks, 32):
        embeddings = embedder.embed_texts([item.text for item in batch])
        records = [
            IndexRecord(
                record_id=f"{provider}:text:{item.sha256}:{_record_path_id(item.relative_path)}:{item.chunk_index:04d}",
                document=item.text,
                embedding=embedding,
                metadata={
                    "provider": provider,
                    "modality": "text",
                    "chunk_profile": QWEN3_PROFILES[provider],
                    "source_path": item.relative_path,
                    "source_type": item.source_type,
                    "title": item.title,
                    "chunk_index": item.chunk_index,
                    "sha256": item.sha256,
                },
            )
            for item, embedding in zip(batch, embeddings, strict=True)
        ]
        total += index.upsert_records(collection, records)
    return SyncSummary(provider=provider, text_records=total, image_records=0, video_records=0)


def _sync_gemini_text(settings: Settings, index: LocalIndex, embedder: GeminiEmbedder, manifest: list) -> int:
    text_chunks = build_text_chunks(settings, manifest)
    total = 0
    for batch in _batched(text_chunks, 16):
        embeddings = embedder.embed_documents(
            [item.text for item in batch],
            [item.title for item in batch],
        )
        records = [
            IndexRecord(
                record_id=f"gemini:text:{item.sha256}:{item.chunk_index:04d}",
                document=item.text,
                embedding=embedding,
                metadata={
                    "provider": "gemini",
                    "modality": "text",
                    "source_path": item.relative_path,
                    "source_type": item.source_type,
                    "title": item.title,
                    "chunk_index": item.chunk_index,
                    "sha256": item.sha256,
                },
            )
            for item, embedding in zip(batch, embeddings, strict=True)
        ]
        total += index.upsert_records("gemini_text", records)
    return total


def _sync_gemini_images(settings: Settings, index: LocalIndex, embedder: GeminiEmbedder, manifest: list) -> int:
    records: list[IndexRecord] = []
    for path in discover_image_sources(settings):
        file_hash = hash_file(path)
        records.append(
            IndexRecord(
                record_id=f"gemini:image:{file_hash}",
                document=f"Image file {path.name} from {path.relative_to(settings.repo_root)}",
                embedding=embedder.embed_image(path),
                metadata={
                    "provider": "gemini",
                    "modality": "image",
                    "source_path": str(path.relative_to(settings.repo_root)),
                    "title": path.stem,
                    "sha256": file_hash,
                },
            )
        )
    for item in manifest:
        if item.source_type != "pptx":
            continue
        slide_paths = render_slide_images(settings, Path(item.source_path))
        for slide_index, slide_path in enumerate(slide_paths, start=1):
            records.append(
                IndexRecord(
                    record_id=f"gemini:slide:{item.sha256}:{slide_index:04d}",
                    document=f"Slide {slide_index} from {item.relative_path}",
                    embedding=embedder.embed_image(slide_path),
                    metadata={
                        "provider": "gemini",
                        "modality": "image",
                        "source_path": item.relative_path,
                        "source_type": item.source_type,
                        "title": item.title,
                        "slide_number": slide_index,
                        "sha256": item.sha256,
                    },
                )
            )
    return index.upsert_records("gemini_image", records)


def _sync_gemini_videos(settings: Settings, index: LocalIndex, embedder: GeminiEmbedder) -> int:
    records: list[IndexRecord] = []
    for path in discover_video_sources(settings):
        source_hash = hash_file(path)
        for segment in segment_video(settings, path):
            records.append(
                IndexRecord(
                    record_id=f"gemini:video:{source_hash}:{segment.segment_index:04d}",
                    document=(
                        f"Video segment {segment.start_seconds:.0f}-{segment.end_seconds:.0f}s "
                        f"from {path.relative_to(settings.repo_root)}"
                    ),
                    embedding=embedder.embed_video(segment.clip_path),
                    metadata={
                        "provider": "gemini",
                        "modality": "video",
                        "source_path": str(path.relative_to(settings.repo_root)),
                        "title": path.stem,
                        "segment_index": segment.segment_index,
                        "start_seconds": segment.start_seconds,
                        "end_seconds": segment.end_seconds,
                        "sha256": source_hash,
                    },
                )
            )
    return index.upsert_records("gemini_video", records)


def search(settings: Settings, query: str, provider: ProviderName = "openai", limit: int = 5, compare: bool = False) -> dict:
    if provider == "all" or compare:
        return {
            "query": query,
            "openai_results": _search_provider(settings, "openai", query, limit),
            "gemini_results": _search_provider(settings, "gemini", query, limit),
            "qwen3_current_results": _search_provider(settings, "qwen3-current", query, limit),
            "qwen3_large_results": _search_provider(settings, "qwen3-large", query, limit),
            "qwen3_full_results": _search_provider(settings, "qwen3-full", query, limit),
        }
    if provider == "qwen3-all":
        return {
            "query": query,
            "qwen3_current_results": _search_provider(settings, "qwen3-current", query, limit),
            "qwen3_large_results": _search_provider(settings, "qwen3-large", query, limit),
            "qwen3_full_results": _search_provider(settings, "qwen3-full", query, limit),
        }
    return {
        "query": query,
        "provider": provider,
        "results": _search_provider(settings, provider, query, limit),
    }


def _search_provider(
    settings: Settings,
    provider: Literal["openai", "gemini", "qwen3-current", "qwen3-large", "qwen3-full"],
    query: str,
    limit: int,
) -> list[dict]:
    index = LocalIndex(settings)
    if provider == "openai":
        embedder = OpenAIEmbedder(settings)
        hits = index.query_collection("openai_text", embedder.embed_query(query), limit)
        return _serialize_hits(hits[:limit])
    if provider in QWEN3_PROFILES:
        embedder = OllamaEmbedder(settings)
        hits = index.query_collection(QWEN3_COLLECTIONS[provider], embedder.embed_query(query), limit)
        return _serialize_hits(hits[:limit])
    embedder = GeminiEmbedder(settings)
    query_embedding = embedder.embed_query(query)
    hits: list[SearchHit] = []
    for collection in ("gemini_text", "gemini_image", "gemini_video"):
        hits.extend(index.query_collection(collection, query_embedding, limit))
    hits.sort(key=lambda item: item.distance)
    return _serialize_hits(hits[:limit])


def _serialize_hits(hits: list[SearchHit]) -> list[dict]:
    serialized: list[dict] = []
    for rank, hit in enumerate(hits, start=1):
        metadata = dict(hit.metadata)
        serialized.append(
            {
                "rank": rank,
                "collection": hit.collection,
                "distance": hit.distance,
                "score": round(1 - (hit.distance / 2), 6),
                "source_path": metadata.get("source_path"),
                "title": metadata.get("title"),
                "modality": metadata.get("modality"),
                "chunk_index": metadata.get("chunk_index"),
                "slide_number": metadata.get("slide_number"),
                "segment_index": metadata.get("segment_index"),
                "start_seconds": metadata.get("start_seconds"),
                "end_seconds": metadata.get("end_seconds"),
                "preview": hit.document[:400],
            }
        )
    return serialized
