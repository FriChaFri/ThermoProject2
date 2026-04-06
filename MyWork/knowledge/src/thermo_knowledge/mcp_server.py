from __future__ import annotations

import atexit

from .indexer import KnowledgeIndex


def build_server():
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError("mcp is required to run the Thermo knowledge MCP server") from exc

    index = KnowledgeIndex()
    atexit.register(index.close)
    server = FastMCP("thermo-knowledge")

    @server.tool()
    def knowledge_search(query: str, top_k: int = 8, path_prefix: str | None = None) -> list[dict]:
        hits = index.search(query=query, top_k=top_k, path_prefix=path_prefix)
        return [hit.to_dict() for hit in hits]

    @server.tool()
    def knowledge_get_chunk(chunk_id: str) -> dict | None:
        chunk = index.get_chunk(chunk_id)
        return None if chunk is None else chunk.to_dict()

    @server.tool()
    def knowledge_get_neighbors(chunk_id: str, window: int = 1) -> list[dict]:
        return [hit.to_dict() for hit in index.get_neighbors(chunk_id=chunk_id, window=window)]

    return server


def main() -> None:
    server = build_server()
    server.run()
