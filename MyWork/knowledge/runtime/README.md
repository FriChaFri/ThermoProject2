# Runtime

This directory stores generated local knowledge-system artifacts:

- Qdrant local vector data
- SQLite lexical index
- extracted-text cache files
- incremental indexing manifest
- model offload files when the Nemotron runtime spills into system RAM

These artifacts are machine-local and are intentionally excluded from git.
