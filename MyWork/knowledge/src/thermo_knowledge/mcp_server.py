from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .config import load_settings
from .openai_store import search_vector_store

mcp = FastMCP("thermo-project2-knowledge")


@mcp.tool()
def knowledge_search(query: str, limit: int = 5) -> dict:
    """Search the ThermoProject2 OpenAI vector store."""
    settings = load_settings()
    return search_vector_store(settings, query=query, limit=limit)


def run() -> None:
    mcp.run()
