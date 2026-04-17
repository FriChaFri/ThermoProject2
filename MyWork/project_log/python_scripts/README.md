# Python Scripts

This directory holds runnable Project 2 analysis scripts that stay close to the project log and AI documentation trail.

## Current script

- `2026-04-10_ws9_cycle_comparison.py` - baseline ideal-cycle comparison for Project C used for the WS9 AI-documentation deliverable
- outputs are written to `MyWork/deliverables/2026-04-10_WS9-cycle-comparison-*`
- `2026-04-10_project-c-final-analysis.py` - expanded final-project analysis that generates report-ready figures, tables, and a JSON summary under `MyWork/deliverables/final_project_c/`

## Reproducibility

- install local dependencies from `requirements.txt` inside the repo `.venv`
- run scripts from the repo root so their outputs land in `MyWork/deliverables/`

Example:

```bash
.venv/bin/pip install -r MyWork/project_log/python_scripts/requirements.txt
.venv/bin/python MyWork/project_log/python_scripts/2026-04-10_ws9_cycle_comparison.py
.venv/bin/python MyWork/project_log/python_scripts/2026-04-10_project-c-final-analysis.py
```
