from __future__ import annotations

import json
from pathlib import Path

from thermo_knowledge.chunking import chunk_document
from thermo_knowledge.config import Settings
from thermo_knowledge.extractors import extract_document
from thermo_knowledge.indexer import KnowledgeIndex


def make_repo(tmp_path: Path) -> Path:
    repo_root = tmp_path / "Repo"
    repo_root.mkdir(parents=True)
    (repo_root / "AGENTS.md").write_text("test", encoding="utf-8")
    (repo_root / "Information").mkdir(parents=True)
    (repo_root / "MyWork" / "knowledge" / "evals").mkdir(parents=True)
    (repo_root / "MyWork" / "knowledge" / "runtime").mkdir(parents=True)
    (repo_root / "MyWork" / "knowledge" / "evals" / "retrieval_cases.json").write_text("[]", encoding="utf-8")
    return repo_root


def test_vtt_extraction_and_chunking(tmp_path: Path) -> None:
    repo_root = make_repo(tmp_path)
    source = repo_root / "Information" / "sample.vtt"
    source.write_text(
        "\n".join(
            [
                "WEBVTT",
                "",
                "00:00:00.000 --> 00:00:20.000",
                "Project scope and constraints.",
                "",
                "00:00:20.000 --> 00:01:05.000",
                "Pseudocode should identify assumptions and outputs.",
            ]
        ),
        encoding="utf-8",
    )
    document = extract_document(source, repo_root)
    chunks = chunk_document(document, target_words=100, overlap_words=10, transcript_target_seconds=45, transcript_min_seconds=30)
    assert document.source_type == "vtt"
    assert len(document.transcript_cues) == 2
    assert len(chunks) == 1
    assert chunks[0].start_timestamp == "00:00:00"
    assert chunks[0].end_timestamp == "00:01:05"


def test_markdown_hybrid_search_with_mock_embedder(tmp_path: Path) -> None:
    repo_root = make_repo(tmp_path)
    source = repo_root / "MyWork" / "notes.md"
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text(
        "# Planning Notes\n\nThe AI log must be submitted with the final PDF.\n\nPseudocode should map to the system map.",
        encoding="utf-8",
    )
    eval_path = repo_root / "MyWork" / "knowledge" / "evals" / "retrieval_cases.json"
    eval_path.write_text(
        json.dumps(
            [
                {
                    "id": "ai-log",
                    "query": "Where does it say the AI log must be submitted with the final PDF?",
                    "expected_rel_paths": ["MyWork/notes.md"],
                }
            ]
        ),
        encoding="utf-8",
    )

    settings = Settings.from_repo_root(repo_root)
    index = KnowledgeIndex(settings=settings)
    try:
        index.build(rebuild=True, embedder_name="mock")
        hits = index.search("AI log final PDF", top_k=3, embedder_name="mock")
        assert hits
        assert hits[0].rel_path == "MyWork/notes.md"
    finally:
        index.close()
