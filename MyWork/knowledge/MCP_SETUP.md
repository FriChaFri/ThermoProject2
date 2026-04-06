# Codex MCP Setup

The repo exposes an MCP server through the installed package.

## Server command

Use this command as the MCP server entry:

```bash
/home/chafri/Documents/ThermoProject2/.venv/bin/python -m thermo_knowledge mcp
```

## What the server exposes

- `knowledge_search(query, limit=5)` - runs live search against the configured OpenAI vector store

## Before starting the server

1. Make sure `.env` contains `OPENAI_API_KEY`.
2. Run `thermo-knowledge prepare`.
3. Run `thermo-knowledge sync --execute` once you are ready to pay for uploads and embeddings.
4. Confirm `MyWork/knowledge/runtime/vector_store.json` exists, or set `OPENAI_VECTOR_STORE_ID` in `.env`.

## Important note

Live MCP queries will call OpenAI and can cost money. Keep the server stopped until the vector store is ready and you actually want Codex to use paid search.
