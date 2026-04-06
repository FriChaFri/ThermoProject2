from __future__ import annotations

import argparse
from dataclasses import asdict
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

from .config import Settings
from .evaluation import run_evaluation
from .indexer import KnowledgeIndex


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ThermoProject2 local knowledge system")
    subparsers = parser.add_subparsers(dest="command", required=True)

    parser_index = subparsers.add_parser("index", help="Build or update the local knowledge index")
    parser_index.add_argument("--rebuild", action="store_true", help="Clear existing runtime artifacts and rebuild")
    parser_index.add_argument("--embedder", default="nemotron", choices=["nemotron", "mock"])

    parser_search = subparsers.add_parser("search", help="Search the local knowledge index")
    parser_search.add_argument("query", help="Question or phrase to search for")
    parser_search.add_argument("--top-k", type=int, default=8)
    parser_search.add_argument("--path-prefix", default=None)
    parser_search.add_argument("--embedder", default="nemotron", choices=["nemotron", "mock"])

    parser_doctor = subparsers.add_parser("doctor", help="Validate local setup and runtime prerequisites")
    parser_doctor.add_argument("--load-model", action="store_true", help="Attempt to load Nemotron locally")

    parser_eval = subparsers.add_parser("eval", help="Run retrieval evaluation against repo-specific cases")
    parser_eval.add_argument("--top-k", type=int, default=5)
    parser_eval.add_argument("--embedder", default="nemotron", choices=["nemotron", "mock"])

    subparsers.add_parser("mcp", help="Run the repo-local MCP server")
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "doctor":
        doctor(load_model=args.load_model)
        return
    if args.command == "mcp":
        from .mcp_server import main as run_server

        run_server()
        return

    index = KnowledgeIndex()
    try:
        if args.command == "index":
            stats = index.build(rebuild=args.rebuild, embedder_name=args.embedder)
            print(json.dumps(asdict(stats), indent=2))
            return
        if args.command == "search":
            hits = index.search(
                query=args.query,
                top_k=args.top_k,
                embedder_name=args.embedder,
                path_prefix=args.path_prefix,
            )
            print(json.dumps([hit.to_dict() for hit in hits], indent=2))
            return
        if args.command == "eval":
            results, summary = run_evaluation(index=index, top_k=args.top_k, embedder_name=args.embedder)
            print(json.dumps({"summary": summary, "results": [asdict(result) for result in results]}, indent=2))
            return
    finally:
        index.close()
    parser.error(f"Unhandled command: {args.command}")


def doctor(load_model: bool) -> None:
    settings = Settings.from_repo_root()
    settings.ensure_runtime_dirs()
    report = {
        "python": sys.version.split()[0],
        "repo_root": str(settings.repo_root),
        "knowledge_root": str(settings.knowledge_root),
        "runtime_dir": str(settings.runtime_dir),
        "qdrant_mode": "server" if settings.qdrant_url else "local",
        "qdrant_url": settings.qdrant_url,
        "cuda_visible": False,
        "torch_installed": importlib.util.find_spec("torch") is not None,
        "transformers_installed": importlib.util.find_spec("transformers") is not None,
        "qdrant_client_installed": importlib.util.find_spec("qdrant_client") is not None,
        "pypdf_installed": importlib.util.find_spec("pypdf") is not None,
        "python_docx_installed": importlib.util.find_spec("docx") is not None,
        "mcp_installed": importlib.util.find_spec("mcp") is not None,
        "sqlite_fts5": sqlite_supports_fts5(),
        "model_name": settings.model_name,
    }

    if report["torch_installed"]:
        import torch

        report["cuda_visible"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            report["cuda_device_name"] = torch.cuda.get_device_name(0)
            report["cuda_bf16_supported"] = torch.cuda.is_bf16_supported()

    if load_model:
        from .embeddings import build_embedder

        embedder = build_embedder(settings, "nemotron")
        embedder.embed_queries(["health check"])
        report["model_load_check"] = "ok"

    print(json.dumps(report, indent=2))


def sqlite_supports_fts5() -> bool:
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("CREATE VIRTUAL TABLE test_fts USING fts5(content)")
        return True
    except sqlite3.OperationalError:
        return False
    finally:
        connection.close()
