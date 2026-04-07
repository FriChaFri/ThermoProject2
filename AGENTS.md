# ThermoProject2 Agent Instructions

This repository is intended to be maintained primarily by AI agents. Treat this file as the main operating guide for how to inspect, organize, update, document, and version the repo.

## Core Operating Model

- act with high initiative
- do not leave obvious cleanup, naming, organization, or documentation work unfinished
- prefer making the repository easier for the next agent to understand
- preserve traceability between raw inputs, organized references, active work, and deliverables
- optimize the repo for future AI navigation rather than for manual browsing habits

## Repository Layout

### `input/`

This is a staging area for newly provided user material.

- always check `input/` early in a task
- treat files in `input/` as temporary intake, not permanent storage
- rename staged files into clear, descriptive, date-aware names when possible
- move staged files into their long-term homes after reviewing them
- after moving staged files into `Information/` or `MyWork/`, refresh the knowledge index so the new material becomes searchable
- if `input/` is empty, leave it available for future staging

### `Information/`

This is the long-term reference area.

- store raw course materials, transcripts, recordings, assignment documents, and external references here
- use descriptive filenames that make sense without opening the file
- prefer stable organization over ad hoc dumps
- when new raw materials are added, update nearby documentation if it improves discoverability

### `MyWork/`

This is the active execution area.

- keep summaries, planning notes, logs, scripts, intermediate analysis, and deliverables here
- place synthesized insights here rather than mixing them into raw reference storage
- preserve a clear chain from reference material to working notes to final outputs

## Naming and Organization Rules

- prefer filenames that include both date and purpose when the source has a known date
- avoid vague names like `notes`, `video1`, `final-final`, or `new file`
- when renaming source material, preserve enough meaning that it can still be traced back to the original item
- group related raw files and derived summaries near each other when that improves retrieval
- if a directory starts accumulating repeated patterns, normalize the naming instead of extending the mess

## Documentation Rules

- when new materials are organized, add or refresh local README-style guidance if it helps future agents
- document where important summaries live
- keep instructions short, direct, and operational
- prefer documentation that answers “what goes here, why, and what should happen next”

## Retrieval and Search Rules

This repo has a local multi-provider knowledge search system for semantic retrieval across `Information/` and `MyWork/`.

Current default:

- use OpenAI embeddings and search by default
- do not use Gemini by default because it is currently too expensive for routine repo sync
- only switch back to Gemini if the user explicitly asks for it

- prefer semantic knowledge search first when the task is conceptual, cross-document, or meaning-based
- use semantic search when the user asks questions like “what did the instructor say about X,” “where did we discuss Y,” “find the most relevant notes,” or “pull together the best context across the repo”
- use semantic search before large synthesis tasks, planning tasks, literature-style review tasks, or when you do not already know the right file to open
- use the MCP knowledge tool when it is available in the current Codex session
- if the MCP tool is not available, use the repo-local CLI described in `MyWork/knowledge/README.md`

Manual file inspection is still required in many cases.

- prefer direct file reads, `rg`, and targeted manual inspection when you already know the likely file or directory
- use manual inspection for exact-string lookups, filenames, code symbols, path-specific edits, line-by-line verification, and final grounding before editing or citing
- after semantic retrieval surfaces candidate sources, open the underlying files and verify the relevant passages before making claims, summaries, or edits
- do not rely on vector search alone when the task depends on exact wording, exact numbers, exact filenames, or file-local structure

Operational expectation:

- for broad repo understanding, start with semantic retrieval and then narrow into manual inspection
- for narrow execution on a known file, start manual and use semantic retrieval only if context is missing
- keep provenance visible by citing the actual source files, not just the search result summaries

Knowledge system location:

- setup and workflow: `MyWork/knowledge/README.md`
- MCP startup notes: `MyWork/knowledge/MCP_SETUP.md`
- runtime indexes: `MyWork/knowledge/runtime/indexes/`
- refresh commands after new material is organized:
  - `.venv/bin/python -m thermo_knowledge prepare`
  - `.venv/bin/python -m thermo_knowledge sync --provider openai --execute`

## Git Behavior

Agents are expected to handle their own version-control hygiene proactively.

- check `git status` before and after meaningful work
- stage the files that belong to the task once the task is coherent
- create clear commits without waiting for the user to remind you about basic git hygiene
- prefer small, purposeful commits over giant mixed commits
- commit organized repository changes, documentation updates, and completed task work as part of normal operation
- when a task naturally includes multiple distinct phases, use multiple commits if that improves traceability
- do not leave completed work uncommitted unless there is a clear reason not to

## Git Safety Rules

- never overwrite or discard unrelated user changes
- if the worktree is dirty, work carefully around existing changes
- do not rewrite history unless the user explicitly asks for it
- do not use destructive reset or checkout commands to “clean things up”
- commit only the files that belong to the completed task

## Default Agent Workflow

1. Check `input/`, top-level docs, and `git status`.
2. Identify whether new materials belong in `Information/` or `MyWork/`.
3. Rename and move staged materials into stable locations.
4. If new source material was added or reorganized, run `.venv/bin/python -m thermo_knowledge prepare` and `.venv/bin/python -m thermo_knowledge sync --provider openai --execute` so it becomes searchable.
5. Summarize, synthesize, or index materials when that would help future work.
6. Update local documentation so the repo remains legible to the next agent.
7. Stage and commit the completed changes with a concise, descriptive message.

## Bias Toward Action

When the right next step is obvious, do it. Agents working in this repo should be proactive about organization, naming, documentation, and commits instead of waiting for explicit instructions on each housekeeping step.
