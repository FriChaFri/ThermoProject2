# Local Knowledge System

This directory contains the repo-local semantic retrieval stack for `ThermoProject2`.

It is designed so that:

- `Information/` and `MyWork/` are both searchable with meaning-based retrieval
- transcript files act as the searchable representation of the project videos
- Codex can use the same retrieval path through an MCP server
- local runtime artifacts stay out of git

## What Lives Here

- `src/thermo_knowledge/` - indexing, extraction, hybrid search, evaluation, and MCP server code
- `evals/retrieval_cases.json` - repo-specific search checks
- `tests/` - lightweight tests that use the mock embedder
- `runtime/` - generated local indexes, extracted-text cache, manifests, and model offload files

## Recommended Setup

1. Create the repo-local virtual environment:

   ```bash
   cd /home/chafri/Documents/ThermoProject2/MyWork/knowledge
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   ```

2. Install a CUDA-enabled PyTorch build in the venv.

   Use the current command from the official PyTorch "Start Locally" page so the wheel matches your machine's CUDA stack.

3. Install this package and dev tooling:

   ```bash
   pip install -e ".[dev]"
   ```

4. Optional but recommended on the laptop GPU:

   ```bash
   pip install flash-attn==2.6.3
   ```

   The code works without `flash-attn`, but the Nemotron model card recommends it for GPU inference.

## Core Commands

Run from `MyWork/knowledge/` with the venv activated.

Health check:

```bash
thermo-kb doctor
```

Health check plus actual Nemotron load:

```bash
thermo-kb doctor --load-model
```

Build the local index with Nemotron:

```bash
thermo-kb index --rebuild
```

Quick manual search:

```bash
thermo-kb search "what did the instructor say about pseudocode constraints?"
```

Run retrieval evaluation:

```bash
thermo-kb eval
```

Fast non-GPU pipeline test:

```bash
thermo-kb index --rebuild --embedder mock
thermo-kb eval --embedder mock
```

## Codex / MCP

Start the repo-local MCP server with:

```bash
thermo-kb-mcp
```

Register it in Codex as a stdio MCP server whose command points to:

```bash
/home/chafri/Documents/ThermoProject2/MyWork/knowledge/.venv/bin/thermo-kb-mcp
```

Use this repo as the working directory so the server resolves `AGENTS.md`, `Information/`, and `MyWork/` correctly.

The MCP server exposes:

- `knowledge_search`
- `knowledge_get_chunk`
- `knowledge_get_neighbors`

## Runtime Notes

- Default embedding model: `nvidia/llama-embed-nemotron-8b`
- Default query instruction: "Given a question, retrieve passages that answer the question"
- Default vector backend: Qdrant local mode
- Default lexical backend: SQLite FTS5
- Default search strategy: reciprocal-rank fusion of dense and lexical retrieval

### Qdrant Concurrency

Qdrant local mode places an exclusive lock on the local store. That is fine for one process at a time, but a long-lived MCP server and a separate CLI process cannot share the same local store concurrently.

If you want concurrent Codex MCP access plus manual CLI/index commands, run a local Qdrant server and set:

```bash
export THERMO_KB_QDRANT_URL=http://localhost:6333
```

The rest of the tooling will use the same collection layout and commands.

## Maintenance

- Re-run `thermo-kb index` after adding or changing source material.
- Use `thermo-kb index --rebuild` if the local index gets out of sync.
- Runtime artifacts are intentionally local-only and are not part of the committed repo state.
