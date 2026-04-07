from __future__ import annotations

from .config import Settings
from .retrieval import search, sync_provider


def upload_manifest(settings: Settings, manifest: list | None = None) -> dict:
    """Backward-compatible wrapper for older callers."""
    return sync_provider(settings, provider="openai")


def search_vector_store(settings: Settings, query: str, limit: int = 5) -> dict:
    """Backward-compatible wrapper for older callers."""
    return search(settings, query=query, provider="openai", limit=limit)
