# ThermoProject2

This repository is organized for AI-driven maintenance and execution.

Primary agent operating instructions live in [AGENTS.md](/home/chafri/Documents/ThermoProject2/AGENTS.md).

## Top-Level Layout

- `Information/` stores long-term reference material, course assets, and example resources.
- `MyWork/` stores active project planning, synthesis, scripts, logs, and deliverables.
- `input/` is a temporary staging area for newly dropped user materials that should be reviewed, renamed, and moved by the agent.

## Suggested Starting Points

- `AGENTS.md` for repository operating behavior
- `MyWork/meta/Project-2-video-summary.md` for consolidated course-video notes
- `MyWork/project_log/AI-prompts-log.md` for the running AI-use record
- `Information/reference_examples/ME-401-project2-example/` for the instructor example structure

## Knowledge Search

This repo includes a local semantic search workflow for `Information/` and `MyWork/`.

- use it when the task is meaning-based, cross-document, or exploratory
- OpenAI is the default embedding provider for sync and search
- Gemini is on hold for now because the multimodal embedding workflow is too expensive for current use
- Gemini support still exists in the tooling, but only use it if the user explicitly asks to re-enable it
- still use direct file inspection for exact text, exact numbers, known files, and final verification
- operational guidance lives in [AGENTS.md](/home/chafri/Documents/ThermoProject2/AGENTS.md)
- implementation and MCP setup live in [MyWork/knowledge/README.md](/home/chafri/Documents/ThermoProject2/MyWork/knowledge/README.md) and [MyWork/knowledge/MCP_SETUP.md](/home/chafri/Documents/ThermoProject2/MyWork/knowledge/MCP_SETUP.md)
