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
    openai_api_key: str | None
    openai_vector_store_id: str | None


def vector_store_record_path(runtime_dir: Path) -> Path:
    return runtime_dir / "vector_store.json"


def load_settings() -> Settings:
    repo_root = Path(os.getenv("THERMO_KNOWLEDGE_ROOT", _find_repo_root())).resolve()
    load_dotenv(repo_root / ".env")
    runtime_dir = Path(
        os.getenv("THERMO_KNOWLEDGE_RUNTIME_DIR", repo_root / "MyWork" / "knowledge" / "runtime")
    ).resolve()
    stored_vector_store_id = None
    record_path = vector_store_record_path(runtime_dir)
    if record_path.exists():
        try:
            import json

            stored_vector_store_id = json.loads(record_path.read_text(encoding="utf-8")).get("vector_store_id")
        except Exception:
            stored_vector_store_id = None
    return Settings(
        repo_root=repo_root,
        runtime_dir=runtime_dir,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_vector_store_id=os.getenv("OPENAI_VECTOR_STORE_ID") or stored_vector_store_id,
    )
