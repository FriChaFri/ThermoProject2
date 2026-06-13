from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _find_repo_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "AGENTS.md").exists() and (parent / "Information").exists():
            return parent
    raise RuntimeError("Could not locate repo root from thermo_knowledge package.")


@dataclass(frozen=True)
class Settings:
    repo_root: Path
    runtime_dir: Path
    index_dir: Path
    openai_api_key: str | None
    gemini_api_key: str | None
    openai_embedding_model: str
    openai_embedding_dimensions: int
    gemini_embedding_model: str
    gemini_embedding_dimensions: int
    ollama_base_url: str
    ollama_embedding_model: str
    ollama_embedding_context: int
    video_segment_seconds: int


def vector_store_record_path(runtime_dir: Path) -> Path:
    return runtime_dir / "vector_store.json"


def load_settings() -> Settings:
    repo_root = Path(os.getenv("THERMO_KNOWLEDGE_ROOT", _find_repo_root())).resolve()
    load_dotenv(repo_root / ".env")
    runtime_dir = Path(
        os.getenv("THERMO_KNOWLEDGE_RUNTIME_DIR", repo_root / "MyWork" / "knowledge" / "runtime")
    ).resolve()
    index_dir = Path(
        os.getenv("THERMO_KNOWLEDGE_INDEX_DIR", runtime_dir / "indexes")
    ).resolve()
    return Settings(
        repo_root=repo_root,
        runtime_dir=runtime_dir,
        index_dir=index_dir,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        openai_embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        openai_embedding_dimensions=int(os.getenv("OPENAI_EMBEDDING_DIMENSIONS", "768")),
        gemini_embedding_model=os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2-preview"),
        gemini_embedding_dimensions=int(os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "768")),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
        ollama_embedding_model=os.getenv("OLLAMA_EMBEDDING_MODEL", "qwen3-embedding:0.6b"),
        ollama_embedding_context=int(os.getenv("OLLAMA_EMBEDDING_CONTEXT", "32768")),
        video_segment_seconds=int(os.getenv("THERMO_KNOWLEDGE_VIDEO_SEGMENT_SECONDS", "30")),
    )
