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

## Local Git Setup Note

On 2026-04-17, this local clone was simplified to behave like a one-branch repo on `main`, without changing GitHub repository settings.

What changed locally:

- the local branch is `main`
- `main` tracks `origin/main`
- `refs/remotes/origin/HEAD` points to `origin/main`
- this clone's fetch rule only fetches `origin/main`

The exact fetch rule in `.git/config` is:

```ini
[remote "origin"]
	fetch = +refs/heads/main:refs/remotes/origin/main
```

Why this was done:

- `main` already contained the merged project-completion branch
- the user did not want to change GitHub default-branch settings
- old remote branches such as `origin/master` and `origin/codex/project2-completion-audit-2026-04-10` were distracting locally

This does not delete or rename branches on GitHub. It only affects this local clone's view of `origin`.

If this local setup causes confusion later, restore normal all-branch fetching with:

```bash
git config --unset-all remote.origin.fetch
git config --add remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
git fetch origin --prune
```

If GitHub's default branch is eventually changed to `main`, update this clone with:

```bash
git remote set-head origin -a
```
