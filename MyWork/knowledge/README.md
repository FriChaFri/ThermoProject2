# Repo Knowledge System

This workspace prepares `Information/` and `MyWork/` for OpenAI-backed retrieval without mixing generated artifacts into the source material.

## What lives here

- `pyproject.toml` - Python environment and CLI entry points
- `src/thermo_knowledge/` - ingestion, upload, search, and MCP server code
- `runtime/` - generated manifests, normalized transcript exports, and local caches

## Safe workflow

1. Run `thermo-knowledge doctor` to verify local configuration.
2. Run `thermo-knowledge prepare` to build a dry-run manifest and convert `.vtt` files into uploadable markdown transcripts.
3. Review the generated manifest under `runtime/`.
4. Only after explicit approval, run the live commands:
   - `thermo-knowledge sync --execute`
   - `thermo-knowledge search --live "your query"`
5. Start the MCP bridge with `thermo-knowledge mcp` once the vector store is configured.

## Required environment

Place secrets in the repo root `.env` file.

- `OPENAI_API_KEY` - required for live sync and live search

Optional settings:

- `OPENAI_VECTOR_STORE_ID` - reuse an existing vector store instead of creating one
- `THERMO_KNOWLEDGE_ROOT` - override the repo root if needed
- `THERMO_KNOWLEDGE_RUNTIME_DIR` - override the generated runtime directory

## Cost guardrails

The code is written so dry-run commands do not call OpenAI.

Commands that can spend money are opt-in and require explicit flags:

- `sync --execute`
- `search --live`
- `mcp` when serving live search requests
