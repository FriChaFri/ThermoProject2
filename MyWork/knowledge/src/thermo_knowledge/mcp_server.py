from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .config import load_settings
from .retrieval import search

mcp = FastMCP("thermo-project2-knowledge")


@mcp.tool()
def knowledge_search(query: str, limit: int = 5, provider: str = "gemini", compare: bool = False) -> dict:
    """Search the ThermoProject2 local knowledge indexes."""
    settings = load_settings()
    return search(settings, query=query, provider=provider, limit=limit, compare=compare)


def run() -> None:
    mcp.run()
