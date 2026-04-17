# Final Project C Package

This directory holds the final Project 2 package for the thermodynamic cycle comparison topic.

## Structure

- `figures/` - report-ready and slide-ready exported plots
- `tables/` - CSV, LaTeX, and summary data exports from the final analysis script
- `report/` - LaTeX technical report source and compiled PDF
- `presentation/` - Beamer slide deck, speaker notes, and supporting presentation outputs
- `supporting/` - calendar-proof artifact and other submission support files

## Rebuild Workflow

From the repo root:

```bash
.venv/bin/pip install -r MyWork/project_log/python_scripts/requirements.txt
.venv/bin/python MyWork/project_log/python_scripts/2026-04-10_project-c-final-analysis.py
(cd MyWork/deliverables/final_project_c/report && pdflatex -interaction=nonstopmode -halt-on-error 2026-04-10_project-c-report.tex && pdflatex -interaction=nonstopmode -halt-on-error 2026-04-10_project-c-report.tex)
(cd MyWork/deliverables/final_project_c/presentation && pdflatex -interaction=nonstopmode -halt-on-error 2026-04-10_project-c-presentation.tex && pdflatex -interaction=nonstopmode -halt-on-error 2026-04-10_project-c-presentation.tex)
(cd MyWork/deliverables/final_project_c/presentation && pdflatex -interaction=nonstopmode -halt-on-error 2026-04-10_project-c-speaker-notes.tex)
(cd MyWork/deliverables/final_project_c/supporting && pdflatex -interaction=nonstopmode -halt-on-error 2026-04-10_project-c-calendar-proof.tex)
```

LaTeX rebuilds assume a working local TeX installation with `pdflatex` available on `PATH`.

Submission-ready AI documentation copies are included in:

- `MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md`

The canonical working AI log still lives in:

- `MyWork/project_log/AI-prompts-log.md`
