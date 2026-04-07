from __future__ import annotations

import json
from pathlib import Path

from openai import OpenAI

from .config import Settings, vector_store_record_path
from .corpus import SourceDocument
from .powerpoint import enrich_pptx_markdown


def build_client(settings: Settings) -> OpenAI:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is missing from the environment.")
    return OpenAI(api_key=settings.openai_api_key)


def create_or_get_vector_store(settings: Settings, client: OpenAI):
    if settings.openai_vector_store_id:
        return client.vector_stores.retrieve(settings.openai_vector_store_id)
    return client.vector_stores.create(name="ThermoProject2 Knowledge Base")


def write_vector_store_record(settings: Settings, vector_store_id: str) -> Path:
    settings.runtime_dir.mkdir(parents=True, exist_ok=True)
    record_path = vector_store_record_path(settings.runtime_dir)
    record_path.write_text(json.dumps({"vector_store_id": vector_store_id}, indent=2), encoding="utf-8")
    return record_path


def upload_manifest(settings: Settings, manifest: list[SourceDocument]) -> dict:
    client = build_client(settings)
    vector_store = create_or_get_vector_store(settings, client)
    record_path = write_vector_store_record(settings, vector_store.id)
    uploaded = []
    for item in manifest:
        if item.source_type == "pptx":
            source_path = settings.repo_root / item.relative_path
            upload_path = Path(item.upload_path)
            if enrich_pptx_markdown(settings, client, source_path, upload_path):
                data = upload_path.read_bytes()
                item.bytes = len(data)
                item.sha256 = _hash_bytes(data)
        with Path(item.upload_path).open("rb") as handle:
            file_obj = client.files.create(file=handle, purpose="assistants")
        client.vector_stores.files.create(
            vector_store_id=vector_store.id,
            file_id=file_obj.id,
            attributes={
                "source_path": item.relative_path,
                "source_type": item.source_type,
                "title": item.title,
                "sha256": item.sha256,
            },
        )
        uploaded.append({"file_id": file_obj.id, "path": item.relative_path})
    return {"vector_store_id": vector_store.id, "record_path": str(record_path), "uploaded": uploaded}


def _hash_bytes(data: bytes) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()


def search_vector_store(settings: Settings, query: str, limit: int = 5) -> dict:
    client = build_client(settings)
    if not settings.openai_vector_store_id:
        raise RuntimeError("OPENAI_VECTOR_STORE_ID is not set.")
    result = client.vector_stores.search(
        vector_store_id=settings.openai_vector_store_id,
        query=query,
        max_num_results=limit,
    )
    return json.loads(result.model_dump_json())
