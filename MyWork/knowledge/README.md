# Repo Knowledge System

This workspace prepares `Information/` and `MyWork/` for local retrieval without mixing generated artifacts into the source material.

OpenAI is the default provider for this repo. Gemini support remains available in the codebase, but it is not the routine workflow right now because the multimodal sync is too expensive.

## What lives here

- `pyproject.toml` - Python environment and CLI entry points
- `src/thermo_knowledge/` - ingestion, local indexing, search, and MCP server code
- `runtime/` - generated manifests, prepared exports, local indexes, and media caches

## Safe workflow

1. Run `thermo-knowledge doctor` to verify local configuration.
2. Run `thermo-knowledge prepare` to build a manifest and convert `.vtt`, `.docx`, `.pdf`, and `.pptx` files into prepared markdown exports.
3. Review the generated manifest under `runtime/`.
4. Run `thermo-knowledge sync --provider openai --execute` to build the default local text index.
5. Run `thermo-knowledge search "your query"` to test retrieval.
6. Optionally run `thermo-knowledge sync --provider gemini --execute` only if the user explicitly wants the higher-cost multimodal index.
7. Start the MCP bridge with `thermo-knowledge mcp` once the local indexes are ready.

## Chunk-size embedding comparisons

OpenAI and Ollama-backed Qwen3 embeddings can both be indexed at three chunk sizes. They use the same prepared corpus, but write to separate Chroma collections so chunking strategies can be tested side by side.

Use:

```bash
.venv/bin/python -m thermo_knowledge sync --provider openai-all --execute
.venv/bin/python -m thermo_knowledge sync --provider qwen3-all --execute
.venv/bin/python -m thermo_knowledge search "your query" --provider openai-all --limit 5
.venv/bin/python -m thermo_knowledge search "your query" --provider qwen3-all --limit 5
.venv/bin/python -m thermo_knowledge search "your query" --compare --limit 3
```

The OpenAI variants are:

- `openai-current` - current repo chunking, about 1,400 characters with overlap
- `openai-large` - larger chunks, about 8,000 characters with overlap
- `openai-full` - one embedding per prepared document, with no chunking

The Qwen3 variants are:

- `qwen3-current` - current repo chunking, about 1,400 characters with overlap
- `qwen3-large` - larger chunks, about 8,000 characters with overlap
- `qwen3-full` - one embedding per prepared document, with no chunking

`openai` remains an alias for `openai-current`. The OpenAI variants use the same `OPENAI_API_KEY` and embedding model; no extra key is needed, but `openai-all` embeds the corpus three times.
OpenAI has an input length limit, so `openai-full` embeds one record per prepared document when possible and splits only oversized documents into safe fallback chunks marked with `chunk_strategy: openai_full_oversize_split`.

Qwen3 variants use `OLLAMA_EMBEDDING_MODEL`, defaulting to `qwen3-embedding:0.6b`, and request `OLLAMA_EMBEDDING_CONTEXT`, defaulting to `32768`.

For a short beginner guide to terminal search, see `embedding_search_terminal_basics.md`.
For a worked example of searching for warnings and mistakes, see `2026-06-13_warning-and-mistake-search-example.md`.

## Intake rule

Whenever new user material is dropped into `input/` and then sorted into `Information/` or `MyWork/`, agents should treat index refresh as part of the same task.

Use:

```bash
.venv/bin/python -m thermo_knowledge prepare
.venv/bin/python -m thermo_knowledge sync --provider openai --execute
```

That keeps newly organized files searchable for later agents and Codex sessions.

## Required environment

Place secrets in the repo root `.env` file.

- `OPENAI_API_KEY` - required for the default sync and search workflow
- `GEMINI_API_KEY` - only required if Gemini is explicitly re-enabled for multimodal sync and search

Optional settings:

- `THERMO_KNOWLEDGE_ROOT` - override the repo root if needed
- `THERMO_KNOWLEDGE_RUNTIME_DIR` - override the generated runtime directory
- `THERMO_KNOWLEDGE_INDEX_DIR` - override the persistent local index directory
- `THERMO_KNOWLEDGE_VIDEO_SEGMENT_SECONDS` - override the Gemini video segment size
- `OLLAMA_BASE_URL` - override the local Ollama server URL
- `OLLAMA_EMBEDDING_MODEL` - override the local embedding model
- `OLLAMA_EMBEDDING_CONTEXT` - override the requested Ollama embedding context window

## Cost notes

Live commands call remote embedding APIs:

- `sync --provider openai --execute`
- `sync --provider gemini --execute` when Gemini is explicitly enabled
- `search`
- `mcp` when serving live search requests
