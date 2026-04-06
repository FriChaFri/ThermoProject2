from __future__ import annotations

import argparse
import json
from pathlib import Path

from .config import load_settings
from .corpus import build_manifest, write_manifest
from .mcp_server import run as run_mcp
from .openai_store import search_vector_store, upload_manifest


def cmd_doctor() -> int:
    settings = load_settings()
    settings.runtime_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "repo_root": str(settings.repo_root),
        "runtime_dir": str(settings.runtime_dir),
        "openai_api_key_present": bool(settings.openai_api_key),
        "openai_vector_store_id_present": bool(settings.openai_vector_store_id),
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


def cmd_sync(execute: bool) -> int:
    settings = load_settings()
    manifest_path = settings.runtime_dir / "manifest.json"
    if not manifest_path.exists():
        raise SystemExit("Run `thermo-knowledge prepare` before sync.")
    manifest = build_manifest(settings)
    if not execute:
        print(
            json.dumps(
                {
                    "ready": True,
                    "message": "Dry run only. Re-run with --execute to upload files and create or update the vector store.",
                    "document_count": len(manifest),
                },
                indent=2,
            )
        )
        return 0
    result = upload_manifest(settings, manifest)
    print(json.dumps(result, indent=2))
    return 0


def cmd_search(query: str, live: bool, limit: int) -> int:
    if not live:
        print(
            json.dumps(
                {
                    "ready": True,
                    "message": "Live API search is disabled by default. Re-run with --live to query OpenAI.",
                    "query": query,
                    "limit": limit,
                },
                indent=2,
            )
        )
        return 0
    settings = load_settings()
    result = search_vector_store(settings, query=query, limit=limit)
    print(json.dumps(result, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="thermo-knowledge")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("doctor")
    subparsers.add_parser("prepare")

    sync_parser = subparsers.add_parser("sync")
    sync_parser.add_argument("--execute", action="store_true")

    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("query")
    search_parser.add_argument("--live", action="store_true")
    search_parser.add_argument("--limit", type=int, default=5)

    subparsers.add_parser("mcp")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "doctor":
        return cmd_doctor()
    if args.command == "prepare":
        return cmd_prepare()
    if args.command == "sync":
        return cmd_sync(execute=args.execute)
    if args.command == "search":
        return cmd_search(query=args.query, live=args.live, limit=args.limit)
    if args.command == "mcp":
        run_mcp()
        return 0
    raise SystemExit(f"Unknown command: {args.command}")
