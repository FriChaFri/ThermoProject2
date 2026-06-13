# Embedding Search From the Terminal

This repo can search `Information/` and `MyWork/` by meaning, not just exact words. Use it when you want to find relevant course notes, transcripts, project work, or summaries even if you do not know the exact filename.

## One-Time Check

From the repo root:

```bash
cd /home/chafri/Documents/ThermoProject2
.venv/bin/python -m thermo_knowledge doctor
```

Look for:

```text
"openai_api_key_present": true
```

The repo uses OpenAI embeddings by default.

## Refresh the Search Index

Run this after new files are added to `Information/` or `MyWork/`:

```bash
.venv/bin/python -m thermo_knowledge prepare
.venv/bin/python -m thermo_knowledge sync --provider openai --execute
```

What this does:

- `prepare` converts supported files into searchable text.
- `sync --provider openai --execute` sends that text to OpenAI for embeddings and saves the local index.

## Search

Basic search:

```bash
.venv/bin/python -m thermo_knowledge search "your question here"
```

Limit the number of results:

```bash
.venv/bin/python -m thermo_knowledge search "heat exchanger assumptions" --limit 5
```

Force OpenAI search:

```bash
.venv/bin/python -m thermo_knowledge search "final project grading expectations" --provider openai
```

## Good Search Habits

Ask in normal language. You do not need perfect keywords.

Good:

```bash
.venv/bin/python -m thermo_knowledge search "what assumptions did we make about the cooling water?"
```

Less useful:

```bash
.venv/bin/python -m thermo_knowledge search "water"
```

After search returns candidate files, open the actual source before quoting numbers, formulas, or exact wording.

## Interesting Searches to Try

```bash
.venv/bin/python -m thermo_knowledge search "where does the instructor explain project expectations?"
```

```bash
.venv/bin/python -m thermo_knowledge search "important assumptions for the final thermal system design"
```

```bash
.venv/bin/python -m thermo_knowledge search "mistakes or warnings mentioned in lectures"
```

```bash
.venv/bin/python -m thermo_knowledge search "how to justify the heat exchanger design choices"
```

```bash
.venv/bin/python -m thermo_knowledge search "grading rubric details for the final report"
```

```bash
.venv/bin/python -m thermo_knowledge search "places where cost, feasibility, or constraints are discussed"
```

```bash
.venv/bin/python -m thermo_knowledge search "what should go into the presentation slides?"
```

## When to Use Exact Search Instead

Use `rg` when you need exact text, filenames, variables, or a specific phrase:

```bash
rg "Project C"
rg "heat exchanger"
```

Use embedding search when you know the idea but not the exact words.
