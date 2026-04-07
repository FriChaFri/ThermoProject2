# Repo Knowledge System

This workspace prepares `Information/` and `MyWork/` for OpenAI-backed retrieval without mixing generated artifacts into the source material.

## What lives here

- `pyproject.toml` - Python environment and CLI entry points
- `src/thermo_knowledge/` - ingestion, upload, search, and MCP server code
- `runtime/` - generated manifests, normalized transcript exports, and local caches

## Safe workflow

1. Run `thermo-knowledge doctor` to verify local configuration.
2. Run `thermo-knowledge prepare` to build a dry-run manifest and convert `.vtt`, `.docx`, `.pdf`, and `.pptx` files into uploadable markdown exports.
3. Review the generated manifest under `runtime/`.
4. Run `thermo-knowledge sync --execute` to push the current corpus into the OpenAI vector store. For `.pptx` files, sync also renders slides and adds multimodal visual summaries so image-heavy slides become searchable.
5. Run `thermo-knowledge search --live "your query"` to test retrieval.
6. Start the MCP bridge with `thermo-knowledge mcp` once the vector store is configured.

## Intake rule

Whenever new user material is dropped into `input/` and then sorted into `Information/` or `MyWork/`, agents should treat index refresh as part of the same task.

Use:

```bash
.venv/bin/python -m thermo_knowledge prepare
.venv/bin/python -m thermo_knowledge sync --execute
```

That keeps newly organized files searchable for later agents and Codex sessions.

## Required environment

Place secrets in the repo root `.env` file.

- `OPENAI_API_KEY` - required for live sync and live search

Optional settings:

- `OPENAI_VECTOR_STORE_ID` - reuse an existing vector store instead of creating one
- `THERMO_KNOWLEDGE_ROOT` - override the repo root if needed
- `THERMO_KNOWLEDGE_RUNTIME_DIR` - override the generated runtime directory

## Cost notes

Live commands call OpenAI:

- `sync --execute`
- `search --live`
- `mcp` when serving live search requests
