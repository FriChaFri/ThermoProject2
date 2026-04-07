# Repo Knowledge System

This workspace prepares `Information/` and `MyWork/` for local multi-provider retrieval without mixing generated artifacts into the source material.

## What lives here

- `pyproject.toml` - Python environment and CLI entry points
- `src/thermo_knowledge/` - ingestion, local indexing, search, and MCP server code
- `runtime/` - generated manifests, prepared exports, local indexes, and media caches

## Safe workflow

1. Run `thermo-knowledge doctor` to verify local configuration.
2. Run `thermo-knowledge prepare` to build a manifest and convert `.vtt`, `.docx`, `.pdf`, and `.pptx` files into prepared markdown exports.
3. Review the generated manifest under `runtime/`.
4. Run `thermo-knowledge sync --provider gemini --execute` to build the Gemini multimodal local index over prepared text, rendered PowerPoint slides, standalone images, and videos.
5. Optionally run `thermo-knowledge sync --provider openai --execute` to build a separate OpenAI text-only comparison index.
6. Run `thermo-knowledge search "your query"` to test Gemini retrieval, or `thermo-knowledge search "your query" --provider all --compare` to compare both providers.
7. Start the MCP bridge with `thermo-knowledge mcp` once the local indexes are ready.

## Intake rule

Whenever new user material is dropped into `input/` and then sorted into `Information/` or `MyWork/`, agents should treat index refresh as part of the same task.

Use:

```bash
.venv/bin/python -m thermo_knowledge prepare
.venv/bin/python -m thermo_knowledge sync --provider gemini --execute
```

That keeps newly organized files searchable for later agents and Codex sessions.

## Required environment

Place secrets in the repo root `.env` file.

- `OPENAI_API_KEY` - required for live sync and live search
- `GEMINI_API_KEY` - required for Gemini multimodal sync and search

Optional settings:

- `THERMO_KNOWLEDGE_ROOT` - override the repo root if needed
- `THERMO_KNOWLEDGE_RUNTIME_DIR` - override the generated runtime directory
- `THERMO_KNOWLEDGE_INDEX_DIR` - override the persistent local index directory
- `THERMO_KNOWLEDGE_VIDEO_SEGMENT_SECONDS` - override the Gemini video segment size

## Cost notes

Live commands call remote embedding APIs:

- `sync --provider gemini --execute`
- `sync --provider openai --execute`
- `search`
- `mcp` when serving live search requests
