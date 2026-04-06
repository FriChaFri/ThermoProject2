from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


DEFAULT_MODEL_NAME = "nvidia/llama-embed-nemotron-8b"
DEFAULT_QUERY_INSTRUCTION = "Given a question, retrieve passages that answer the question"


def find_repo_root(start: Path | None = None) -> Path:
    current = (start or Path(__file__)).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "AGENTS.md").exists():
            return candidate
    raise RuntimeError("Could not locate repo root from current file path")


@dataclass(slots=True)
class Settings:
    repo_root: Path
    knowledge_root: Path
    runtime_dir: Path
    extracted_dir: Path
    qdrant_dir: Path
    qdrant_url: str | None
    lexical_db_path: Path
    manifest_path: Path
    offload_dir: Path
    eval_path: Path
    collection_name: str
    model_name: str
    query_instruction: str
    corpus_roots: tuple[Path, ...]
    excluded_path_parts: tuple[str, ...]
    excluded_rel_prefixes: tuple[str, ...]
    supported_extensions: tuple[str, ...]
    target_chunk_words: int
    chunk_overlap_words: int
    transcript_target_seconds: int
    transcript_min_seconds: int
    search_candidate_multiplier: int

    @classmethod
    def from_repo_root(cls, repo_root: Path | None = None) -> "Settings":
        root = find_repo_root(repo_root)
        knowledge_root = root / "MyWork" / "knowledge"
        runtime_dir = knowledge_root / "runtime"
        return cls(
            repo_root=root,
            knowledge_root=knowledge_root,
            runtime_dir=runtime_dir,
            extracted_dir=runtime_dir / "extracted",
            qdrant_dir=runtime_dir / "qdrant",
            qdrant_url=os.getenv("THERMO_KB_QDRANT_URL"),
            lexical_db_path=runtime_dir / "lexical.sqlite3",
            manifest_path=runtime_dir / "manifest.json",
            offload_dir=runtime_dir / "offload",
            eval_path=knowledge_root / "evals" / "retrieval_cases.json",
            collection_name="thermo_repo_chunks",
            model_name=DEFAULT_MODEL_NAME,
            query_instruction=DEFAULT_QUERY_INSTRUCTION,
            corpus_roots=(root / "Information", root / "MyWork"),
            excluded_path_parts=(".git", ".venv", "__pycache__", "runtime", "input"),
            excluded_rel_prefixes=("MyWork/knowledge/",),
            supported_extensions=(".md", ".txt", ".vtt", ".docx", ".pdf"),
            target_chunk_words=700,
            chunk_overlap_words=100,
            transcript_target_seconds=75,
            transcript_min_seconds=45,
            search_candidate_multiplier=8,
        )

    def ensure_runtime_dirs(self) -> None:
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
        self.extracted_dir.mkdir(parents=True, exist_ok=True)
        self.qdrant_dir.mkdir(parents=True, exist_ok=True)
        self.offload_dir.mkdir(parents=True, exist_ok=True)

    def is_supported_file(self, path: Path) -> bool:
        return path.suffix.lower() in self.supported_extensions

    def is_excluded(self, path: Path) -> bool:
        if any(part in self.excluded_path_parts for part in path.parts):
            return True
        try:
            rel_path = str(path.resolve().relative_to(self.repo_root.resolve()))
        except ValueError:
            return False
        return any(rel_path.startswith(prefix) for prefix in self.excluded_rel_prefixes)
