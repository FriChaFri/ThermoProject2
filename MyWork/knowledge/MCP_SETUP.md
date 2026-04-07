# Codex MCP Setup

The repo exposes an MCP server through the installed package.

## Server command

Use this command as the MCP server entry:

```bash
/home/chafri/Documents/ThermoProject2/.venv/bin/python -m thermo_knowledge mcp
```

## What the server exposes

- `knowledge_search(query, limit=5, provider="openai", compare=False)` - runs live search against the local indexes, using OpenAI by default

## Before starting the server

1. Make sure `.env` contains `OPENAI_API_KEY`.
2. Run `thermo-knowledge prepare`.
3. Run `thermo-knowledge sync --provider openai --execute`.
4. Only if the user explicitly wants Gemini again, add `GEMINI_API_KEY` and run `thermo-knowledge sync --provider gemini --execute`.
5. Confirm `MyWork/knowledge/runtime/indexes/` exists after sync.

## Important note

Live MCP queries will call the configured embedding APIs and can cost money. Keep the server stopped until the indexes are ready and you actually want Codex to use paid search. OpenAI is the default paid path for this repo; Gemini is intentionally not the routine workflow right now because of cost.
