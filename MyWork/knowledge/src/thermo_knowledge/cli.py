from __future__ import annotations

import argparse
import json
import logging

from .config import load_settings
from .corpus import build_manifest, write_manifest
from .mcp_server import run as run_mcp
from .retrieval import search, sync_provider


def cmd_doctor() -> int:
    settings = load_settings()
    settings.runtime_dir.mkdir(parents=True, exist_ok=True)
    settings.index_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "repo_root": str(settings.repo_root),
        "runtime_dir": str(settings.runtime_dir),
        "index_dir": str(settings.index_dir),
        "openai_api_key_present": bool(settings.openai_api_key),
        "gemini_api_key_present": bool(settings.gemini_api_key),
        "openai_embedding_model": settings.openai_embedding_model,
        "gemini_embedding_model": settings.gemini_embedding_model,
        "ollama_base_url": settings.ollama_base_url,
        "ollama_embedding_model": settings.ollama_embedding_model,
        "ollama_embedding_context": settings.ollama_embedding_context,
        "video_segment_seconds": settings.video_segment_seconds,
    }
    print(json.dumps(payload, indent=2))
    return 0


def cmd_prepare() -> int:
    settings = load_settings()
    manifest = build_manifest(settings)
    manifest_path = write_manifest(settings, manifest)
    summary = {
        "manifest_path": str(manifest_path),
        "document_count": len(manifest),
        "converted_count": sum(1 for item in manifest if item.needs_conversion),
        "total_bytes": sum(item.bytes for item in manifest),
    }
    print(json.dumps(summary, indent=2))
    return 0


def cmd_sync(execute: bool, provider: str) -> int:
    settings = load_settings()
    manifest_path = settings.runtime_dir / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit("Run `thermo-knowledge prepare` before sync.")
    if not execute:
        print(
            json.dumps(
                {
                    "ready": True,
                    "provider": provider,
                    "message": "Dry run only. Re-run with --execute to rebuild the selected local index.",
                },
                indent=2,
            )
        )
        return 0
    result = sync_provider(settings, provider=provider)
    print(json.dumps(result, indent=2))
    return 0


def cmd_search(query: str, provider: str, limit: int, compare: bool) -> int:
    settings = load_settings()
    result = search(settings, query=query, provider=provider, limit=limit, compare=compare)
    print(json.dumps(result, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="thermo-knowledge")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("doctor")
    subparsers.add_parser("prepare")

    sync_parser = subparsers.add_parser("sync")
    sync_parser.add_argument("--execute", action="store_true")
    sync_parser.add_argument(
        "--provider",
        choices=(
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
        ),
        default="openai",
    )

    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("query")
    search_parser.add_argument(
        "--provider",
        choices=(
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
        ),
        default="openai",
    )
    search_parser.add_argument("--limit", type=int, default=5)
    search_parser.add_argument("--compare", action="store_true")

    subparsers.add_parser("mcp")
    return parser


def main() -> int:
    logging.getLogger("httpx").setLevel(logging.WARNING)
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "doctor":
        return cmd_doctor()
    if args.command == "prepare":
        return cmd_prepare()
    if args.command == "sync":
        return cmd_sync(execute=args.execute, provider=args.provider)
    if args.command == "search":
        return cmd_search(query=args.query, provider=args.provider, limit=args.limit, compare=args.compare)
    if args.command == "mcp":
        run_mcp()
        return 0
    raise SystemExit(f"Unknown command: {args.command}")
