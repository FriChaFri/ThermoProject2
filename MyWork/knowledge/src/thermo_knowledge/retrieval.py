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
    chunk_text,
    discover_image_sources,
    discover_video_sources,
    hash_file,
)
from .embeddings import GeminiEmbedder, OllamaEmbedder, OpenAIEmbedder
from .index_store import IndexRecord, LocalIndex, SearchHit
from .media import segment_video
from .powerpoint import render_slide_images

ProviderName = Literal[
    "openai",
    "openai-current",
    "openai-large",
    "openai-full",
    "openai-all",
    "gemini",
    "qwen3-current",
    "qwen3-large",
    "qwen3-full",
    "qwen3-all",
    "all",
]

OpenAIProviderName = Literal["openai", "openai-current", "openai-large", "openai-full"]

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

OPENAI_PROFILES: dict[str, ChunkProfile] = {
    "openai-current": "current",
    "openai-large": "large",
    "openai-full": "full",
}

OPENAI_COLLECTIONS = {
    "openai-current": "openai_current_text",
    "openai-large": "openai_large_text",
    "openai-full": "openai_full_text",
}

OPENAI_FULL_SAFE_CHARS = 12000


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
    if provider == "openai-all":
        return {
            "providers": [
                sync_provider(settings, "openai-current"),
                sync_provider(settings, "openai-large"),
                sync_provider(settings, "openai-full"),
            ]
        }
    manifest = build_manifest(settings)
    index = LocalIndex(settings)
    index.reset_provider(provider)
    if provider in ("openai", *OPENAI_PROFILES):
        summary = _sync_openai(settings, index, manifest, provider)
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


def _normalize_openai_provider(provider: OpenAIProviderName) -> Literal["openai-current", "openai-large", "openai-full"]:
    return "openai-current" if provider == "openai" else provider


def _sync_openai(settings: Settings, index: LocalIndex, manifest: list, provider: OpenAIProviderName) -> SyncSummary:
    provider_name = _normalize_openai_provider(provider)
    embedder = OpenAIEmbedder(settings)
    text_chunks = _build_openai_text_chunks(settings, manifest, provider_name)
    collection = OPENAI_COLLECTIONS[provider_name]
    total = 0
    for batch in _batched(text_chunks, 32):
        embeddings = embedder.embed_texts([item.text for item, _strategy in batch])
        records = [
            IndexRecord(
                record_id=(
                    f"{provider_name}:text:{item.sha256}:"
                    f"{_record_path_id(item.relative_path)}:{item.chunk_index:04d}"
                ),
                document=item.text,
                embedding=embedding,
                metadata={
                    "provider": provider_name,
                    "modality": "text",
                    "chunk_profile": OPENAI_PROFILES[provider_name],
                    "chunk_strategy": strategy,
                    "source_path": item.relative_path,
                    "source_type": item.source_type,
                    "title": item.title,
                    "chunk_index": item.chunk_index,
                    "sha256": item.sha256,
                },
            )
            for (item, strategy), embedding in zip(batch, embeddings, strict=True)
        ]
        total += index.upsert_records(collection, records)
    return SyncSummary(provider=provider, text_records=total, image_records=0, video_records=0)


def _build_openai_text_chunks(
    settings: Settings,
    manifest: list,
    provider_name: Literal["openai-current", "openai-large", "openai-full"],
) -> list[tuple[TextChunk, str]]:
    profile = OPENAI_PROFILES[provider_name]
    chunks = build_text_chunks(settings, manifest, profile=profile)
    if provider_name != "openai-full":
        return [(chunk, profile) for chunk in chunks]

    safe_chunks: list[tuple[TextChunk, str]] = []
    for chunk in chunks:
        if len(chunk.text) <= OPENAI_FULL_SAFE_CHARS:
            safe_chunks.append((chunk, "full_document"))
            continue
        for index, text in enumerate(
            chunk_text(chunk.text, chunk_size=OPENAI_FULL_SAFE_CHARS, overlap=600),
            start=1,
        ):
            safe_chunks.append(
                (
                    TextChunk(
                        relative_path=chunk.relative_path,
                        source_type=chunk.source_type,
                        title=chunk.title,
                        sha256=chunk.sha256,
                        chunk_index=index,
                        text=text,
                    ),
                    "openai_full_oversize_split",
                )
            )
    return safe_chunks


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
            "openai_current_results": _search_provider(settings, "openai-current", query, limit),
            "openai_large_results": _search_provider(settings, "openai-large", query, limit),
            "openai_full_results": _search_provider(settings, "openai-full", query, limit),
            "gemini_results": _search_provider(settings, "gemini", query, limit),
            "qwen3_current_results": _search_provider(settings, "qwen3-current", query, limit),
            "qwen3_large_results": _search_provider(settings, "qwen3-large", query, limit),
            "qwen3_full_results": _search_provider(settings, "qwen3-full", query, limit),
        }
    if provider == "openai-all":
        return {
            "query": query,
            "openai_current_results": _search_provider(settings, "openai-current", query, limit),
            "openai_large_results": _search_provider(settings, "openai-large", query, limit),
            "openai_full_results": _search_provider(settings, "openai-full", query, limit),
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
    provider: Literal[
        "openai",
        "openai-current",
        "openai-large",
        "openai-full",
        "gemini",
        "qwen3-current",
        "qwen3-large",
        "qwen3-full",
    ],
    query: str,
    limit: int,
) -> list[dict]:
    index = LocalIndex(settings)
    if provider == "openai" or provider in OPENAI_PROFILES:
        provider_name = _normalize_openai_provider(provider)
        embedder = OpenAIEmbedder(settings)
        hits = index.query_collection(OPENAI_COLLECTIONS[provider_name], embedder.embed_query(query), limit)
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
                "chunk_profile": metadata.get("chunk_profile"),
                "chunk_strategy": metadata.get("chunk_strategy"),
                "chunk_index": metadata.get("chunk_index"),
                "slide_number": metadata.get("slide_number"),
                "segment_index": metadata.get("segment_index"),
                "start_seconds": metadata.get("start_seconds"),
                "end_seconds": metadata.get("end_seconds"),
                "preview": hit.document[:400],
            }
        )
    return serialized
