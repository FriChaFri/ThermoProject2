# Codex MCP Setup

The repo exposes an MCP server through the installed package.

## Server command

Use this command as the MCP server entry:

```bash
/home/chafri/Documents/ThermoProject2/.venv/bin/python -m thermo_knowledge mcp
```

## What the server exposes

- `knowledge_search(query, limit=5, provider="gemini", compare=False)` - runs live search against the local Gemini and/or OpenAI indexes

## Before starting the server

1. Make sure `.env` contains `GEMINI_API_KEY`, and optionally `OPENAI_API_KEY` if you want comparison search.
2. Run `thermo-knowledge prepare`.
3. Run `thermo-knowledge sync --provider gemini --execute` once you are ready to pay for Gemini embeddings.
4. Optionally run `thermo-knowledge sync --provider openai --execute` to build the comparison index.
5. Confirm `MyWork/knowledge/runtime/indexes/` exists after sync.

## Important note

Live MCP queries will call the configured embedding APIs and can cost money. Keep the server stopped until the indexes are ready and you actually want Codex to use paid search.
